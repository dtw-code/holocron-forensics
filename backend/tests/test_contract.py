"""C0 contract tests. Owned by P1.

These assert that the frozen fixtures and the frozen models agree, and that
every stub endpoint answers with the right shape and the right empty state.
P2's own tests live in test_analytics.py and are P2's file.
"""
from __future__ import annotations

import json
import os

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import schemas
from app.constants import (
    MISTAKE_LABELS,
    MISTAKE_TAGS,
    MISTAKE_WEIGHTS,
    RATING_BAND_LABELS,
    TIME_BUCKET_KEYS,
    band_for_rating,
    bucket_for_minute,
)
from app.fixtures_io import FIXTURE_DIR, NOT_INGESTED_HANDLE
from app.main import app
from app.routes_stub import router as stub_router

# Stub routes on their own: the real app answers 404 for un-ingested handles.
stub_app = FastAPI()
stub_app.include_router(stub_router)
client = TestClient(stub_app)

FIXTURE_MODELS = [
    ("profile.json", schemas.Profile),
    ("mistakes.json", schemas.MistakeProfile),
    ("chains.json", schemas.ChainsResponse),
    ("recurring.json", schemas.RecurringResponse),
    ("contests.json", schemas.ContestsResponse),
    ("difficulty.json", schemas.DifficultyResponse),
    ("timepressure.json", schemas.TimePressureResponse),
    ("longitudinal.json", schemas.LongitudinalResponse),
    ("report.json", schemas.ReportResponse),
]


def load(name: str):
    with open(os.path.join(FIXTURE_DIR, name), "r", encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------------ constants

def test_taxonomy_is_internally_consistent():
    assert len(MISTAKE_TAGS) == 12
    assert set(MISTAKE_TAGS) == set(MISTAKE_LABELS) == set(MISTAKE_WEIGHTS)
    assert all(MISTAKE_WEIGHTS[t] in (1, 2, 3) for t in MISTAKE_TAGS)


def test_band_and_bucket_helpers():
    assert band_for_rating(None) == "unrated"
    assert band_for_rating(999) == "<1000"
    assert band_for_rating(1600) == "1600-1799"
    assert band_for_rating(3500) == "2200+"
    assert bucket_for_minute(0) == "0-30"
    assert bucket_for_minute(29) == "0-30"
    assert bucket_for_minute(30) == "30-60"
    assert bucket_for_minute(400) == "90+"
    assert bucket_for_minute(None) is None


# ------------------------------------------------------------------- fixtures

@pytest.mark.parametrize("name,model", FIXTURE_MODELS)
def test_fixture_validates_against_model(name, model):
    model.model_validate(load(name))


@pytest.mark.parametrize("name,_model", FIXTURE_MODELS)
def test_fixture_has_envelope(name, _model):
    data = load(name)
    assert isinstance(data["handle"], str) and data["handle"]
    assert isinstance(data["generatedAt"], int)


def test_no_null_or_nan_in_numeric_fixture_fields():
    """The judging checklist bans NaN / null numbers on screen."""
    bad: list[str] = []

    def walk(node, path):
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")
        elif isinstance(node, float):
            if node != node or node in (float("inf"), float("-inf")):
                bad.append(path)

    for name, _ in FIXTURE_MODELS:
        walk(load(name), name)
    assert bad == []


def test_fixture_tags_are_frozen_strings():
    for row in load("mistakes.json")["mistakes"]:
        assert row["tag"] in MISTAKE_TAGS
        assert row["label"] == MISTAKE_LABELS[row["tag"]]
        assert row["severity"] == MISTAKE_WEIGHTS[row["tag"]]
    for chain in load("chains.json")["chains"]:
        assert set(chain["mistakeTags"]) <= set(MISTAKE_TAGS)
    for cl in load("recurring.json")["clusters"]:
        assert cl["tag"] in MISTAKE_TAGS
        assert cl["trend"] in ("worsening", "stable", "improving")


def test_fixture_bands_and_buckets_are_frozen_strings():
    diff = load("difficulty.json")
    assert [b["band"] for b in diff["bands"]] == [
        b for b in RATING_BAND_LABELS if b in {x["band"] for x in diff["bands"]}
    ], "bands must appear in RATING_BANDS order"
    if diff["cliffBand"]:
        assert diff["cliffBand"] in RATING_BAND_LABELS
    assert [b["bucket"] for b in load("timepressure.json")["buckets"]] == TIME_BUCKET_KEYS


def test_report_findings_carry_real_evidence():
    report = load("report.json")
    assert report["headline"]
    assert 1 <= len(report["findings"]) <= 6
    for f in report["findings"]:
        assert f["severity"] in ("high", "medium", "low")
        assert 0.0 <= f["confidence"] <= 1.0
        assert f["statistic"] and f["objective"]
        assert f["evidence"], f"finding {f['id']} has no evidence"
        for e in f["evidence"]:
            assert e["url"].startswith("https://codeforces.com/contest/")
            assert "/submission/" in e["url"]


def test_chains_are_self_consistent():
    chains = load("chains.json")["chains"]
    assert len(chains) >= 40, "P2 needs a meaningful sample to test against"
    for c in chains:
        assert c["attemptCount"] == len(c["attempts"]) == len(c["verdictSequence"])
        assert c["key"] == f"{c['problemKey']}:{c['participantType']}"
        assert c["wastedSubmissions"] == sum(
            1 for v in c["verdictSequence"] if v != "OK")
        assert c["solved"] == ("OK" in c["verdictSequence"])
        if c["solved"]:
            assert c["attemptsToSolve"] == c["verdictSequence"].index("OK") + 1
            assert c["solvedAt"] >= c["firstAttemptAt"]
            assert c["timeToSolveSeconds"] == c["solvedAt"] - c["firstAttemptAt"]
        else:
            assert c["solvedAt"] is None and c["attemptsToSolve"] is None
        if not c["inContest"]:
            assert c["firstAttemptRelativeSeconds"] is None, \
                "relativeTimeSeconds must be normalised to null outside contests"


# ---------------------------------------------------------------- stub routes

def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json() == {"ok": True}


def test_root_reports_live_layers():
    body = TestClient(app).get("/").json()
    assert body["layers"]["stubs"] is True


def test_ingest_stub():
    r = client.post("/api/ingest", json={"handle": "anybody"})
    assert r.status_code == 200
    body = r.json()
    assert body["handle"] == "anybody"
    assert body["submissionCount"] > 0 and body["ratingPoints"] > 0


@pytest.mark.parametrize("path", [
    "profile", "mistakes", "chains", "recurring", "contests",
    "difficulty", "timepressure", "longitudinal", "report",
])
def test_stub_endpoint_serves_contract_shape(path):
    r = client.get(f"/api/{path}/judge_handle")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["handle"] == "judge_handle", "stub must restamp the handle"
    assert body["generatedAt"] > 0


@pytest.mark.parametrize("path", [
    "profile", "mistakes", "chains", "recurring", "contests",
    "difficulty", "timepressure", "longitudinal", "report",
])
def test_not_ingested_handle_returns_the_one_empty_state(path):
    r = client.get(f"/api/{path}/{NOT_INGESTED_HANDLE}")
    assert r.status_code == 404
    assert r.json() == {"detail": "not ingested"}


def test_code_review_stub_shape():
    r = client.post("/api/code-review", json={"source": "int main(){}", "language": "cpp"})
    assert r.status_code == 200
    assert r.json()["findings"] == []

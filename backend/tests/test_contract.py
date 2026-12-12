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
    layers = body["layers"]
    assert layers["core"] is True and layers["analytics"] is True
    # The fallbacks are on unless HOLOCRON_STUBS=0, so the suite passes either way.
    assert layers["stubs"] is (os.environ.get("HOLOCRON_STUBS", "1") != "0")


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


# ------------------------------------------------- Gate 3: the real routers
# The stub router answers every path, so a broken real route is invisible in
# the tests above. These run with the stubs absent, against a cache built from
# the frozen fixtures, so core and analytics are exercised for real: route
# wiring, store.load_chains_and_meta, the classifier, P2's six functions and
# every response model, with no network and no live Codeforces handle.

LIVE_HANDLE = "Integration_User"


@pytest.fixture(scope="module")
def live_client(tmp_path_factory):
    from app import routes_analytics, store
    from app.routes_core import router as core_router

    cache = tmp_path_factory.mktemp("cache")
    submissions = load("submissions.json")["submissions"]
    profile = load("profile.json")
    record = {
        "handle": LIVE_HANDLE,
        "cachedAt": 1765645500,
        "user": {
            "handle": LIVE_HANDLE,
            "rank": profile["rank"],
            "rating": profile["rating"],
            "maxRating": profile["maxRating"],
            "maxRank": profile["maxRank"],
            "country": profile["country"],
            "organization": profile["organization"],
            "registrationTimeSeconds": profile["registeredAt"],
        },
        "ratingHistory": profile["ratingHistory"],
        "submissions": [dict(s, handle=LIVE_HANDLE) for s in submissions],
    }
    with open(cache / f"{LIVE_HANDLE.lower()}.json", "w", encoding="utf-8") as f:
        json.dump(record, f)

    previous = os.environ.get("HOLOCRON_CACHE_DIR")
    os.environ["HOLOCRON_CACHE_DIR"] = str(cache)
    assert store.load(LIVE_HANDLE) is not None, "cache dir override must apply"

    live_app = FastAPI()
    live_app.include_router(core_router)
    live_app.include_router(
        routes_analytics.create_router(store.load_chains_and_meta)
    )
    try:
        yield TestClient(live_app)
    finally:
        if previous is None:
            os.environ.pop("HOLOCRON_CACHE_DIR", None)
        else:
            os.environ["HOLOCRON_CACHE_DIR"] = previous


LIVE_ENDPOINTS = [
    ("profile", schemas.Profile),
    ("mistakes", schemas.MistakeProfile),
    ("chains", schemas.ChainsResponse),
    ("recurring", schemas.RecurringResponse),
    ("contests", schemas.ContestsResponse),
    ("difficulty", schemas.DifficultyResponse),
    ("timepressure", schemas.TimePressureResponse),
    ("longitudinal", schemas.LongitudinalResponse),
    ("report", schemas.ReportResponse),
]


@pytest.mark.parametrize("path,model", LIVE_ENDPOINTS)
def test_live_endpoint_answers_the_contract(live_client, path, model):
    r = live_client.get(f"/api/{path}/{LIVE_HANDLE}")
    assert r.status_code == 200, r.text
    body = r.json()
    model.model_validate(body)
    assert body["handle"] == LIVE_HANDLE
    assert body["generatedAt"] > 0


@pytest.mark.parametrize("path,_model", LIVE_ENDPOINTS)
def test_live_endpoint_keeps_the_one_empty_state(live_client, path, _model):
    r = live_client.get(f"/api/{path}/{NOT_INGESTED_HANDLE}")
    assert r.status_code == 404
    assert r.json() == {"detail": "not ingested"}


def test_live_handle_lookup_ignores_case(live_client):
    r = live_client.get(f"/api/profile/{LIVE_HANDLE.lower()}")
    assert r.status_code == 200, r.text
    assert r.json()["handle"] == LIVE_HANDLE, "the cached canonical handle wins"


def test_live_chains_and_mistakes_agree(live_client):
    chains = live_client.get(f"/api/chains/{LIVE_HANDLE}").json()["chains"]
    assert chains, "the fixture submissions must produce chains"
    mistakes = live_client.get(f"/api/mistakes/{LIVE_HANDLE}").json()
    assert mistakes["totalChains"] == len(chains)
    tagged = {t for c in chains for t in c["mistakeTags"]}
    fired = {row["tag"] for row in mistakes["mistakes"] if row["count"] > 0}
    assert fired == tagged, "the profile must count exactly the tags on the chains"
    assert tagged <= set(MISTAKE_TAGS), "no tag outside the frozen taxonomy"


def test_live_report_evidence_points_at_real_submissions(live_client):
    """Every ranked finding must be traceable, or the system is a predictor."""
    keys = {
        c["problemKey"]
        for c in live_client.get(f"/api/chains/{LIVE_HANDLE}").json()["chains"]
    }
    report = live_client.get(f"/api/report/{LIVE_HANDLE}").json()
    assert report["findings"], "a year of history must produce findings"
    for finding in report["findings"]:
        assert finding["evidence"], f"{finding['id']} carries no evidence"
        for item in finding["evidence"]:
            assert item["url"].startswith("https://codeforces.com/")
            assert item["problemKey"] in keys, "evidence must cite an ingested chain"


def test_live_core_and_analytics_cover_every_contract_path(live_client):
    paths = {
        route.path
        for route in live_client.app.routes
        if getattr(route, "methods", None)
    }
    expected = {"/api/health", "/api/ingest", "/api/code-review"} | {
        f"/api/{name}/{{handle}}" for name, _ in LIVE_ENDPOINTS
    }
    assert expected <= paths, f"missing real routes: {sorted(expected - paths)}"


def test_live_code_review_flags_an_overflow(live_client):
    source = "long long solve(){\n  int total = a * b;\n  return total;\n}\n"
    r = live_client.post(
        "/api/code-review", json={"source": source, "language": "GNU C++20"}
    )
    assert r.status_code == 200, r.text
    findings = r.json()["findings"]
    assert [f["rule"] for f in findings] == ["int-product"]
    assert findings[0]["line"] == 2
    assert findings[0]["relatedTag"] in MISTAKE_TAGS

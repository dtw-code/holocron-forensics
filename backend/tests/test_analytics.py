import json
from math import isfinite
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import analytics, routes_analytics
from app.fixtures_io import FIXTURE_DIR

CASES = [
    ("contests", "contests", analytics.build_contests),
    ("difficulty", "bands", analytics.build_difficulty),
    ("timepressure", "buckets", analytics.build_timepressure),
    ("longitudinal", "windows", analytics.build_longitudinal),
    ("recurring", "clusters", analytics.build_recurring),
    ("report", "findings", analytics.build_report),
]
DYNAMIC_MAPS = {"mistakeMix", "tagCounts", "minutesPerProblem"}


def read_fixture(name):
    return json.loads((Path(FIXTURE_DIR) / f"{name}.json").read_text(encoding="utf-8"))


@pytest.fixture
def data():
    payload = read_fixture("chains")
    profile = read_fixture("profile")
    return (
        payload["chains"], read_fixture("submissions")["submissions"],
        {
            "handle": payload["handle"], "generatedAt": payload["generatedAt"],
            "userRating": profile["rating"], "ratingHistory": profile["ratingHistory"],
        },
    )


def assert_shape(actual, sample, field=""):
    if field in DYNAMIC_MAPS:
        assert isinstance(actual, dict)
        assert all(isinstance(key, str) and isfinite(value) for key, value in actual.items())
    elif isinstance(sample, dict):
        assert isinstance(actual, dict)
        assert actual.keys() == sample.keys()
        for key, value in actual.items():
            assert_shape(value, sample[key], key)
    elif isinstance(sample, list):
        assert isinstance(actual, list)
        if sample:
            for item in actual:
                assert_shape(item, sample[0])
    elif sample is None or field in {"low", "high", "ratingBefore", "ratingAfter", "ratingDelta", "rank",
                                      "topMistakeTag", "cliffBand", "userRating"} and actual is None:
        # Optional contract fields vary by row and data availability.
        assert actual is None or isinstance(actual, (str, int, float))
    elif isinstance(sample, bool):
        assert isinstance(actual, bool)
    elif isinstance(sample, (int, float)):
        assert isinstance(actual, (int, float)) and isfinite(actual)
    else:
        assert isinstance(actual, type(sample))


@pytest.mark.parametrize("endpoint,rows,build", CASES)
def test_builders_match_fixture(endpoint, rows, build, data):
    actual = build(*data)
    assert actual[rows]
    assert_shape(actual, read_fixture(endpoint))


def test_empty_history():
    meta = {"handle": "empty", "generatedAt": 0, "userRating": None, "ratingHistory": []}
    for _, _, build in CASES:
        assert build([], [], meta)["handle"] == "empty"
    bands = analytics.build_difficulty([], [], meta)["bands"]
    assert all(row["successRate"] == 0 and not row["cliff"] for row in bands)
    assert analytics.build_timepressure([], [], meta)["rushPenalty"] == 0
    assert analytics.build_report([], [], meta)["findings"] == []


def test_report_evidence_matches_submitted_ids(data):
    chains, _, _ = data
    urls = {
        f"https://codeforces.com/contest/{a['contestId']}/submission/{a['id']}"
        for chain in chains for a in chain["attempts"] if a["contestId"] is not None
    }
    findings = analytics.build_report(*data)["findings"]
    assert 1 <= len(findings) <= 6
    for finding in findings:
        assert 2 <= len(finding["evidence"]) <= 3
        assert {item["url"] for item in finding["evidence"]} <= urls


@pytest.mark.parametrize("endpoint,_,build", CASES)
def test_router_serves_cached_data(endpoint, _, build, data):
    def load(handle):
        if handle != data[2]["handle"]:
            raise KeyError(handle)
        return data

    app = FastAPI()
    app.include_router(routes_analytics.create_router(load))
    with TestClient(app) as client:
        response = client.get(f"/api/{endpoint}/{data[2]['handle']}")
        assert response.status_code == 200
        assert response.json() == build(*data)
        missing = client.get(f"/api/{endpoint}/missing")
        assert missing.status_code == 404
        assert missing.json() == {"detail": "not ingested"}

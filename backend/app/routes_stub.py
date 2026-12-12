"""Stub routes for every frozen endpoint. Owned by P1. Shipped in C0.

Why this file exists: P3 must be able to click all seven panels at T+20, before
P1's ingest layer or P2's analytics exist. Every route here returns the matching
contract fixture, validated through the real response model, so a stub that
drifts from the contract fails loudly here rather than silently in the UI.

At Gate 3 P1 drops `STUB_ONLY_PATHS` from main.py as each real router lands;
this file is deleted in C13 only if nothing still depends on it.
"""
from __future__ import annotations

import time

from fastapi import APIRouter, HTTPException

from . import schemas
from .fixtures_io import NOT_INGESTED_HANDLE, fixture

router = APIRouter(prefix="/api", tags=["stub"])

# path suffix -> (fixture file, response model)
STUBBED = {
    "profile": ("profile.json", schemas.Profile),
    "mistakes": ("mistakes.json", schemas.MistakeProfile),
    "chains": ("chains.json", schemas.ChainsResponse),
    "recurring": ("recurring.json", schemas.RecurringResponse),
    "contests": ("contests.json", schemas.ContestsResponse),
    "difficulty": ("difficulty.json", schemas.DifficultyResponse),
    "timepressure": ("timepressure.json", schemas.TimePressureResponse),
    "longitudinal": ("longitudinal.json", schemas.LongitudinalResponse),
    "report": ("report.json", schemas.ReportResponse),
}


def _guard(handle: str) -> None:
    """One consistent empty state, exactly as the contract promises."""
    if not handle or handle.strip() == "" or handle == NOT_INGESTED_HANDLE:
        raise HTTPException(status_code=404, detail="not ingested")


def _serve(name: str, model, handle: str):
    _guard(handle)
    return model.model_validate(fixture(name, handle))


@router.get("/health", response_model=schemas.Health)
def health():
    return {"ok": True}


@router.post("/ingest", response_model=schemas.IngestResponse)
def ingest(body: schemas.IngestRequest):
    """Stub ingest: reports what the fixture holds, without calling Codeforces."""
    _guard(body.handle)
    prof = fixture("profile.json", body.handle)
    subs = fixture("submissions.json", body.handle)
    return {
        "handle": body.handle,
        "submissionCount": len(subs.get("submissions", [])),
        "contestCount": prof.get("contestCount", 0),
        "ratingPoints": len(prof.get("ratingHistory", [])),
        "cachedAt": int(time.time()),
    }


@router.get("/profile/{handle}", response_model=schemas.Profile)
def profile(handle: str):
    return _serve("profile.json", schemas.Profile, handle)


@router.get("/mistakes/{handle}", response_model=schemas.MistakeProfile)
def mistakes(handle: str):
    return _serve("mistakes.json", schemas.MistakeProfile, handle)


@router.get("/chains/{handle}", response_model=schemas.ChainsResponse)
def chains(handle: str):
    return _serve("chains.json", schemas.ChainsResponse, handle)


@router.post("/code-review", response_model=schemas.CodeReviewResponse)
def code_review(body: schemas.CodeReviewRequest):
    """Stub checker: the real pattern rules land in C4. Shape is frozen now."""
    return {"language": body.language, "findings": []}


@router.get("/recurring/{handle}", response_model=schemas.RecurringResponse)
def recurring(handle: str):
    return _serve("recurring.json", schemas.RecurringResponse, handle)


@router.get("/contests/{handle}", response_model=schemas.ContestsResponse)
def contests(handle: str):
    return _serve("contests.json", schemas.ContestsResponse, handle)


@router.get("/difficulty/{handle}", response_model=schemas.DifficultyResponse)
def difficulty(handle: str):
    return _serve("difficulty.json", schemas.DifficultyResponse, handle)


@router.get("/timepressure/{handle}", response_model=schemas.TimePressureResponse)
def timepressure(handle: str):
    return _serve("timepressure.json", schemas.TimePressureResponse, handle)


@router.get("/longitudinal/{handle}", response_model=schemas.LongitudinalResponse)
def longitudinal(handle: str):
    return _serve("longitudinal.json", schemas.LongitudinalResponse, handle)


@router.get("/report/{handle}", response_model=schemas.ReportResponse)
def report(handle: str):
    return _serve("report.json", schemas.ReportResponse, handle)

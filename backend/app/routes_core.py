"""Real core routes. Owned by P1."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from . import cf_client, code_review, mistakes, schemas, store
from .constants import VERDICT_OK

router = APIRouter(prefix="/api", tags=["core"])


def _load(handle: str):
    try:
        return store.load_chains_and_meta(handle)
    except KeyError:
        raise HTTPException(status_code=404, detail="not ingested") from None


def _envelope(meta):
    return {"handle": meta["handle"], "generatedAt": meta["generatedAt"]}


def _share(flags) -> float:
    flags = list(flags)
    return round(sum(flags) / len(flags), 3) if flags else 0.0


@router.get("/health", response_model=schemas.Health)
def health():
    return {"ok": True}


@router.post("/ingest", response_model=schemas.IngestResponse)
def ingest(body: schemas.IngestRequest):
    try:
        record = store.ingest(body.handle, force=body.force)
    except cf_client.HandleNotFound:
        raise HTTPException(status_code=404, detail="handle not found") from None
    except cf_client.CodeforcesError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from None
    return store.summary(record)


@router.get("/profile/{handle}", response_model=schemas.Profile)
def profile(handle: str):
    chains, submissions, meta = _load(handle)
    record = store.load(handle)
    user = record["user"]
    return {
        **_envelope(meta),
        "rank": user.get("rank"),
        "rating": user.get("rating"),
        "maxRating": user.get("maxRating"),
        "maxRank": user.get("maxRank"),
        "avatar": user.get("titlePhoto") or user.get("avatar"),
        "country": user.get("country"),
        "organization": user.get("organization"),
        "registeredAt": user.get("registrationTimeSeconds"),
        "ratingHistory": meta["ratingHistory"],
        "totalSubmissions": len(submissions),
        "problemsAttempted": len({c["problemKey"] for c in chains}),
        "problemsSolved": len({c["problemKey"] for c in chains if c["solved"]}),
        "wastedSubmissions": sum(c["wastedSubmissions"] for c in chains),
        "overallAccuracy": _share(s["verdict"] == VERDICT_OK for s in submissions),
        "firstAttemptAccuracy": _share(c["verdictSequence"][0] == VERDICT_OK for c in chains),
        "contestCount": len(meta["ratingHistory"]),
    }


@router.get("/mistakes/{handle}", response_model=schemas.MistakeProfile)
def mistake_profile(handle: str):
    chains, _, meta = _load(handle)
    return {**_envelope(meta), **mistakes.profile(chains)}


@router.get("/chains/{handle}", response_model=schemas.ChainsResponse)
def attempt_chains(handle: str):
    chains, _, meta = _load(handle)
    return {**_envelope(meta), "chains": chains}


@router.post("/code-review", response_model=schemas.CodeReviewResponse)
def review(body: schemas.CodeReviewRequest):
    return {"language": body.language, "findings": code_review.review(body.source)}

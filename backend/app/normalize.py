"""Raw Codeforces payloads to the contract shapes. Owned by P1.

Pure functions: no network, no disk.
"""
from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional

from .constants import CF_NO_RELATIVE_TIME


def problem_key(problem: Dict[str, Any]) -> str:
    """`1998C`. Problems outside contests use their problemset name instead."""
    owner = problem.get("contestId") or problem.get("problemsetName") or ""
    return f"{owner}{problem.get('index') or problem.get('name', '')}"


def problem_index(problems: Iterable[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """problemKey -> {rating, tags}, used to backfill thin submission rows."""
    return {
        problem_key(p): {"rating": p.get("rating"), "tags": p.get("tags", [])}
        for p in problems
    }


def normalize_submission(
    raw: Dict[str, Any],
    handle: str,
    problemset: Optional[Dict[str, Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    problem = raw.get("problem", {})
    author = raw.get("author", {})
    key = problem_key(problem)
    known = (problemset or {}).get(key, {})

    participant = author.get("participantType")
    relative = raw.get("relativeTimeSeconds")
    # Outside a contest Codeforces sends a huge sentinel (>= 1e9), and for some
    # practice submissions a meaningless offset of weeks or months.
    if participant == "PRACTICE" or (relative or 0) >= CF_NO_RELATIVE_TIME:
        relative = None

    return {
        "id": raw["id"],
        "handle": handle,
        "createdAt": raw["creationTimeSeconds"],
        "relativeTimeSeconds": relative,
        "inContest": participant == "CONTESTANT",
        "contestId": raw.get("contestId") or problem.get("contestId"),
        "problemIndex": problem.get("index"),
        "problemKey": key,
        "problemName": problem.get("name", key),
        "problemRating": problem.get("rating") or known.get("rating"),
        "tags": problem.get("tags") or known.get("tags", []),
        "participantType": participant,
        "language": raw.get("programmingLanguage"),
        "verdict": raw.get("verdict"),
        "passedTestCount": raw.get("passedTestCount", 0),
        "timeConsumedMillis": raw.get("timeConsumedMillis", 0),
        "memoryConsumedBytes": raw.get("memoryConsumedBytes", 0),
    }


def normalize_submissions(
    raws: Iterable[Dict[str, Any]],
    handle: str,
    problemset: Optional[Dict[str, Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    """Normalised rows, oldest first (ties broken by id, so output is stable)."""
    rows = [normalize_submission(r, handle, problemset) for r in raws]
    rows.sort(key=lambda s: (s["createdAt"], s["id"]))
    return rows


def normalize_rating(raw: Dict[str, Any]) -> Dict[str, Any]:
    fields = (
        "contestId", "contestName", "rank",
        "ratingUpdateTimeSeconds", "oldRating", "newRating",
    )
    return {f: raw[f] for f in fields}

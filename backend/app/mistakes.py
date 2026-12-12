"""Deterministic mistake classifier and aggregation. Owned by P1. Pure."""
from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any, Dict, List

from . import constants as C


def slow_thresholds(chains: List[Dict[str, Any]]) -> Dict[str, int]:
    """Rating band -> 75th percentile solve time, for bands with enough solves."""
    times: Dict[str, List[int]] = defaultdict(list)
    for c in chains:
        if c["solved"]:
            times[C.band_for_rating(c["problemRating"])].append(c["timeToSolveSeconds"])
    result = {}
    for band, values in times.items():
        if len(values) >= 4:
            values.sort()
            result[band] = values[int(C.SLOW_IMPLEMENTATION_PERCENTILE * (len(values) - 1))]
    return result


def _attempt_tag(attempt: Dict[str, Any], topics: set, rating) -> str | None:
    verdict, passed = attempt["verdict"], attempt["passedTestCount"]
    if verdict == "WRONG_ANSWER":
        if passed <= C.MISREAD_MAX_PASSED:
            return "MISREAD_STATEMENT"
        if passed < C.EDGE_CASE_MIN_PASSED:
            return None
        deep_math = topics & C.OVERFLOW_TAGS and rating and rating >= C.OVERFLOW_MIN_RATING
        return "OVERFLOW_SUSPECTED" if deep_math and passed >= 10 else "EDGE_CASE_BOUNDARY"
    if verdict == "TIME_LIMIT_EXCEEDED":
        return "COMPLEXITY_TLE"
    if (verdict == "MEMORY_LIMIT_EXCEEDED"
            or attempt["memoryConsumedBytes"] >= C.MEMORY_BLOWUP_BYTES):
        return "MEMORY_BLOWUP"
    return {
        "RUNTIME_ERROR": "RUNTIME_INDEX_ERROR",
        "COMPILATION_ERROR": "COMPILE_HASTE",
        "IDLENESS_LIMIT_EXCEEDED": "INTERACTIVE_FLUSH",
    }.get(verdict)


def classify(chain: Dict[str, Any], slow: Dict[str, int]) -> List[str]:
    topics = set(chain["tags"])
    rating = chain["problemRating"]
    tags = [_attempt_tag(a, topics, rating) for a in chain["attempts"]]

    failing = {v for v in chain["verdictSequence"] if v != C.VERDICT_OK}
    if {"WRONG_ANSWER", "TIME_LIMIT_EXCEEDED"} <= failing or len(failing) >= 3:
        tags.append("WRONG_ALGORITHM_CHOICE")

    fails = [a for a in chain["attempts"] if a["verdict"] != C.VERDICT_OK]
    if len(fails) >= C.PATCH_LOOP_MIN_ATTEMPTS and all(
        b["createdAt"] - a["createdAt"] < C.PATCH_LOOP_MAX_GAP_SECONDS
        for a, b in zip(fails, fails[1:])
    ):
        tags.append("PATCH_LOOP")

    if chain["abandoned"] and fails:
        tags.append("GIVE_UP_ABANDONED")

    band = C.band_for_rating(rating)
    if chain["solved"] and band in slow and chain["timeToSolveSeconds"] > slow[band]:
        tags.append("SLOW_IMPLEMENTATION")

    return list(dict.fromkeys(t for t in tags if t))


def _example(chain: Dict[str, Any]) -> Dict[str, Any]:
    attempt = next(
        (a for a in chain["attempts"] if a["verdict"] != C.VERDICT_OK), chain["attempts"][0]
    )
    url = None
    if attempt["contestId"] is not None:
        url = C.SUBMISSION_URL.format(contestId=attempt["contestId"], id=attempt["id"])
    fields = ("problemKey", "problemName", "problemRating", "contestId",
              "verdictSequence", "attemptCount")
    return {**{f: chain[f] for f in fields}, "url": url}


def profile(chains: List[Dict[str, Any]]) -> Dict[str, Any]:
    """The `/api/mistakes` body, without the envelope."""
    counts = Counter(t for c in chains for t in c["mistakeTags"])
    total = sum(counts.values())
    rows = []
    for tag, count in counts.most_common():
        pool = sorted(
            (c for c in chains if tag in c["mistakeTags"]),
            key=lambda c: (-c["wastedSubmissions"], -c["firstAttemptAt"]),
        )
        rows.append({
            "tag": tag,
            "label": C.MISTAKE_LABELS[tag],
            "count": count,
            "share": round(count / total, 3),
            "severity": C.MISTAKE_WEIGHTS[tag],
            "affectedProblems": len({c["problemKey"] for c in pool}),
            "examples": [_example(c) for c in pool[:3]],
        })
    return {"totalChains": len(chains), "totalMistakes": total, "mistakes": rows}

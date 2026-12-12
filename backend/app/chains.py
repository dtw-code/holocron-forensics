"""Submissions to AttemptChains. Owned by P1. Pure: no network, no disk.

One chain is every submission to one problem in one participation context.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, Iterable, List

from . import mistakes
from .constants import ABANDON_WINDOW_SECONDS, VERDICT_OK

# Not judged yet, so these say nothing about the attempt.
_PENDING = {None, "TESTING"}


def build_chains(submissions: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Chains with mistake tags, newest first."""
    groups: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for s in submissions:
        if s["verdict"] not in _PENDING:
            groups[f"{s['problemKey']}:{s['participantType']}"].append(s)
    if not groups:
        return []

    now = max(a["createdAt"] for attempts in groups.values() for a in attempts)
    chains = []
    for key, attempts in groups.items():
        attempts.sort(key=lambda s: (s["createdAt"], s["id"]))
        head = attempts[0]
        verdicts = [a["verdict"] for a in attempts]
        solved = VERDICT_OK in verdicts
        ok = attempts[verdicts.index(VERDICT_OK)] if solved else None
        abandoned = not solved and (
            head["inContest"] or now - attempts[-1]["createdAt"] > ABANDON_WINDOW_SECONDS
        )
        chains.append({
            "key": key,
            "problemKey": head["problemKey"],
            "problemName": head["problemName"],
            "problemRating": head["problemRating"],
            "tags": head["tags"],
            "contestId": head["contestId"],
            "problemIndex": head["problemIndex"],
            "participantType": head["participantType"],
            "inContest": head["inContest"],
            "attempts": attempts,
            "attemptCount": len(attempts),
            "solved": solved,
            "attemptsToSolve": verdicts.index(VERDICT_OK) + 1 if solved else None,
            "wastedSubmissions": sum(v != VERDICT_OK for v in verdicts),
            "verdictSequence": verdicts,
            "firstAttemptAt": head["createdAt"],
            "solvedAt": ok["createdAt"] if ok else None,
            "timeToSolveSeconds": ok["createdAt"] - head["createdAt"] if ok else None,
            "firstAttemptRelativeSeconds": head["relativeTimeSeconds"],
            "solveOrderInContest": None,
            "abandoned": abandoned,
            "mistakeTags": [],
        })

    by_contest: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
    for c in chains:
        if c["inContest"] and c["solved"]:
            by_contest[c["contestId"]].append(c)
    for rows in by_contest.values():
        for order, c in enumerate(sorted(rows, key=lambda c: c["solvedAt"]), start=1):
            c["solveOrderInContest"] = order

    slow = mistakes.slow_thresholds(chains)
    for c in chains:
        c["mistakeTags"] = mistakes.classify(c, slow)
    chains.sort(key=lambda c: (c["firstAttemptAt"], c["key"]), reverse=True)
    return chains

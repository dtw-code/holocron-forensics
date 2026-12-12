"""Generate the C0 contract fixtures.

P1 tooling only. Run once; `fixtures/` is read-only for everyone after C0.

    py -3.13 scripts/gen_fixtures.py

Everything is derived from one synthetic-but-plausible submission history so the
aggregates in every fixture agree with fixtures/chains.json. The classifier and
aggregation here are FIXTURE-ONLY reference code: the shipped implementations
live in backend/app/mistakes.py (P1) and backend/app/analytics/ (P2).
"""
from __future__ import annotations

import json
import os
import random
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))
FIX = os.path.join(ROOT, "fixtures")

from app.constants import (  # noqa: E402
    ABANDON_WINDOW_SECONDS,
    EDGE_CASE_MIN_PASSED,
    MEMORY_BLOWUP_BYTES,
    MISREAD_MAX_PASSED,
    MISTAKE_LABELS,
    MISTAKE_WEIGHTS,
    OVERFLOW_MIN_RATING,
    OVERFLOW_TAGS,
    PATCH_LOOP_MAX_GAP_SECONDS,
    PATCH_LOOP_MIN_ATTEMPTS,
    RATING_BANDS,
    SLOW_IMPLEMENTATION_PERCENTILE,
    SUBMISSION_URL,
    TIME_BUCKETS,
    band_for_rating,
    bucket_for_minute,
)

HANDLE = "arjun_k"
GENERATED_AT = 1765200000  # 2025-12-08T… fixed so fixtures are byte-stable
rng = random.Random(7)

# ----------------------------------------------------------------- the history

TOPIC_POOL = {
    "A": ["implementation", "greedy"],
    "B": ["greedy", "math"],
    "C": ["binary search", "greedy", "math"],
    "D": ["dp", "data structures"],
    "E": ["graphs", "dp", "number theory"],
}
INDEX_RATING = {"A": 800, "B": 1100, "C": 1500, "D": 1700, "E": 1900}
PROBLEM_NAMES = {
    "A": ["Sum of Pairs", "Two Sticks", "Alternating Tiles", "Lucky Digits",
          "Minimal Moves", "Even Split", "String Shift", "Count the Gaps"],
    "B": ["Balanced Brackets", "Painting Fences", "Maximum Mex", "Sorted Walk",
          "Coin Rows", "Swap and Sort", "Prefix Puzzle", "Tree Watering"],
    "C": ["Perform Operations to Maximize Score", "Binary Hunt", "Segment Split",
          "Queries on a Permutation", "Make It Equal", "Candy Boxes",
          "Range Median", "Bitwise Ladder"],
    "D": ["Subsequence Counting", "Paths in a Grid", "Partition Game",
          "Tree Colouring", "Interval DP", "Stack Machine", "Two Arrays",
          "Minimum Cost Flowers"],
    "E": ["Shortest Cycle", "Number Theory Trip", "Graph Rebuild",
          "Digit DP Hard", "Matching Pairs", "Modular Walk", "Spanning Queries",
          "Primes and Paths"],
}

# 14 contests, roughly monthly across a full year: Dec 2025 -> Dec 2026. A year
# of history is what makes the per-bucket and per-month samples large enough to
# be stable; with 8 rounds the time-pressure buckets held 3 chains each and read
# as 0% or 100%.
CONTESTS = [
    (1922, "Codeforces Round 921 (Div. 2)", datetime(2025, 12, 13, 14, 35, tzinfo=timezone.utc)),
    (1930, "Educational Codeforces Round 161 (Div. 2)", datetime(2026, 1, 17, 14, 35, tzinfo=timezone.utc)),
    (1938, "Codeforces Round 929 (Div. 2)", datetime(2026, 2, 14, 14, 35, tzinfo=timezone.utc)),
    (1945, "Codeforces Round 934 (Div. 2)", datetime(2026, 3, 21, 14, 35, tzinfo=timezone.utc)),
    (1952, "Educational Codeforces Round 165 (Div. 2)", datetime(2026, 4, 11, 14, 35, tzinfo=timezone.utc)),
    (1961, "Codeforces Round 942 (Div. 2)", datetime(2026, 5, 9, 14, 35, tzinfo=timezone.utc)),
    (1967, "Educational Codeforces Round 168 (Div. 2)", datetime(2026, 6, 6, 14, 35, tzinfo=timezone.utc)),
    (1972, "Codeforces Round 949 (Div. 2)", datetime(2026, 7, 4, 14, 35, tzinfo=timezone.utc)),
    (1976, "Codeforces Round 952 (Div. 2)", datetime(2026, 7, 25, 14, 35, tzinfo=timezone.utc)),
    (1981, "Educational Codeforces Round 171 (Div. 2)", datetime(2026, 9, 5, 14, 35, tzinfo=timezone.utc)),
    (1987, "Codeforces Round 958 (Div. 2)", datetime(2026, 10, 10, 14, 35, tzinfo=timezone.utc)),
    (1992, "Codeforces Round 961 (Div. 2)", datetime(2026, 11, 14, 14, 35, tzinfo=timezone.utc)),
    (1998, "Codeforces Round 965 (Div. 2)", datetime(2026, 12, 5, 14, 35, tzinfo=timezone.utc)),
]

# (oldRating, newRating, rank) per contest, ending at 1512 with a 1534 peak.
RATING_WALK = [
    (1289, 1341, 6420),
    (1341, 1388, 5310),
    (1388, 1360, 7180),
    (1360, 1402, 4990),
    (1402, 1377, 6650),
    (1377, 1448, 5120),
    (1448, 1489, 4380),
    (1489, 1461, 6210),
    (1461, 1503, 3980),
    (1503, 1472, 5890),
    (1472, 1534, 3410),
    (1534, 1490, 6730),
    (1490, 1512, 4210),
]

# Practice problems, solved outside any contest, spread across the same months.
PRACTICE = [
    (1921, "C", datetime(2025, 12, 27, 19, 40, tzinfo=timezone.utc)),
    (1929, "D", datetime(2026, 1, 29, 20, 20, tzinfo=timezone.utc)),
    (1936, "C", datetime(2026, 2, 24, 18, 50, tzinfo=timezone.utc)),
    (1944, "E", datetime(2026, 3, 30, 21, 5, tzinfo=timezone.utc)),
    (1951, "D", datetime(2026, 4, 22, 19, 35, tzinfo=timezone.utc)),
    (1960, "C", datetime(2026, 5, 20, 19, 10, tzinfo=timezone.utc)),
    (1964, "D", datetime(2026, 6, 18, 20, 5, tzinfo=timezone.utc)),
    (1970, "C", datetime(2026, 7, 14, 18, 40, tzinfo=timezone.utc)),
    (1974, "E", datetime(2026, 8, 2, 21, 15, tzinfo=timezone.utc)),
    (1979, "D", datetime(2026, 8, 27, 19, 55, tzinfo=timezone.utc)),
    (1984, "C", datetime(2026, 9, 22, 20, 30, tzinfo=timezone.utc)),
    (1990, "D", datetime(2026, 10, 29, 18, 25, tzinfo=timezone.utc)),
    (1995, "C", datetime(2026, 11, 26, 21, 0, tzinfo=timezone.utc)),
]

_next_id = 290_100_001
_name_cursor: Counter = Counter()


def sub_id() -> int:
    global _next_id
    _next_id += rng.randint(137, 913)
    return _next_id


def problem_name(index: str) -> str:
    pool = PROBLEM_NAMES[index]
    n = pool[_name_cursor[index] % len(pool)]
    _name_cursor[index] += 1
    return n


def make_submission(**kw) -> dict:
    """One normalised submission row, exactly the contract's key order."""
    return {
        "id": kw["id"],
        "handle": HANDLE,
        "createdAt": kw["createdAt"],
        "relativeTimeSeconds": kw.get("relativeTimeSeconds"),
        "inContest": kw["inContest"],
        "contestId": kw.get("contestId"),
        "problemIndex": kw.get("problemIndex"),
        "problemKey": kw["problemKey"],
        "problemName": kw["problemName"],
        "problemRating": kw.get("problemRating"),
        "tags": kw["tags"],
        "participantType": kw["participantType"],
        "language": kw.get("language", "GNU C++20 (64)"),
        "verdict": kw["verdict"],
        "passedTestCount": kw["passedTestCount"],
        "timeConsumedMillis": kw["timeConsumedMillis"],
        "memoryConsumedBytes": kw["memoryConsumedBytes"],
    }


# Per rating band: (chance the first attempt is OK, chance it is eventually solved)
PROFILE_BY_RATING = {
    800: (0.88, 0.99),
    1100: (0.70, 0.95),
    1500: (0.42, 0.78),
    1700: (0.26, 0.55),
    1900: (0.10, 0.30),
}
FAIL_MIX = [
    ("WRONG_ANSWER", 0.55),
    ("TIME_LIMIT_EXCEEDED", 0.20),
    ("RUNTIME_ERROR", 0.09),
    ("COMPILATION_ERROR", 0.05),
    ("MEMORY_LIMIT_EXCEEDED", 0.07),
    ("IDLENESS_LIMIT_EXCEEDED", 0.04),
]


def pick_fail(rating: int, minute: int) -> str:
    """Later in a contest, and on harder problems, failures skew WA/TLE."""
    r = rng.random()
    if minute >= 60 and r < 0.62:
        return "WRONG_ANSWER"
    if rating >= 1700 and r < 0.30:
        return "TIME_LIMIT_EXCEEDED"
    acc = 0.0
    for verdict, p in FAIL_MIX:
        acc += p
        if r <= acc:
            return verdict
    return "WRONG_ANSWER"


def passed_for(verdict: str, minute: int) -> int:
    if verdict == "OK":
        return rng.randint(20, 60)
    if verdict == "COMPILATION_ERROR":
        return 0
    if verdict == "WRONG_ANSWER":
        # Rushed submissions die on the samples; considered ones die deep.
        return rng.randint(1, 2) if minute >= 55 or rng.random() < 0.45 else rng.randint(5, 24)
    if verdict == "TIME_LIMIT_EXCEEDED":
        return rng.randint(8, 30)
    if verdict == "RUNTIME_ERROR":
        return rng.randint(2, 14)
    if verdict == "MEMORY_LIMIT_EXCEEDED":
        return rng.randint(6, 18)
    return rng.randint(0, 3)  # IDLENESS


def build_attempts(index, rating, tags, contest_id, start_ts, in_contest, offset_min=0):
    """Return the ordered submission rows for one (problem, context) chain."""
    key = f"{contest_id}{index}"
    name = problem_name(index)
    p_first_ok, p_solved = PROFILE_BY_RATING[rating]
    solved = rng.random() < p_solved
    first_ok = solved and rng.random() < p_first_ok

    if first_ok:
        n_fail = 0
    elif solved:
        n_fail = rng.choices([1, 2, 3, 4], weights=[0.46, 0.28, 0.16, 0.10])[0]
    else:
        n_fail = rng.choices([1, 2, 3], weights=[0.45, 0.33, 0.22])[0]

    # When this chain starts, relative to the contest or the practice session.
    # The windows overlap on purpose: a real contestant skips around and comes
    # back, so every minute-bucket holds a mix of problem ratings. Without the
    # overlap the time-pressure panel would just be re-measuring difficulty.
    if in_contest:
        lo, hi = {"A": (1, 22), "B": (5, 46), "C": (14, 74),
                  "D": (28, 94), "E": (48, 106)}[index]
        base_min = max(1, rng.randint(lo, hi) + offset_min)
    else:
        base_min = rng.randint(2, 25)

    rows, t = [], base_min
    patchy = n_fail >= PATCH_LOOP_MIN_ATTEMPTS and rng.random() < 0.65
    for i in range(n_fail):
        verdict = pick_fail(rating, t)
        rel = int(t * 60)
        mem = MEMORY_BLOWUP_BYTES + rng.randint(1, 40) * 1024 * 1024 \
            if verdict == "MEMORY_LIMIT_EXCEEDED" else rng.randint(3, 40) * 1024 * 1024
        rows.append(make_submission(
            id=sub_id(),
            createdAt=start_ts + rel,
            relativeTimeSeconds=rel if in_contest else None,
            inContest=in_contest,
            contestId=contest_id,
            problemIndex=index,
            problemKey=key,
            problemName=name,
            problemRating=rating,
            tags=tags,
            participantType="CONTESTANT" if in_contest else "PRACTICE",
            verdict=verdict,
            passedTestCount=passed_for(verdict, t),
            timeConsumedMillis=1990 if verdict == "TIME_LIMIT_EXCEEDED" else rng.randint(15, 600),
            memoryConsumedBytes=mem,
        ))
        t += (rng.randint(2, 3) if patchy else rng.randint(6, 18))
    if solved:
        rel = int(t * 60)
        rows.append(make_submission(
            id=sub_id(),
            createdAt=start_ts + rel,
            relativeTimeSeconds=rel if in_contest else None,
            inContest=in_contest,
            contestId=contest_id,
            problemIndex=index,
            problemKey=key,
            problemName=name,
            problemRating=rating,
            tags=tags,
            participantType="CONTESTANT" if in_contest else "PRACTICE",
            verdict="OK",
            passedTestCount=passed_for("OK", t),
            timeConsumedMillis=rng.randint(15, 700),
            memoryConsumedBytes=rng.randint(3, 40) * 1024 * 1024,
        ))
    return rows


def generate_submissions() -> list[dict]:
    out: list[dict] = []
    for i, (cid, _cname, when) in enumerate(CONTESTS):
        start = int(when.timestamp())
        # The user climbs 1289 -> 1512 over this year, so they reach for E far
        # more often by the end than at the start. That ramp is what makes the
        # hard-problem mistake tags genuinely worsen over time rather than
        # drifting at random: the weakness is real, and it is getting exposed
        # more as the problems get harder.
        p_hard = 0.15 + 0.55 * (i / max(len(CONTESTS) - 1, 1))
        indexes = ["A", "B", "C", "D"] + (["E"] if rng.random() < p_hard else [])
        offset = rng.choice([0, 0, 0, 12, 22, 34])
        for index in indexes:
            out += build_attempts(index, INDEX_RATING[index], TOPIC_POOL[index],
                                  cid, start, in_contest=True, offset_min=offset)
    for (cid, index, when) in PRACTICE:
        out += build_attempts(index, INDEX_RATING[index], TOPIC_POOL[index],
                              cid, int(when.timestamp()), in_contest=False)
    out.sort(key=lambda s: s["createdAt"])
    return out


# ------------------------------------------------- chains + fixture classifier

def build_chains(subs: list[dict]) -> list[dict]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for s in subs:
        groups[f"{s['problemKey']}:{s['participantType']}"].append(s)

    chains = []
    now = max(s["createdAt"] for s in subs)
    for key, attempts in groups.items():
        attempts.sort(key=lambda s: s["createdAt"])
        head = attempts[0]
        verdicts = [a["verdict"] for a in attempts]
        solved = "OK" in verdicts
        ok_i = verdicts.index("OK") if solved else None
        failed = [a for a in attempts if a["verdict"] != "OK"]
        last_at = attempts[-1]["createdAt"]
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
            "attemptsToSolve": ok_i + 1 if solved else None,
            "wastedSubmissions": len(failed),
            "verdictSequence": verdicts,
            "firstAttemptAt": head["createdAt"],
            "solvedAt": attempts[ok_i]["createdAt"] if solved else None,
            "timeToSolveSeconds": attempts[ok_i]["createdAt"] - head["createdAt"] if solved else None,
            "firstAttemptRelativeSeconds": head["relativeTimeSeconds"],
            "solveOrderInContest": None,  # filled below
            "abandoned": (not solved) and (now - last_at) > ABANDON_WINDOW_SECONDS or
                         ((not solved) and head["inContest"]),
            "mistakeTags": [],
        })

    # solveOrderInContest: 1-based order the solves landed inside each contest.
    by_contest: dict[int, list[dict]] = defaultdict(list)
    for c in chains:
        if c["inContest"] and c["solved"]:
            by_contest[c["contestId"]].append(c)
    for rows in by_contest.values():
        for i, c in enumerate(sorted(rows, key=lambda c: c["solvedAt"]), start=1):
            c["solveOrderInContest"] = i

    # SLOW_IMPLEMENTATION needs a per-band 75th percentile of solve time.
    times: dict[str, list[int]] = defaultdict(list)
    for c in chains:
        if c["solved"] and c["timeToSolveSeconds"] is not None:
            times[band_for_rating(c["problemRating"])].append(c["timeToSolveSeconds"])
    p75 = {}
    for band, vals in times.items():
        vals = sorted(vals)
        if len(vals) >= 4:
            i = int(SLOW_IMPLEMENTATION_PERCENTILE * (len(vals) - 1))
            p75[band] = vals[i]

    for c in chains:
        c["mistakeTags"] = classify(c, p75)
    chains.sort(key=lambda c: c["firstAttemptAt"], reverse=True)
    return chains


def classify(chain: dict, p75: dict) -> list[str]:
    tags: list[str] = []
    rating = chain["problemRating"]
    topics = set(chain["tags"])
    verdicts = chain["verdictSequence"]

    for a in chain["attempts"]:
        v, passed = a["verdict"], a["passedTestCount"]
        if v == "WRONG_ANSWER":
            if passed <= MISREAD_MAX_PASSED:
                tags.append("MISREAD_STATEMENT")
            elif passed >= EDGE_CASE_MIN_PASSED:
                if topics & OVERFLOW_TAGS and rating and rating >= OVERFLOW_MIN_RATING and passed >= 10:
                    tags.append("OVERFLOW_SUSPECTED")
                else:
                    tags.append("EDGE_CASE_BOUNDARY")
        elif v == "TIME_LIMIT_EXCEEDED":
            tags.append("COMPLEXITY_TLE")
        elif v == "MEMORY_LIMIT_EXCEEDED" or a["memoryConsumedBytes"] >= MEMORY_BLOWUP_BYTES:
            tags.append("MEMORY_BLOWUP")
        elif v == "RUNTIME_ERROR":
            tags.append("RUNTIME_INDEX_ERROR")
        elif v == "COMPILATION_ERROR":
            tags.append("COMPILE_HASTE")
        elif v == "IDLENESS_LIMIT_EXCEEDED":
            tags.append("INTERACTIVE_FLUSH")

    failing = {v for v in verdicts if v != "OK"}
    if ("WRONG_ANSWER" in failing and "TIME_LIMIT_EXCEEDED" in failing) or len(failing) >= 3:
        tags.append("WRONG_ALGORITHM_CHOICE")

    fails = [a for a in chain["attempts"] if a["verdict"] != "OK"]
    if len(fails) >= PATCH_LOOP_MIN_ATTEMPTS:
        gaps = [b["createdAt"] - a["createdAt"] for a, b in zip(fails, fails[1:])]
        if gaps and all(g < PATCH_LOOP_MAX_GAP_SECONDS for g in gaps):
            tags.append("PATCH_LOOP")

    if chain["abandoned"] and fails:
        tags.append("GIVE_UP_ABANDONED")

    band = band_for_rating(rating)
    if chain["solved"] and band in p75 and chain["timeToSolveSeconds"] > p75[band]:
        tags.append("SLOW_IMPLEMENTATION")

    seen, uniq = set(), []
    for t in tags:
        if t not in seen:
            seen.add(t)
            uniq.append(t)
    return uniq


# ------------------------------------------------------------------- helpers

def rate(num, den) -> float:
    return round(num / den, 3) if den else 0.0


def url_for(sub: dict) -> str:
    return SUBMISSION_URL.format(contestId=sub["contestId"], id=sub["id"])


def first_attempt_ok(chain: dict) -> bool:
    return bool(chain["verdictSequence"]) and chain["verdictSequence"][0] == "OK"


def month_label(ts: int) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m")


def envelope(**extra) -> dict:
    return {"handle": HANDLE, "generatedAt": GENERATED_AT, **extra}


# ------------------------------------------------------------- the 9 fixtures

def fx_profile(subs, chains, rating_history) -> dict:
    attempted = len({c["problemKey"] for c in chains})
    solved = len({c["problemKey"] for c in chains if c["solved"]})
    wasted = sum(c["wastedSubmissions"] for c in chains)
    oks = sum(1 for s in subs if s["verdict"] == "OK")
    return envelope(
        rank="specialist",
        rating=1512,
        maxRating=1534,
        maxRank="specialist",
        avatar="https://userpic.codeforces.org/no-avatar.jpg",
        country="India",
        organization="KIIT",
        registeredAt=1704067200,
        ratingHistory=rating_history,
        totalSubmissions=len(subs),
        problemsAttempted=attempted,
        problemsSolved=solved,
        wastedSubmissions=wasted,
        overallAccuracy=rate(oks, len(subs)),
        firstAttemptAccuracy=rate(sum(1 for c in chains if first_attempt_ok(c)), len(chains)),
        contestCount=len(rating_history),
    )


def fx_mistakes(chains) -> dict:
    counts = Counter()
    problems = defaultdict(set)
    examples = defaultdict(list)
    for c in chains:
        for tag in c["mistakeTags"]:
            counts[tag] += 1
            problems[tag].add(c["problemKey"])
    total = sum(counts.values())

    for tag in counts:
        pool = [c for c in chains if tag in c["mistakeTags"]]
        pool.sort(key=lambda c: (-c["wastedSubmissions"], -c["firstAttemptAt"]))
        for c in pool[:3]:
            fail = next((a for a in c["attempts"] if a["verdict"] != "OK"), c["attempts"][0])
            examples[tag].append({
                "problemKey": c["problemKey"],
                "problemName": c["problemName"],
                "problemRating": c["problemRating"],
                "contestId": c["contestId"],
                "verdictSequence": c["verdictSequence"],
                "attemptCount": c["attemptCount"],
                "url": url_for(fail),
            })

    rows = [{
        "tag": tag,
        "label": MISTAKE_LABELS[tag],
        "count": n,
        "share": rate(n, total),
        "severity": MISTAKE_WEIGHTS[tag],
        "affectedProblems": len(problems[tag]),
        "examples": examples[tag],
    } for tag, n in counts.most_common()]

    return envelope(totalChains=len(chains), totalMistakes=total, mistakes=rows)


def fx_recurring(chains) -> dict:
    agg = defaultdict(lambda: {"occ": 0, "problems": set(), "wasted": 0,
                               "first": None, "last": None, "examples": [],
                               "stamps": []})
    for c in chains:
        for tag in c["mistakeTags"]:
            for topic in c["tags"]:
                a = agg[(tag, topic)]
                a["occ"] += 1
                a["problems"].add(c["problemKey"])
                a["wasted"] += c["wastedSubmissions"]
                a["stamps"].append(c["firstAttemptAt"])
                ts = c["firstAttemptAt"]
                a["first"] = ts if a["first"] is None else min(a["first"], ts)
                a["last"] = ts if a["last"] is None else max(a["last"], ts)
                if c["problemKey"] not in a["examples"] and len(a["examples"]) < 3:
                    a["examples"].append(c["problemKey"])

    lo = min(c["firstAttemptAt"] for c in chains)
    hi = max(c["firstAttemptAt"] for c in chains)
    third = (hi - lo) / 3 or 1

    clusters = []
    for (tag, topic), a in agg.items():
        if a["occ"] < 2:
            continue
        old = sum(1 for t in a["stamps"] if t < lo + third)
        new = sum(1 for t in a["stamps"] if t > hi - third)
        trend = "worsening" if new > old else "improving" if new < old else "stable"
        sev = MISTAKE_WEIGHTS[tag]
        clusters.append({
            "tag": tag,
            "label": MISTAKE_LABELS[tag],
            "topic": topic,
            "occurrences": a["occ"],
            "affectedProblems": len(a["problems"]),
            "wastedSubmissions": a["wasted"],
            "severity": sev,
            "score": round(a["occ"] * sev * (1 + a["wasted"] / max(a["occ"], 1)), 1),
            "trend": trend,
            "firstSeen": a["first"],
            "lastSeen": a["last"],
            "exampleProblemKeys": a["examples"],
        })
    clusters.sort(key=lambda c: -c["score"])
    return envelope(clusters=clusters[:12])


def fx_contests(chains, rating_history) -> dict:
    meta = {r["contestId"]: r for r in rating_history}
    by_contest = defaultdict(list)
    for c in chains:
        if c["inContest"] and c["contestId"] in meta:
            by_contest[c["contestId"]].append(c)

    rows = []
    for cid, cs in by_contest.items():
        r = meta[cid]
        solved_chains = sorted([c for c in cs if c["solved"]], key=lambda c: c["solvedAt"])
        solve_order = [c["problemIndex"] for c in solved_chains]
        expected = sorted(solve_order)
        # Minutes spent, not minutes between submissions. A problem solved on
        # the first attempt would otherwise read as 0, so the clock starts at
        # the user's previous submission in this round (or the contest start):
        # that gap is the reading-and-writing time the problem actually cost.
        stamps = sorted(a["createdAt"] for c in cs for a in c["attempts"])
        start_ts = r["ratingUpdateTimeSeconds"] - 9000
        mpp = {}
        for c in sorted(cs, key=lambda c: c["problemIndex"]):
            end = c["solvedAt"] if c["solved"] else c["attempts"][-1]["createdAt"]
            prior = [t for t in stamps if t < c["firstAttemptAt"]]
            begin = max(prior) if prior else start_ts
            mpp[c["problemIndex"]] = round(max(1.0, (end - begin) / 60), 1)
        tags = []
        for c in cs:
            for t in c["mistakeTags"]:
                if t not in tags:
                    tags.append(t)
        rows.append({
            "contestId": cid,
            "contestName": r["contestName"],
            "startedAt": r["ratingUpdateTimeSeconds"] - 9000,
            "ratingBefore": r["oldRating"],
            "ratingAfter": r["newRating"],
            "ratingDelta": r["newRating"] - r["oldRating"],
            "rank": r["rank"],
            "problemsAttempted": len(cs),
            "problemsSolved": len(solved_chains),
            "wastedSubmissions": sum(c["wastedSubmissions"] for c in cs),
            "abandonedCount": sum(1 for c in cs if c["abandoned"]),
            "solveOrder": solve_order,
            "expectedOrder": expected,
            "outOfOrder": solve_order != expected,
            "minutesPerProblem": mpp,
            "mistakeTags": tags,
        })
    rows.sort(key=lambda r: -r["startedAt"])
    return envelope(contests=rows)


def fx_difficulty(chains, user_rating) -> dict:
    buckets = defaultdict(list)
    for c in chains:
        buckets[band_for_rating(c["problemRating"])].append(c)

    bands = []
    for label, low, high in RATING_BANDS:
        cs = buckets.get(label)
        if not cs:
            continue
        solved = [c for c in cs if c["solved"]]
        mix = Counter(t for c in cs for t in c["mistakeTags"])
        bands.append({
            "band": label,
            "low": low,
            "high": high,
            "attempted": len(cs),
            "solved": len(solved),
            "successRate": rate(len(solved), len(cs)),
            "firstAttemptAccuracy": rate(sum(1 for c in cs if first_attempt_ok(c)), len(cs)),
            "avgAttemptsToSolve": round(
                statistics.fmean([c["attemptsToSolve"] for c in solved]), 2) if solved else 0.0,
            "avgMinutesToSolve": round(
                statistics.fmean([c["timeToSolveSeconds"] / 60 for c in solved]), 1) if solved else 0.0,
            "mistakeMix": dict(mix.most_common()),
            "cliff": False,
        })

    cliff_band = None
    rated = [b for b in bands if b["low"] is not None]
    # The cliff is the lowest band AT OR ABOVE the user's own rating where the
    # success rate falls more than 25 points below the band beneath it.
    for prev, cur in zip(rated, rated[1:]):
        if cur["high"] is not None and cur["high"] >= (user_rating or 0) \
                and prev["successRate"] - cur["successRate"] > 0.25:
            cur["cliff"] = True
            cliff_band = cur["band"]
            break
    return envelope(userRating=user_rating, bands=bands, cliffBand=cliff_band)


def fx_timepressure(chains, subs) -> dict:
    in_contest = [s for s in subs if s["inContest"] and s["relativeTimeSeconds"] is not None]
    firsts = {}
    for c in chains:
        if c["inContest"] and c["firstAttemptRelativeSeconds"] is not None:
            firsts.setdefault(bucket_for_minute(c["firstAttemptRelativeSeconds"] // 60), []).append(c)

    rows = []
    for key, label, _lo, _hi in TIME_BUCKETS:
        ss = [s for s in in_contest if bucket_for_minute(s["relativeTimeSeconds"] // 60) == key]
        cs = firsts.get(key, [])
        mix = Counter(t for c in cs for t in c["mistakeTags"])
        rows.append({
            "bucket": key,
            "label": label,
            "submissions": len(ss),
            "firstAttemptAccuracy": rate(sum(1 for c in cs if first_attempt_ok(c)), len(cs)),
            "wastedShare": rate(sum(1 for s in ss if s["verdict"] != "OK"), len(ss)),
            "topMistakeTag": mix.most_common(1)[0][0] if mix else None,
        })

    non_empty = [r for r in rows if r["submissions"] > 0]
    first_acc = non_empty[0]["firstAttemptAccuracy"] if non_empty else 0.0
    last_acc = non_empty[-1]["firstAttemptAccuracy"] if non_empty else 0.0
    penalty = round(first_acc - last_acc, 3)
    if penalty > 0.03:
        verdict = (f"First-attempt accuracy drops {round(penalty * 100)} points between the "
                   f"opening 30 minutes and {non_empty[-1]['label'].lower()}")
    elif penalty < -0.03:
        verdict = (f"Accuracy improves {abs(round(penalty * 100))} points late in contests — "
                   "you start faster than you think and settle down")
    else:
        verdict = "Accuracy holds steady across the contest; time pressure is not your main leak"
    return envelope(buckets=rows, rushPenalty=penalty, verdict=verdict)


def fx_longitudinal(chains, rating_history) -> dict:
    by_month = defaultdict(list)
    for c in chains:
        by_month[month_label(c["firstAttemptAt"])].append(c)

    deltas, contests_in = Counter(), Counter()
    for r in rating_history:
        m = month_label(r["ratingUpdateTimeSeconds"])
        deltas[m] += r["newRating"] - r["oldRating"]
        contests_in[m] += 1

    windows = []
    for label in sorted(by_month):
        cs = by_month[label]
        n_contests = contests_in.get(label, 0)
        dt = datetime.strptime(label, "%Y-%m").replace(tzinfo=timezone.utc)
        windows.append({
            "periodStart": int(dt.timestamp()),
            "label": label,
            "contests": n_contests,
            "ratingDelta": deltas.get(label, 0),
            "firstAttemptAccuracy": rate(sum(1 for c in cs if first_attempt_ok(c)), len(cs)),
            "wastedPerContest": round(
                sum(c["wastedSubmissions"] for c in cs) / n_contests, 2) if n_contests else 0.0,
            "tagCounts": dict(Counter(t for c in cs for t in c["mistakeTags"]).most_common()),
        })

    accs = [w["firstAttemptAccuracy"] for w in windows]
    spread = statistics.stdev(accs) if len(accs) > 1 else 0.0
    consistency = round(max(0.0, min(1.0, 1 - spread / 0.5)), 2)

    def share(ws):
        tot = sum(sum(w["tagCounts"].values()) for w in ws) or 1
        c = Counter()
        for w in ws:
            c.update(w["tagCounts"])
        return {t: n / tot for t, n in c.items()}

    early, late = share(windows[:3]), share(windows[-3:])
    improving = sorted(t for t, s in early.items() if late.get(t, 0.0) <= s * 0.6)
    present = Counter(t for w in windows for t in w["tagCounts"])
    persistent = sorted(t for t, n in present.items()
                        if n >= 0.6 * len(windows) and t not in improving)
    return envelope(windows=windows, consistencyScore=consistency,
                    improving=improving, persistent=persistent)


def fx_report(chains, recurring, difficulty, timepressure, longitudinal) -> dict:
    def evidence_for(tag, n=3):
        pool = [c for c in chains if tag in c["mistakeTags"]]
        pool.sort(key=lambda c: (-c["wastedSubmissions"], -c["firstAttemptAt"]))
        out = []
        for c in pool[:n]:
            fail = next((a for a in c["attempts"] if a["verdict"] != "OK"), c["attempts"][0])
            out.append({
                "problemKey": c["problemKey"],
                "problemName": c["problemName"],
                "verdictSequence": c["verdictSequence"],
                "url": url_for(fail),
            })
        return out

    findings = []

    # Highest-scoring clusters, but one per tag AND one per topic: three
    # findings that all said "on dp problems" would read as a bug, not a
    # pattern, and a report of six near-identical cards helps nobody.
    top, used_tags, used_topics = [], set(), set()
    for cl in recurring["clusters"]:
        if cl["tag"] in used_tags or cl["topic"] in used_topics:
            continue
        top.append(cl)
        used_tags.add(cl["tag"])
        used_topics.add(cl["topic"])
        if len(top) == 3:
            break

    for i, cl in enumerate(top, start=1):
        findings.append({
            "id": f"f{i}",
            "title": f"{cl['label']} keeps costing you {cl['topic']} problems",
            "severity": "high" if i == 1 else "medium",
            "confidence": round(min(1.0, cl["occurrences"] / 15), 2),
            "statistic": (f"{cl['occurrences']} chains tagged {cl['label'].lower()} on "
                          f"{cl['topic']} problems across {cl['affectedProblems']} problems, "
                          f"costing {cl['wastedSubmissions']} wasted submissions"),
            "evidence": evidence_for(cl["tag"]),
            "objective": {
                "MISREAD_STATEMENT": "Before you submit, restate the binding constraint in one line in a comment",
                "COMPLEXITY_TLE": "Compute the worst-case operation count from n before you start typing",
                "PATCH_LOOP": "After two failed submissions, stop coding and re-read the statement end to end",
                "EDGE_CASE_BOUNDARY": "Run n=1, n=max and an all-equal case by hand before submitting",
                "OVERFLOW_SUSPECTED": "Default to 64-bit integers on every multiply in a math problem",
                "WRONG_ALGORITHM_CHOICE": "Write the intended complexity on paper before implementing",
                "GIVE_UP_ABANDONED": "Timebox a problem at 25 minutes, then move on and come back",
                "RUNTIME_INDEX_ERROR": "Size every array to n+2 and assert your indices in a local build",
                "COMPILE_HASTE": "Compile locally once before every submission, no exceptions",
                "SLOW_IMPLEMENTATION": "Practise the template for this topic until it is muscle memory",
                "MEMORY_BLOWUP": "Count the bytes your largest array needs against the memory limit",
                "INTERACTIVE_FLUSH": "Flush after every interactive write, every time",
            }.get(cl["tag"], "Re-read the statement before your second submission"),
            "relatedTags": [cl["tag"]],
        })

    cliff = next((b for b in difficulty["bands"] if b["cliff"]), None)
    if cliff:
        below = difficulty["bands"][difficulty["bands"].index(cliff) - 1]
        top_tag = next(iter(cliff["mistakeMix"]), "MISREAD_STATEMENT")
        findings.append({
            "id": f"f{len(findings) + 1}",
            "title": f"Your success rate falls off a cliff at {cliff['band']}",
            "severity": "high",
            "confidence": round(min(1.0, cliff["attempted"] / 15), 2),
            "statistic": (f"You solve {round(below['successRate'] * 100)}% of {below['band']} problems "
                          f"but only {round(cliff['successRate'] * 100)}% at {cliff['band']}, "
                          f"on {cliff['attempted']} attempts"),
            "evidence": evidence_for(top_tag, 2),
            "objective": (f"Spend the next two weeks solving only {cliff['band']} problems, "
                          "one a day, with no time limit"),
            "relatedTags": [top_tag],
        })

    tp = timepressure
    if abs(tp["rushPenalty"]) > 0.03:
        late = [b for b in tp["buckets"] if b["submissions"] > 0][-1]
        findings.append({
            "id": f"f{len(findings) + 1}",
            "title": "Late-contest submissions are your least accurate",
            "severity": "medium",
            "confidence": round(min(1.0, late["submissions"] / 15), 2),
            "statistic": (f"First-attempt accuracy is {round(tp['buckets'][0]['firstAttemptAccuracy'] * 100)}% "
                          f"in the first 30 minutes and {round(late['firstAttemptAccuracy'] * 100)}% "
                          f"{late['label'].lower()}, across {late['submissions']} submissions"),
            "evidence": evidence_for(late["topMistakeTag"] or "MISREAD_STATEMENT", 2),
            "objective": "In the last 30 minutes, read the statement twice before writing any code",
            "relatedTags": [late["topMistakeTag"]] if late["topMistakeTag"] else [],
        })

    if longitudinal["persistent"]:
        tag = longitudinal["persistent"][0]
        months = sum(1 for w in longitudinal["windows"] if tag in w["tagCounts"])
        findings.append({
            "id": f"f{len(findings) + 1}",
            "title": f"{MISTAKE_LABELS[tag]} has not improved in {months} months",
            "severity": "medium",
            "confidence": round(min(1.0, months / 8), 2),
            "statistic": (f"{MISTAKE_LABELS[tag]} appears in {months} of "
                          f"{len(longitudinal['windows'])} months of history, with no downward trend"),
            "evidence": evidence_for(tag, 2),
            "objective": "Pick this one weakness and drill it exclusively for a week",
            "relatedTags": [tag],
        })

    findings = findings[:6]
    lead = recurring["clusters"][0]
    headline = (f"{lead['label']} on {lead['topic']} problems is your most expensive habit — "
                f"{lead['wastedSubmissions']} wasted submissions across "
                f"{lead['affectedProblems']} problems")
    return envelope(headline=headline, findings=findings)


# ------------------------------------------------------------------------ main

def main() -> None:
    os.makedirs(FIX, exist_ok=True)
    subs = generate_submissions()
    chains = build_chains(subs)

    rating_history = [{
        "contestId": cid,
        "contestName": cname,
        "rank": rank,
        "ratingUpdateTimeSeconds": int(when.timestamp()) + 9000,
        "oldRating": old,
        "newRating": new,
    } for (cid, cname, when), (old, new, rank) in zip(CONTESTS, RATING_WALK)]

    profile = fx_profile(subs, chains, rating_history)
    mistakes = fx_mistakes(chains)
    recurring = fx_recurring(chains)
    contests = fx_contests(chains, rating_history)
    difficulty = fx_difficulty(chains, profile["rating"])
    timepressure = fx_timepressure(chains, subs)
    longitudinal = fx_longitudinal(chains, rating_history)
    report = fx_report(chains, recurring, difficulty, timepressure, longitudinal)

    out = {
        "chains.json": envelope(chains=chains),
        "profile.json": profile,
        "mistakes.json": mistakes,
        "recurring.json": recurring,
        "contests.json": contests,
        "difficulty.json": difficulty,
        "timepressure.json": timepressure,
        "longitudinal.json": longitudinal,
        "report.json": report,
        "submissions.json": envelope(submissions=subs),
    }
    for name, payload in out.items():
        with open(os.path.join(FIX, name), "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
            f.write("\n")
        print(f"  {name:22s} {os.path.getsize(os.path.join(FIX, name)):>8,} bytes")

    print(f"\n{len(subs)} submissions, {len(chains)} chains, "
          f"{mistakes['totalMistakes']} mistake tags, "
          f"{len(recurring['clusters'])} clusters, {len(report['findings'])} findings")
    print(f"cliffBand={difficulty['cliffBand']} rushPenalty={timepressure['rushPenalty']} "
          f"consistency={longitudinal['consistencyScore']}")


if __name__ == "__main__":
    main()

from math import ceil

from ..constants import MISTAKE_LABELS, SUBMISSION_URL, VERDICT_OK, band_for_rating
from . import contest_behaviour, difficulty, longitudinal, recurring, time_pressure

REPORT_LABELS = {
    "MISREAD_STATEMENT": "Possible statement misreads",
    "WRONG_ALGORITHM_CHOICE": "Possible algorithm mismatches",
}
TIME_WINDOWS = {
    "30-60": "from minute 30 up to minute 60",
    "60-90": "from minute 60 up to minute 90",
    "90+": "at or after minute 90",
}

OBJECTIVES = {
    "MISREAD_STATEMENT": "Before submitting, restate the binding constraints and check the smallest legal input.",
    "EDGE_CASE_BOUNDARY": "Run tests at the minimum, maximum, and boundary values before submitting.",
    "OVERFLOW_SUSPECTED": "Calculate the largest intermediate value and choose an integer type that can hold it.",
    "COMPLEXITY_TLE": "Estimate the worst-case operation count at the maximum input size.",
    "MEMORY_BLOWUP": "Estimate peak memory for the largest input before allocating your data structures.",
    "RUNTIME_INDEX_ERROR": "Trace each index and divisor on the smallest legal inputs before submitting.",
    "COMPILE_HASTE": "Compile locally and run the samples before submitting.",
    "INTERACTIVE_FLUSH": "Check that each query is flushed before waiting for the judge's reply.",
    "WRONG_ALGORITHM_CHOICE": "Write down the invariant and worst-case complexity before choosing an approach.",
    "PATCH_LOOP": "After a failed submission, reproduce the failure locally before changing the code.",
    "GIVE_UP_ABANDONED": "Schedule an upsolve and write down the observation that unblocks the problem.",
    "SLOW_IMPLEMENTATION": "Practice implementing the core routine from scratch and time the session.",
}


def evidence_for(chains: list[dict], first_only: bool = False) -> list[dict]:
    evidence = []
    seen = set()
    for chain in sorted(chains, key=lambda c: (c["firstAttemptAt"], c["key"]), reverse=True):
        attempts = chain["attempts"][:1] if first_only else chain["attempts"]
        candidates = [a for a in attempts if a["contestId"] is not None]
        if not candidates:
            continue
        attempt = next((a for a in candidates if a["verdict"] != VERDICT_OK), candidates[0])
        if attempt["id"] in seen:
            continue
        seen.add(attempt["id"])
        evidence.append({
            "problemKey": chain["problemKey"], "problemName": chain["problemName"],
            "verdictSequence": chain["verdictSequence"],
            "url": SUBMISSION_URL.format(contestId=attempt["contestId"], id=attempt["id"]),
        })
        if len(evidence) == 3:
            break
    return evidence


def build(chains: list[dict], submissions: list[dict], meta: dict) -> dict:
    clusters = recurring.build(chains, submissions, meta)["clusters"]
    contests = contest_behaviour.build(chains, submissions, meta)["contests"]
    levels = difficulty.build(chains, submissions, meta)
    pressure = time_pressure.build(chains, submissions, meta)
    history = longitudinal.build(chains, submissions, meta)
    candidates = []

    def add(kind, score, title, count, statistic, examples, objective, tags, first_only=False):
        evidence = evidence_for(examples, first_only)
        if len(evidence) >= 2:
            candidates.append((kind, score, {
                "title": title, "confidence": min(1.0, count / 15),
                "statistic": statistic, "evidence": evidence,
                "objective": objective, "relatedTags": tags,
            }))

    for cluster in clusters:
        tag, topic = cluster["tag"], cluster["topic"]
        matches = [c for c in chains if tag in c["mistakeTags"] and topic in c["tags"]]
        add(
            "recurring", cluster["score"], f"{REPORT_LABELS.get(tag, cluster['label'])} on problems tagged {topic!r}",
            cluster["occurrences"],
            f"This pattern appeared in {cluster['occurrences']} attempt chains across "
            f"{cluster['affectedProblems']} problems, with {cluster['wastedSubmissions']} failed submissions.",
            matches, OBJECTIVES[tag], [tag],
        )

    if levels["cliffBand"]:
        index = next(i for i, row in enumerate(levels["bands"]) if row["cliff"])
        band, previous = levels["bands"][index], levels["bands"][index - 1]
        label = band["band"]
        matches = [c for c in chains if band_for_rating(c["problemRating"]) == label and not c["solved"]]
        add(
            "cliff", 2 * len(matches), f"Your solve rate drops in the {label} rating band",
            band["attempted"],
            f"You solved {band['solved']} of {band['attempted']} problems in {label}, "
            f"compared with {previous['solved']} of {previous['attempted']} in {previous['band']}.",
            matches, "Upsolve two problems from this rating band and review the approach for each.",
            sorted(band["mistakeMix"], key=lambda tag: (-band["mistakeMix"][tag], tag))[:3],
        )

    if pressure["rushPenalty"] > 0:
        last = next(row for row in reversed(pressure["buckets"]) if row["submissions"])
        first_attempts = time_pressure.first_attempts_by_bucket(chains)
        group = first_attempts[last["bucket"]]
        early = first_attempts["0-30"]
        failures = [c for c in group if c["attempts"][0]["verdict"] != VERDICT_OK]
        early_ok = sum(c["attempts"][0]["verdict"] == VERDICT_OK for c in early)
        add(
            "pressure", 2 * len(failures), "First attempts get less accurate later in contests",
            len(group),
            f"You passed {len(group) - len(failures)} of {len(group)} first attempts "
            f"{TIME_WINDOWS[last['bucket']]}, compared with {early_ok} of {len(early)} in the first 30 minutes.",
            failures, "Reserve the final minute before submitting to check constraints and run a boundary case.",
            [last["topMistakeTag"]] if last["topMistakeTag"] else [], first_only=True,
        )

    abandoned_contests = [row for row in contests if row["abandonedCount"]]
    abandoned_count = sum(row["abandonedCount"] for row in abandoned_contests)
    matches = [c for c in chains if c["inContest"] and c["contestId"] is not None and c["abandoned"]]
    add(
        "contests", 2 * abandoned_count, "You leave attempted contest problems unsolved",
        abandoned_count,
        f"You abandoned {abandoned_count} attempted problems across {len(abandoned_contests)} contests.",
        matches, OBJECTIVES["GIVE_UP_ABANDONED"], ["GIVE_UP_ABANDONED"],
    )

    for tag in history["persistent"]:
        windows = history["windows"]
        present = sum(tag in row["tagCounts"] for row in windows)
        if present < 2:
            continue
        matches = [c for c in chains if tag in c["mistakeTags"]]
        add(
            "history", len(matches), f"Recurring pattern across months for {REPORT_LABELS.get(tag, MISTAKE_LABELS[tag]).lower()}", len(matches),
            f"This pattern appeared in {len(matches)} attempt chains over "
            f"{present} of {len(windows)} tracked months.",
            matches, OBJECTIVES[tag], [tag],
        )

    candidates.sort(key=lambda entry: (-entry[1], entry[2]["title"]))
    required = set()
    for kind in ("recurring", "cliff", "pressure"):
        index = next((i for i, entry in enumerate(candidates) if entry[0] == kind), None)
        if index is not None:
            required.add(index)
    selected = set(required)
    for index in range(len(candidates)):
        if len(selected) == 6:
            break
        selected.add(index)
    findings = []
    for rank, index in enumerate(sorted(selected)):
        _, score, finding = candidates[index]
        tied_rank = sum(other_score > score for _, other_score, _ in candidates)
        third = ceil(len(candidates) / 3)
        severity = "high" if tied_rank < third else "medium" if tied_rank < 2 * third else "low"
        findings.append({"id": f"f{rank + 1}", "severity": severity, **finding})

    headline = "There are too few linked submissions to identify a supported pattern."
    if findings:
        top = findings[0]
        headline = f"{top['title']} ({top['statistic'].rstrip('.')})."
    return {"handle": meta["handle"], "generatedAt": meta["generatedAt"],
            "headline": headline, "findings": findings}

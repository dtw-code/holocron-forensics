from collections import Counter, defaultdict

from ..constants import CF_NO_RELATIVE_TIME, TIME_BUCKETS, VERDICT_OK, bucket_for_minute


def submission_bucket(submission: dict) -> str | None:
    seconds = submission["relativeTimeSeconds"]
    if not submission["inContest"] or seconds is None or seconds == CF_NO_RELATIVE_TIME:
        return None
    return bucket_for_minute(seconds // 60)


def first_attempts_by_bucket(chains: list[dict]) -> dict:
    groups = defaultdict(list)
    for chain in chains:
        if chain["attempts"]:
            bucket = submission_bucket(chain["attempts"][0])
            if bucket is not None:
                groups[bucket].append(chain)
    return groups


def build(chains: list[dict], submissions: list[dict], meta: dict) -> dict:
    groups = defaultdict(list)
    for submission in submissions:
        bucket = submission_bucket(submission)
        if bucket is not None:
            groups[bucket].append(submission)

    tags = defaultdict(Counter)
    for chain in chains:
        # The classifier labels a chain. Count each tag once per bucket
        # where that chain had a failed submission.
        failed_buckets = {
            submission_bucket(attempt)
            for attempt in chain["attempts"] if attempt["verdict"] != VERDICT_OK
        }
        for bucket in failed_buckets - {None}:
            tags[bucket].update(chain["mistakeTags"])

    first_attempts = first_attempts_by_bucket(chains)
    buckets = []
    for key, label, _, _ in TIME_BUCKETS:
        group, first = groups[key], first_attempts[key]
        buckets.append({
            "bucket": key,
            "label": label,
            "submissions": len(group),
            "firstAttemptAccuracy": (
                sum(c["attempts"][0]["verdict"] == VERDICT_OK for c in first) / len(first)
                if first else 0.0
            ),
            "wastedShare": sum(a["verdict"] != VERDICT_OK for a in group) / len(group)
            if group else 0.0,
            "topMistakeTag": min(tags[key], key=lambda tag: (-tags[key][tag], tag), default=None),
        })

    last = next((row for row in reversed(buckets) if row["submissions"]), None)
    penalty = 0.0
    verdict = "There are too few first attempts to compare early and late accuracy."
    if last and last is not buckets[0] and first_attempts["0-30"] and first_attempts[last["bucket"]]:
        penalty = buckets[0]["firstAttemptAccuracy"] - last["firstAttemptAccuracy"]
        points = f"{abs(penalty) * 100:.3g}"
        if penalty > 0:
            verdict = f"First-attempt accuracy drops {points} percentage points in the last active bucket."
        elif penalty < 0:
            verdict = f"First-attempt accuracy rises {points} percentage points in the last active bucket."
        else:
            verdict = "First-attempt accuracy holds across the early and last active buckets."
    return {
        "handle": meta["handle"], "generatedAt": meta["generatedAt"],
        "buckets": buckets, "rushPenalty": penalty, "verdict": verdict,
    }

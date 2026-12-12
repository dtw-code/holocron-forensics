"""Frozen contract constants. Owned by P1. Read-only for P2 and P3.

Nothing in this file changes without a CONTRACT CHANGE post in chat.
"""

# ---------------------------------------------------------------- mistake tags

MISTAKE_TAGS = [
    "MISREAD_STATEMENT",
    "EDGE_CASE_BOUNDARY",
    "OVERFLOW_SUSPECTED",
    "COMPLEXITY_TLE",
    "MEMORY_BLOWUP",
    "RUNTIME_INDEX_ERROR",
    "COMPILE_HASTE",
    "INTERACTIVE_FLUSH",
    "WRONG_ALGORITHM_CHOICE",
    "PATCH_LOOP",
    "GIVE_UP_ABANDONED",
    "SLOW_IMPLEMENTATION",
]

MISTAKE_LABELS = {
    "MISREAD_STATEMENT": "Misread the statement",
    "EDGE_CASE_BOUNDARY": "Missed an edge case",
    "OVERFLOW_SUSPECTED": "Suspected integer overflow",
    "COMPLEXITY_TLE": "Too slow for the constraints",
    "MEMORY_BLOWUP": "Memory blown",
    "RUNTIME_INDEX_ERROR": "Crash: index, division or recursion",
    "COMPILE_HASTE": "Submitted without compiling",
    "INTERACTIVE_FLUSH": "Interactive problem, output not flushed",
    "WRONG_ALGORITHM_CHOICE": "Wrong approach, not a bug",
    "PATCH_LOOP": "Patching instead of re-reading",
    "GIVE_UP_ABANDONED": "Abandoned after failing",
    "SLOW_IMPLEMENTATION": "Slow to implement",
}

MISTAKE_WEIGHTS = {
    "COMPLEXITY_TLE": 3,
    "WRONG_ALGORITHM_CHOICE": 3,
    "OVERFLOW_SUSPECTED": 2,
    "EDGE_CASE_BOUNDARY": 2,
    "MISREAD_STATEMENT": 2,
    "PATCH_LOOP": 2,
    "GIVE_UP_ABANDONED": 2,
    "MEMORY_BLOWUP": 1,
    "RUNTIME_INDEX_ERROR": 1,
    "COMPILE_HASTE": 1,
    "INTERACTIVE_FLUSH": 1,
    "SLOW_IMPLEMENTATION": 1,
}

# --------------------------------------------------------------- rating bands

# (band label, low, high). `low`/`high` are inclusive. "unrated" is a sentinel
# band for problems where problemRating is None; it is never a cliff candidate.
RATING_BANDS = [
    ("<1000", 0, 999),
    ("1000-1199", 1000, 1199),
    ("1200-1399", 1200, 1399),
    ("1400-1599", 1400, 1599),
    ("1600-1799", 1600, 1799),
    ("1800-1999", 1800, 1999),
    ("2000-2199", 2000, 2199),
    ("2200+", 2200, 10000),
    ("unrated", None, None),
]

RATING_BAND_LABELS = [b[0] for b in RATING_BANDS]
UNRATED_BAND = "unrated"


def band_for_rating(rating):
    """Map a problemRating (int or None) to a frozen band label."""
    if rating is None:
        return UNRATED_BAND
    for label, low, high in RATING_BANDS:
        if low is None:
            continue
        if low <= rating <= high:
            return label
    return UNRATED_BAND


# ---------------------------------------------------------------- time buckets

# (bucket key, label, low minute inclusive, high minute exclusive)
TIME_BUCKETS = [
    ("0-30", "First 30 min", 0, 30),
    ("30-60", "30 to 60 min", 30, 60),
    ("60-90", "60 to 90 min", 60, 90),
    ("90+", "After 90 min", 90, 10 ** 6),
]

TIME_BUCKET_KEYS = [b[0] for b in TIME_BUCKETS]
TIME_BUCKET_LABELS = {b[0]: b[1] for b in TIME_BUCKETS}


def bucket_for_minute(minute):
    """Map a minute offset inside a contest to a frozen bucket key."""
    if minute is None or minute < 0:
        return None
    for key, _label, low, high in TIME_BUCKETS:
        if low <= minute < high:
            return key
    return TIME_BUCKET_KEYS[-1]


# --------------------------------------------------------------------- enums

TRENDS = ["worsening", "stable", "improving"]
SEVERITIES = ["high", "medium", "low"]

VERDICT_OK = "OK"
FAILING_VERDICTS = [
    "WRONG_ANSWER",
    "TIME_LIMIT_EXCEEDED",
    "MEMORY_LIMIT_EXCEEDED",
    "RUNTIME_ERROR",
    "COMPILATION_ERROR",
    "IDLENESS_LIMIT_EXCEEDED",
    "CHALLENGED",
    "SKIPPED",
]

# Codeforces sends this for out-of-contest submissions; we normalise it to None.
CF_NO_RELATIVE_TIME = 1_000_000_000

# Classifier thresholds, referenced by mistakes.py and documented in the README.
MISREAD_MAX_PASSED = 2
EDGE_CASE_MIN_PASSED = 5
OVERFLOW_MIN_RATING = 1400
OVERFLOW_TAGS = {"math", "number theory", "combinatorics"}
MEMORY_BLOWUP_BYTES = 220 * 1024 * 1024
PATCH_LOOP_MIN_ATTEMPTS = 3
PATCH_LOOP_MAX_GAP_SECONDS = 240
ABANDON_WINDOW_SECONDS = 14 * 24 * 3600
SLOW_IMPLEMENTATION_PERCENTILE = 0.75

SUBMISSION_URL = "https://codeforces.com/contest/{contestId}/submission/{id}"

from collections import Counter, defaultdict
from datetime import datetime, timezone
from statistics import stdev

from ..constants import VERDICT_OK


def month_start(timestamp: int) -> datetime:
    return datetime.fromtimestamp(timestamp, timezone.utc).replace(
        day=1, hour=0, minute=0, second=0, microsecond=0
    )


def build(chains: list[dict], submissions: list[dict], meta: dict) -> dict:
    groups = defaultdict(list)
    contest_ids = defaultdict(set)
    deltas = Counter()
    for chain in chains:
        month = month_start(chain["firstAttemptAt"])
        groups[month].append(chain)
        if chain["inContest"] and chain["contestId"] is not None:
            contest_ids[month].add(chain["contestId"])
    for point in meta["ratingHistory"]:
        month = month_start(point["ratingUpdateTimeSeconds"])
        deltas[month] += point["newRating"] - point["oldRating"]
        contest_ids[month].add(point["contestId"])

    windows = []
    for month in sorted(groups.keys() | deltas.keys()):
        group = groups[month]
        contest_count = len(contest_ids[month])
        wasted = sum(c["wastedSubmissions"] for c in group if c["inContest"])
        windows.append({
            "periodStart": int(month.timestamp()),
            "label": month.strftime("%Y-%m"),
            "contests": contest_count,
            "ratingDelta": deltas[month],
            "firstAttemptAccuracy": (
                sum(c["verdictSequence"][:1] == [VERDICT_OK] for c in group) / len(group)
                if group else 0.0
            ),
            "wastedPerContest": wasted / contest_count if contest_count else 0.0,
            "tagCounts": dict(Counter(tag for c in group for tag in c["mistakeTags"])),
        })

    def counts(rows):
        return Counter(
            {tag: sum(row["tagCounts"].get(tag, 0) for row in rows)
             for tag in {tag for row in rows for tag in row["tagCounts"]}}
        )

    early, late = counts(windows[:3]), counts(windows[-3:])
    early_total, late_total = sum(early.values()), sum(late.values())
    improving = set()
    if len(windows) > 3 and early_total and late_total:
        improving = {
            tag for tag, count in early.items()
            if late[tag] / late_total <= 0.6 * count / early_total
        }
    presence = Counter(tag for row in windows for tag in row["tagCounts"])
    spread = stdev(row["firstAttemptAccuracy"] for row in windows) if len(windows) > 1 else 0.0
    return {
        "handle": meta["handle"], "generatedAt": meta["generatedAt"], "windows": windows,
        "consistencyScore": max(0.0, 1.0 - spread / 0.5) if windows else 0.0,
        "improving": sorted(improving),
        "persistent": sorted(
            tag for tag, count in presence.items()
            if count >= 0.6 * len(windows) and tag not in improving
        ),
    }

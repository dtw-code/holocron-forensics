from collections import defaultdict

from ..constants import MISTAKE_LABELS, MISTAKE_WEIGHTS


def build(chains: list[dict], submissions: list[dict], meta: dict) -> dict:
    groups = defaultdict(list)
    ordered = sorted(chains, key=lambda c: (c["firstAttemptAt"], c["key"]))
    for chain in ordered:
        for tag in set(chain["mistakeTags"]):
            for topic in set(chain["tags"]):
                groups[tag, topic].append(chain)

    clusters = []
    if ordered:
        start, end = ordered[0]["firstAttemptAt"], ordered[-1]["firstAttemptAt"]
        third = (end - start + 1) / 3
        for (tag, topic), group in groups.items():
            occurrences = len(group)
            wasted = sum(chain["wastedSubmissions"] for chain in group)
            weight = MISTAKE_WEIGHTS[tag]
            early = sum(c["firstAttemptAt"] < start + third for c in group)
            late = sum(c["firstAttemptAt"] > end - third for c in group)
            trend = "worsening" if late > early else "improving" if late < early else "stable"
            problems = list(dict.fromkeys(c["problemKey"] for c in reversed(group)))
            clusters.append({
                "tag": tag, "label": MISTAKE_LABELS[tag], "topic": topic,
                "occurrences": occurrences, "affectedProblems": len(problems),
                "wastedSubmissions": wasted, "severity": weight,
                "score": float(weight * (occurrences + wasted)), "trend": trend,
                "firstSeen": group[0]["firstAttemptAt"], "lastSeen": group[-1]["firstAttemptAt"],
                "exampleProblemKeys": problems[:3],
            })
    clusters.sort(key=lambda row: (-row["score"], row["tag"], row["topic"]))
    return {
        "handle": meta["handle"], "generatedAt": meta["generatedAt"],
        "clusters": clusters[:12],
    }

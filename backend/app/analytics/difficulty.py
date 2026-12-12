from collections import Counter, defaultdict

from ..constants import RATING_BANDS, VERDICT_OK, band_for_rating


def build(chains: list[dict], submissions: list[dict], meta: dict) -> dict:
    groups = defaultdict(list)
    for chain in chains:
        groups[band_for_rating(chain["problemRating"])].append(chain)

    rating = meta["userRating"]
    bands = []
    cliff_band = None
    previous = None
    for label, low, high in RATING_BANDS:
        group = groups[label]
        solved = [chain for chain in group if chain["solved"]]
        success_rate = len(solved) / len(group) if group else 0.0
        cliff = (
            cliff_band is None and rating is not None and low is not None
            and low >= rating and bool(group) and previous is not None
            and previous - success_rate > 0.25
        )
        if cliff:
            cliff_band = label
        bands.append({
            "band": label,
            "low": low,
            "high": high,
            "attempted": len(group),
            "solved": len(solved),
            "successRate": success_rate,
            "firstAttemptAccuracy": (
                sum(c["verdictSequence"][:1] == [VERDICT_OK] for c in group) / len(group)
                if group else 0.0
            ),
            "avgAttemptsToSolve": (
                sum(c["attemptsToSolve"] for c in solved) / len(solved) if solved else 0.0
            ),
            "avgMinutesToSolve": (
                sum(c["timeToSolveSeconds"] for c in solved) / (60 * len(solved))
                if solved else 0.0
            ),
            "mistakeMix": dict(Counter(tag for c in group for tag in c["mistakeTags"])),
            "cliff": cliff,
        })
        previous = success_rate if group else None
    return {
        "handle": meta["handle"], "generatedAt": meta["generatedAt"],
        "userRating": rating, "bands": bands, "cliffBand": cliff_band,
    }

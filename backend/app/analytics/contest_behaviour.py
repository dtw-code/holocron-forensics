from collections import defaultdict


def build(chains: list[dict], submissions: list[dict], meta: dict) -> dict:
    groups = defaultdict(list)
    for chain in chains:
        if chain["inContest"] and chain["contestId"] is not None:
            groups[chain["contestId"]].append(chain)

    ratings = {point["contestId"]: point for point in meta["ratingHistory"]}
    contests = []
    for contest_id, group in groups.items():
        rating = ratings.get(contest_id, {})
        before, after = rating.get("oldRating"), rating.get("newRating")
        solved = [chain for chain in group if chain["solved"]]
        solve_order = [
            chain["problemIndex"]
            for chain in sorted(solved, key=lambda c: (c["solvedAt"], c["problemIndex"] or ""))
            if chain["problemIndex"] is not None
        ]
        minutes = {}
        starts = []
        for chain in group:
            first = chain["firstAttemptAt"]
            end = chain["solvedAt"] if chain["solved"] else chain["attempts"][-1]["createdAt"]
            if chain["problemIndex"] is not None:
                minutes[chain["problemIndex"]] = (end - first) / 60
            relative = chain["firstAttemptRelativeSeconds"]
            starts.append(first - (relative or 0))
        contests.append({
            "contestId": contest_id,
            "contestName": rating.get("contestName", f"Contest {contest_id}"),
            "startedAt": min(starts),
            "ratingBefore": before,
            "ratingAfter": after,
            "ratingDelta": after - before if before is not None and after is not None else None,
            "rank": rating.get("rank"),
            "problemsAttempted": len(group),
            "problemsSolved": len(solved),
            "wastedSubmissions": sum(c["wastedSubmissions"] for c in group),
            "abandonedCount": sum(c["abandoned"] for c in group),
            "solveOrder": solve_order,
            "expectedOrder": sorted(minutes),
            "outOfOrder": solve_order != sorted(solve_order),
            "minutesPerProblem": minutes,
            "mistakeTags": sorted({tag for c in group for tag in c["mistakeTags"]}),
        })
    contests.sort(key=lambda row: (row["startedAt"], row["contestId"]), reverse=True)
    return {"handle": meta["handle"], "generatedAt": meta["generatedAt"], "contests": contests}

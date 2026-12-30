"""Roster counts and explicitly configurable planning estimates."""
from collections import Counter


def eligibility_estimate(seasons_used, years_elapsed, *, season_limit=4, window=5):
    """Simple rules-based estimate, not an official eligibility determination.

    years_elapsed is completed years since the start of the eligibility window.
    Custom limits can model manually verified exceptions.
    """
    values = (seasons_used, years_elapsed, season_limit, window)
    if any(type(v) is not int or v < 0 for v in values) or season_limit == 0 or window == 0:
        raise ValueError("Nonnegative integer counts and positive limits required")
    return {"seasons_remaining": max(0, season_limit - seasons_used),
            "window_years_remaining": max(0, window - years_elapsed),
            "estimated_playable_seasons": max(0, min(season_limit - seasons_used, window - years_elapsed))}


def roster_summary(players, *, targets=None):
    counts = Counter(p["position"] for p in players)
    targets = targets or {}
    if any(type(v) is not int or v < 0 for v in targets.values()):
        raise ValueError("Targets must be nonnegative integers")
    return {"total": len(players), "positions": [
        {"position": pos, "count": counts[pos], "target": targets.get(pos),
         "shortfall": max(0, targets[pos] - counts[pos]) if pos in targets else None}
        for pos in sorted(counts.keys() | targets.keys())]}

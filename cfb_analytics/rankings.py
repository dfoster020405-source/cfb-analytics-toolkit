"""Empirical midrank percentiles and peer-group comparisons."""
from bisect import bisect_left, bisect_right
from .normalize import number


def percentile(value, population, *, higher_is_better=True):
    """Midrank percentile: 100 * (strictly below + half of ties) / N."""
    value = number(value)
    peers = sorted(n for x in population if (n := number(x)) is not None)
    if value is None or not peers:
        return None
    left, right = bisect_left(peers, value), bisect_right(peers, value)
    rank = 100 * (left + right) / (2 * len(peers))
    return rank if higher_is_better else 100 - rank


def rank_players(players, metric, *, min_snaps=0, higher_is_better=True):
    """Rank within exact position; include cohort size and exclude missing metrics."""
    if min_snaps < 0:
        raise ValueError("min_snaps must be nonnegative")
    cohorts = {}
    for p in players:
        val = number(p.get(metric))
        snaps = number(p.get("snaps"), minimum=0)
        if val is not None and snaps is not None and snaps >= min_snaps:
            cohorts.setdefault(p["position"], []).append((p, val))
    results = []
    for pos, cohort in sorted(cohorts.items()):
        vals = [v for _, v in cohort]
        for p, val in cohort:
            results.append({"player_id": p["player_id"], "name": p["name"],
                            "position": pos, "metric": metric, "value": val,
                            "percentile": round(percentile(val, vals, higher_is_better=higher_is_better), 2),
                            "cohort_size": len(vals)})
    return sorted(results, key=lambda r: (r["position"], -r["percentile"], r["player_id"]))


def compare(players, player_ids, metrics, *, min_snaps=0, lower_is_better=()):
    by_id = {p["player_id"]: p for p in players}
    if len(by_id) != len(players):
        raise ValueError("Player IDs must be unique")
    result = []
    ranked = {m: {r["player_id"]: r for r in rank_players(players, m, min_snaps=min_snaps,
              higher_is_better=m not in lower_is_better)} for m in metrics}
    for pid in player_ids:
        if pid not in by_id:
            raise ValueError(f"Unknown player: {pid}")
        p = by_id[pid]
        result.append({"player_id": pid, "name": p["name"], "position": p["position"],
                       "metrics": {m: {"value": number(p.get(m)), "percentile":
                           ranked[m].get(pid, {}).get("percentile"), "cohort_size":
                           ranked[m].get(pid, {}).get("cohort_size")} for m in metrics}})
    return result

"""Describe performance on late, close-game opportunities."""
from .normalize import number


def summarize_plays(rows, *, score_margin=8, min_pressure_plays=10):
    """Success is supplied as 0/1 from the player's own perspective.

    Pressure = regulation fourth quarter and absolute pre-play margin <= threshold.
    Score = pressure success rate minus non-pressure success rate, in percentage points.
    """
    if score_margin < 0 or min_pressure_plays < 1:
        raise ValueError("Invalid threshold")
    groups = {}
    seen = set()
    for r in rows:
        pid = str(r.get("player_id") or "").strip()
        play = str(r.get("play_id") or "").strip()
        q = number(r.get("quarter"), minimum=1, integer=True)
        margin = number(r.get("score_margin"), integer=True)
        success = number(r.get("success"), integer=True)
        if not pid or not play or q is None or margin is None or success not in (0, 1):
            raise ValueError("Play needs player_id, play_id, quarter, score_margin, success (0/1)")
        key = (pid, play)
        if key in seen:
            raise ValueError(f"Duplicate player/play: {key}")
        seen.add(key)
        # Overtime is deliberately excluded from this regulation-only definition.
        if q > 4:
            continue
        pressure = q == 4 and abs(margin) <= score_margin
        groups.setdefault(pid, [[], []])[int(pressure)].append(success)
    result = []
    for pid, (baseline, pressure) in sorted(groups.items()):
        b = sum(baseline) / len(baseline) if baseline else None
        p = sum(pressure) / len(pressure) if pressure else None
        score = 100 * (p - b) if len(pressure) >= min_pressure_plays and b is not None else None
        result.append({"player_id": pid, "pressure_plays": len(pressure), "baseline_plays": len(baseline),
                       "pressure_success_pct": round(p * 100, 2) if p is not None else None,
                       "baseline_success_pct": round(b * 100, 2) if b is not None else None,
                       "clutch_delta_pp": round(score, 2) if score is not None else None})
    return result

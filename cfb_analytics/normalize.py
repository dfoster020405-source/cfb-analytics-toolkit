"""Normalize generic player records without guessing missing values."""
import csv
import math
import re
from pathlib import Path

POSITIONS = {"QB", "RB", "WR", "TE", "OT", "OG", "OC", "DT", "DE", "LB", "CB", "S", "K", "P", "OL", "DL", "DB"}
ALIASES = {"FB": "RB", "HB": "RB", "TB": "RB", "SLOT": "WR", "EDGE": "DE", "FS": "S", "SS": "S", "ILB": "LB", "OLB": "LB", "C": "OC", "G": "OG", "T": "OT", "PK": "K"}


def position(value: str) -> str:
    value = str(value).strip().upper()
    value = ALIASES.get(value, value)
    if value not in POSITIONS:
        raise ValueError(f"Unknown position: {value!r}")
    return value


def number(value, *, minimum=None, integer=False):
    """Return None for missing values; reject NaN, infinity and invalid numbers."""
    if value is None or str(value).strip() == "":
        return None
    n = float(value)
    if not math.isfinite(n) or (minimum is not None and n < minimum):
        raise ValueError(f"Invalid number: {value!r}")
    if integer:
        if not n.is_integer():
            raise ValueError(f"Expected whole number: {value!r}")
        return int(n)
    return n


def height_inches(value):
    """Accept total inches or feet-inches such as 6-2 or 6'2\"."""
    if value is None or str(value).strip() == "":
        return None
    match = re.fullmatch(r"(\d+)\s*[-']\s*(\d+)\s*\"?", str(value).strip())
    if match:
        feet, inches = map(int, match.groups())
        if inches >= 12:
            raise ValueError("Inches component must be below 12")
        result = feet * 12 + inches
    else:
        result = number(value, integer=True)
    if not 48 <= result <= 96:
        raise ValueError("Height must be 48–96 inches")
    return result


def player(row: dict) -> dict:
    out = dict(row)
    for field in ("player_id", "name", "team"):
        out[field] = str(row.get(field) or "").strip()
        if not out[field]:
            raise ValueError(f"Missing {field}")
    out["position"] = position(row.get("position", ""))
    out["height_inches"] = height_inches(row.get("height_inches") or row.get("height"))
    for field in ("weight_lbs", "snaps", "seasons_used", "years_elapsed"):
        out[field] = number(row.get(field), minimum=0, integer=True)
    return out


def read_csv(path: str | Path) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError("CSV requires unique column headers")
        rows = list(reader)
        if any(None in row or None in row.values() for row in rows):
            raise ValueError("CSV row length does not match header")
        return rows


def normalize_players(rows):
    results = []
    seen = set()
    for row in rows:
        item = player(row)
        if item["player_id"] in seen:
            raise ValueError(f"Duplicate player_id: {item['player_id']}")
        seen.add(item["player_id"])
        results.append(item)
    return results

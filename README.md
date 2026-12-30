# College Football Analytics Toolkit

A small, dependency-free Python library for working with college football player data. Intended for independent analysts, students and developers who want transparent calculations they can inspect, modify and incorporate into their own projects.

**Status:** early development (v0.1.0). No adoption or performance-validation claims are made.

## Quick start

Requires Python 3.10 or newer. From a clone of this repository:

```sh
python -m pip install -e .
python -m cfb_analytics.cli rank examples/players.csv --metric yards_per_attempt --min-snaps 200
python -m cfb_analytics.cli compare examples/players.csv --ids S001 S002 --metrics yards_per_attempt turnover_rate --lower-is-better turnover_rate
python -m cfb_analytics.cli clutch examples/plays.csv
python -m cfb_analytics.cli roster examples/players.csv
python -m cfb_analytics.cli eligibility 2 3
python -m unittest discover -s tests -v
```

The CLI also works directly from the checkout without installation.

## Data format

The example CSVs contain invented records, not actual players or licensed data.

| Player column | Meaning |
| --- | --- |
| player_id | Stable unique ID, required |
| name, team, position | Required labels; broad position aliases accepted |
| height or height_inches | Feet-inches (e.g. 6-2) or total inches |
| weight_lbs, snaps | Optional nonnegative integers |
| seasons_used, years_elapsed | Optional nonnegative completed counts |
| additional columns | User-defined numeric performance metrics |

Blank numeric values are treated as missing, not zero. IDs are not inferred from names. Broad position categories (OL, DL, DB) remain separate from specific positions. Review position aliases for your own data conventions.

Play CSV columns: player_id, play_id, quarter, score_margin (signed pre-play margin), success (0 or 1, defined consistently from the player's perspective). Use one row per player per play. Overtime is excluded.

## Methods

- **Comparison:** raw values and percentile rankings by exact position, with a minimum snap threshold and cohort size.
- **Percentiles:** empirical midrank, 100 × (count below + half of ties) / cohort size. Lower-is-better metrics reverse the result. A one-player cohort is 50; small cohorts are not reliable talent estimates.
- **Situational score:** late/close opportunities are regulation fourth-quarter plays within eight points by default. The score is the difference between success rates in these plays and all other regulation plays, in percentage points. A minimum of ten pressure plays and at least one baseline play are required. This is descriptive, not a causal measure of clutch ability; opponent, play type and opportunity mix may confound results. Change the thresholds with CLI options.
- **Roster:** count players by position and optionally compare counts with caller-defined targets through the Python API.
- **Eligibility:** simple configurable planning calculation based on completed seasons and elapsed years. Default model is four seasons in a five-year window; this does not determine NCAA eligibility. Waivers, redshirts, transfers, hardship exceptions and rule changes require independent verification.

## Python API

```python
from cfb_analytics.normalize import read_csv, normalize_players
from cfb_analytics.rankings import compare
from cfb_analytics.roster import roster_summary

players = normalize_players(read_csv("examples/players.csv"))
print(compare(players, ["S001", "S002"], ["yards_per_attempt"], min_snaps=200))
print(roster_summary(players, targets={"QB": 3, "LB": 4}))
```

## Data and contributions

Use data you own or are authorized to process. This project does not scrape data, connect to any private system, or redistribute commercial datasets. The examples are entirely synthetic. Please do not submit private team information, credentials or licensed data in issues, pull requests or sample files.

Contributions are welcome: start with a focused issue or pull request, include a synthetic test fixture, explain calculation changes and run the test suite. The code is licensed under MIT (see LICENSE).

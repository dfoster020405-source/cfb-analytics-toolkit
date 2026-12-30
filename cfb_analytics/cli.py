"""Command line access to the toolkit; results are JSON."""
import argparse
import json
from .normalize import normalize_players, read_csv
from .rankings import rank_players, compare
from .situational import summarize_plays
from .roster import roster_summary, eligibility_estimate


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("normalize", "rank", "compare", "clutch", "roster"):
        p = sub.add_parser(name)
        p.add_argument("csv")
        if name in ("rank", "compare"):
            p.add_argument("--min-snaps", type=int, default=0)
        if name == "rank":
            p.add_argument("--metric", required=True)
            p.add_argument("--lower-is-better", action="store_true")
        if name == "compare":
            p.add_argument("--ids", nargs="+", required=True)
            p.add_argument("--metrics", nargs="+", required=True)
            p.add_argument("--lower-is-better", nargs="*", default=[])
        if name == "clutch":
            p.add_argument("--margin", type=int, default=8)
            p.add_argument("--min-plays", type=int, default=10)
    p = sub.add_parser("eligibility")
    p.add_argument("seasons_used", type=int)
    p.add_argument("years_elapsed", type=int)
    p.add_argument("--season-limit", type=int, default=4)
    p.add_argument("--window", type=int, default=5)
    args = parser.parse_args(argv)
    try:
        if args.command == "eligibility":
            result = eligibility_estimate(args.seasons_used, args.years_elapsed,
                                          season_limit=args.season_limit, window=args.window)
        elif args.command == "clutch":
            result = summarize_plays(read_csv(args.csv), score_margin=args.margin, min_pressure_plays=args.min_plays)
        else:
            players = normalize_players(read_csv(args.csv))
            if args.command == "normalize":
                result = players
            elif args.command == "rank":
                result = rank_players(players, args.metric, min_snaps=args.min_snaps,
                                      higher_is_better=not args.lower_is_better)
            elif args.command == "compare":
                result = compare(players, args.ids, args.metrics, min_snaps=args.min_snaps,
                                 lower_is_better=args.lower_is_better)
            else:
                result = roster_summary(players)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

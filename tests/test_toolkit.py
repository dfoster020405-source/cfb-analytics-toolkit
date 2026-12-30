import unittest
from cfb_analytics.normalize import height_inches, normalize_players, number, position, read_csv
from cfb_analytics.rankings import compare, percentile, rank_players
from cfb_analytics.roster import eligibility_estimate, roster_summary
from cfb_analytics.situational import summarize_plays


class NormalizeTests(unittest.TestCase):
    def test_height_formats(self):
        self.assertEqual(height_inches("6-2"), 74)
        self.assertEqual(height_inches("74"), 74)
        self.assertEqual(height_inches("6'2\""), 74)
        self.assertIsNone(height_inches(""))
        with self.assertRaises(ValueError):
            height_inches("6-12")

    def test_positions(self):
        self.assertEqual(position(" edge "), "DE")
        with self.assertRaises(ValueError):
            position("unknown")

    def test_numbers(self):
        self.assertIsNone(number(""))
        self.assertEqual(number("0"), 0)
        for bad in ("nan", "inf", "-inf"):
            with self.assertRaises(ValueError):
                number(bad)
        with self.assertRaises(ValueError):
            number("1.5", integer=True)

    def test_duplicate_id(self):
        rows = read_csv("examples/players.csv")
        with self.assertRaises(ValueError):
            normalize_players(rows + rows[:1])


class RankingTests(unittest.TestCase):
    def setUp(self):
        self.players = normalize_players(read_csv("examples/players.csv"))

    def test_midrank(self):
        self.assertEqual(percentile(2, [1, 2, 2, 3]), 50)
        self.assertEqual(percentile(1, [1, 2, 3], higher_is_better=False), 100 - 100/6)
        self.assertIsNone(percentile(1, []))
        self.assertEqual(percentile(5, [5]), 50)

    def test_rank(self):
        rows = rank_players(self.players, "yards_per_attempt", min_snaps=400)
        self.assertEqual([r["player_id"] for r in rows], ["S001", "S002"])
        self.assertEqual(rows[0]["percentile"], 75)
        self.assertEqual(rows[0]["cohort_size"], 2)

    def test_compare_missing(self):
        result = compare(self.players, ["S001", "S004"], ["yards_per_attempt"])
        self.assertIsNone(result[1]["metrics"]["yards_per_attempt"]["percentile"])
        with self.assertRaises(ValueError):
            compare(self.players, ["missing"], ["yards_per_attempt"])


class SituationalTests(unittest.TestCase):
    def test_rates(self):
        rows = summarize_plays(read_csv("examples/plays.csv"))
        self.assertEqual(rows[0]["clutch_delta_pp"], 20)
        self.assertEqual(rows[1]["clutch_delta_pp"], -20)
        self.assertEqual(rows[2]["clutch_delta_pp"], 0)

    def test_insufficient_sample(self):
        rows = summarize_plays(read_csv("examples/plays.csv"), min_pressure_plays=11)
        self.assertTrue(all(r["clutch_delta_pp"] is None for r in rows))

    def test_duplicate(self):
        rows = read_csv("examples/plays.csv")
        with self.assertRaises(ValueError):
            summarize_plays(rows + rows[:1])

    def test_overtime_excluded(self):
        rows = [{"player_id":"X","play_id":"Y","quarter":"5","score_margin":"0","success":"1"}]
        self.assertEqual(summarize_plays(rows), [])


class RosterTests(unittest.TestCase):
    def test_eligibility(self):
        self.assertEqual(eligibility_estimate(2, 4)["estimated_playable_seasons"], 1)
        self.assertEqual(eligibility_estimate(4, 5)["estimated_playable_seasons"], 0)
        self.assertEqual(eligibility_estimate(4, 5, season_limit=5, window=6)["estimated_playable_seasons"], 1)
        with self.assertRaises(ValueError):
            eligibility_estimate(-1, 2)

    def test_roster(self):
        players = normalize_players(read_csv("examples/players.csv"))
        result = roster_summary(players, targets={"QB": 4, "TE": 2})
        positions = {p["position"]: p for p in result["positions"]}
        self.assertEqual(result["total"], 6)
        self.assertEqual(positions["QB"]["shortfall"], 1)
        self.assertEqual(positions["TE"]["shortfall"], 2)


if __name__ == "__main__":
    unittest.main()

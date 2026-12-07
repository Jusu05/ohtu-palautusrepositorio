import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from player import Player
from query_parser import parse


class TestQueryParser(unittest.TestCase):
    def test_example_query_matches_both_branches(self):
        matcher = parse(
            "team = PHI and assists >= 10 and goals < 10 "
            "or team = EDM and points >= 50"
        )

        self.assertTrue(matcher.test(Player("Phi", "PHI", 9, 10)))
        self.assertTrue(matcher.test(Player("Edm", "EDM", 30, 20)))
        self.assertFalse(matcher.test(Player("Low points", "EDM", 20, 29)))
        self.assertFalse(matcher.test(Player("Wrong team", "NYR", 20, 40)))

    def test_and_has_precedence_over_or(self):
        matcher = parse("team = PHI or team = EDM and points >= 50")

        self.assertTrue(matcher.test(Player("Phi", "PHI", 0, 0)))
        self.assertFalse(matcher.test(Player("Edm", "EDM", 20, 29)))
        self.assertTrue(matcher.test(Player("Edm", "EDM", 30, 20)))

    def test_parentheses_override_precedence(self):
        matcher = parse("(team = PHI or team = EDM) and points >= 50")

        self.assertFalse(matcher.test(Player("Phi", "PHI", 10, 10)))
        self.assertTrue(matcher.test(Player("Edm", "EDM", 30, 20)))

    def test_not_negates_a_comparison(self):
        matcher = parse("not team = PHI")

        self.assertFalse(matcher.test(Player("Phi", "PHI", 10, 10)))
        self.assertTrue(matcher.test(Player("Edm", "EDM", 10, 10)))

    def test_not_negates_a_parenthesized_expression(self):
        matcher = parse("not (team = PHI or points >= 50)")

        self.assertFalse(matcher.test(Player("Phi", "PHI", 0, 0)))
        self.assertFalse(matcher.test(Player("Edm", "EDM", 30, 20)))
        self.assertTrue(matcher.test(Player("Edm", "EDM", 10, 10)))

    def test_not_has_precedence_over_and_and_or(self):
        matcher = parse("not team = PHI and points >= 50")

        self.assertFalse(matcher.test(Player("Phi", "PHI", 30, 20)))
        self.assertTrue(matcher.test(Player("Edm", "EDM", 30, 20)))

    def test_unsupported_comparison_raises_value_error(self):
        with self.assertRaises(ValueError):
            parse("goals > 10")

    def test_incomplete_query_raises_value_error(self):
        with self.assertRaises(ValueError):
            parse("team =")


if __name__ == "__main__":
    unittest.main()

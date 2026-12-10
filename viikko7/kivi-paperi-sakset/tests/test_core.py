"""Unit tests for the game rules, players, and CLI wiring."""

import contextlib
import io
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from index import main
from kps_peli import KpsPeli
from pelaaja import Pelaaja
from tekoaly_parannettu import TekoalyParannettu
from tuomari import Tuomari
from web import MAX_LOMAKE_KOKO, Pelipalvelin


class TuomariTest(unittest.TestCase):
    def test_all_move_outcomes(self):
        winning_moves = (("k", "s"), ("s", "p"), ("p", "k"))
        losing_moves = (("s", "k"), ("p", "s"), ("k", "p"))

        for player1, player2 in winning_moves:
            with self.subTest(player1=player1, player2=player2):
                tuomari = Tuomari()
                tuomari.kirjaa_siirto(player1, player2)
                self.assertEqual(tuomari.pelaaja1_pisteet, 1)
                self.assertEqual(tuomari.pelaaja2_pisteet, 0)

        for player1, player2 in losing_moves:
            with self.subTest(player1=player1, player2=player2):
                tuomari = Tuomari()
                tuomari.kirjaa_siirto(player1, player2)
                self.assertEqual(tuomari.pelaaja1_pisteet, 0)
                self.assertEqual(tuomari.pelaaja2_pisteet, 1)

    def test_tie_does_not_award_a_point(self):
        tuomari = Tuomari()
        tuomari.kirjaa_siirto("p", "p")
        self.assertEqual((tuomari.pelaaja1_pisteet, tuomari.pelaaja2_pisteet), (0, 0))
        self.assertEqual(tuomari.tasapelit, 1)

    def test_winner_needs_three_wins_and_two_point_lead(self):
        tuomari = Tuomari()
        for player1, player2, expected in (
            (2, 0, None), (3, 2, None), (3, 1, 1),
            (1, 3, 2), (4, 3, None), (3, 5, 2),
        ):
            with self.subTest(score=(player1, player2)):
                tuomari.pelaaja1_pisteet = player1
                tuomari.pelaaja2_pisteet = player2
                self.assertEqual(tuomari.voittaja(), expected)
                self.assertEqual(tuomari.peli_paattynyt(), expected is not None)


class TekoalyParannettuTest(unittest.TestCase):
    def test_empty_and_single_move_memory_returns_valid_move(self):
        for moves in ((), ("s",)):
            tekoaly = TekoalyParannettu(4)
            for move in moves:
                tekoaly.aseta_siirto(move)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertIn(tekoaly.anna_siirto(), ("k", "p", "s"))

    def test_tied_frequency_uses_documented_default_move(self):
        tekoaly = TekoalyParannettu(8)
        # Viimeisin siirto on k; historiallisesti sitä on seurannut k ja s.
        for move in ("k", "k", "p", "k", "s", "k"):
            tekoaly.aseta_siirto(move)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(tekoaly.anna_siirto(), "k")

    def test_full_memory_discards_oldest_move(self):
        tekoaly = TekoalyParannettu(2)
        tekoaly.aseta_siirto("k")
        tekoaly.aseta_siirto("p")
        tekoaly.aseta_siirto("s")
        self.assertEqual(tekoaly._muisti, ["p", "s"])


class KpsPeliTest(unittest.TestCase):
    def test_updates_opponent_models_and_reports_correct_winner(self):
        class EnnaltaMaaratty:
            def __init__(self, moves):
                self.moves = iter(moves)
                self.observed = []

            def anna_siirto(self):
                return next(self.moves)

            def aseta_siirto(self, siirto):
                self.observed.append(siirto)

        pelaaja1 = EnnaltaMaaratty(("k", "k", "k"))
        pelaaja2 = EnnaltaMaaratty(("s", "s", "s"))
        with contextlib.redirect_stdout(io.StringIO()) as output:
            KpsPeli(pelaaja1, pelaaja2).pelaa()

        self.assertEqual(pelaaja1.observed, ["s", "s"])
        self.assertEqual(pelaaja2.observed, ["k", "k"])
        self.assertIn("Pelaaja 1 voitti pelin!", output.getvalue())
        self.assertNotIn("viidellä voitolla", output.getvalue())

    def test_invalid_move_stops_without_scoring(self):
        class EnnaltaMaaratty:
            def __init__(self, move):
                self.move = move

            def anna_siirto(self):
                return self.move

            def aseta_siirto(self, siirto):
                pass

        peli = KpsPeli(EnnaltaMaaratty("x"), EnnaltaMaaratty("k"))
        with contextlib.redirect_stdout(io.StringIO()):
            peli.pelaa()
        self.assertEqual(peli._tuomari.pelaaja1_pisteet, 0)
        self.assertEqual(peli._tuomari.pelaaja2_pisteet, 0)


class CliTest(unittest.TestCase):
    def test_human_opponent_option_uses_two_human_players(self):
        with patch("builtins.input", side_effect=("a", "exit")), patch(
            "index.aloita_peli"
        ) as aloita_peli, contextlib.redirect_stdout(io.StringIO()):
            main()

        pelaaja1, pelaaja2 = aloita_peli.call_args.args
        self.assertIsInstance(pelaaja1, Pelaaja)
        self.assertIsInstance(pelaaja2, Pelaaja)


class WebFormTest(unittest.TestCase):
    def make_handler(self, content_length, body=b""):
        handler = object.__new__(Pelipalvelin)
        handler.headers = SimpleNamespace(get=lambda name, default="": content_length)
        handler.rfile = io.BytesIO(body)
        return handler

    def test_rejects_invalid_negative_and_oversized_content_length(self):
        for content_length, error in (
            ("not-a-number", ValueError),
            ("-1", ValueError),
            (str(MAX_LOMAKE_KOKO + 1), OverflowError),
        ):
            with self.subTest(content_length=content_length):
                with self.assertRaises(error):
                    self.make_handler(content_length)._lomake()

    def test_rejects_incomplete_body_and_accepts_valid_form(self):
        with self.assertRaisesRegex(ValueError, "jäi kesken"):
            self.make_handler("3", b"x=")._lomake()
        self.assertEqual(
            self.make_handler("8", b"siirto=k")._lomake(), {"siirto": ["k"]}
        )


if __name__ == "__main__":
    unittest.main()

"""Checks the games, the engine and the menu.

Run every test from the project folder:

    python -m unittest

The answers for each game were worked out separately from this project's
code, and they belong to the payoffs in utils/constants.py. After changing
a payoff there, expect that game's tests to fail until you update them.
"""

import io
import re
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from elements.payoff import NormalFormGame
from elements.player import make_players
from elements.strategies import (
    compare_strategies,
    dominant,
    dominated_actions,
    is_pure_nash,
    maximax,
    maximin,
    mixed_strategy,
    pure_nash,
)
from game_theory_showcase import GAMES, run_all, run_menu
from games import (
    battle_of_sexes,
    matching_pennies,
    prisoner_dilemma,
    stag_hunt,
    tragedy_of_common,
    voting,
)
from utils.constants import MENU_OPTIONS
from utils.helper_functions import (
    ask_choice,
    ask_int,
    format_average,
    format_exact,
    format_probability,
)


# ── The six games ───────────────────────────────────────────────────

class GameChecks:
    """The same checks for every game.

    Each class below fills in one game's answers. Lists have one entry per
    player, and a mix lists the probability of each action in order.
    """

    def assert_close(self, numbers, answers, delta=1e-9):
        self.assertEqual(len(numbers), len(answers))
        for number, answer in zip(numbers, answers):
            self.assertAlmostEqual(number, answer, delta=delta)

    def test_maximax(self):
        results = [maximax(self.GAME, i) for i in range(self.GAME.num_players)]
        self.assertEqual([(" or ".join(r.actions), r.value) for r in results], self.MAXIMAX)

    def test_maximin(self):
        results = [maximin(self.GAME, i) for i in range(self.GAME.num_players)]
        self.assertEqual([(" or ".join(r.actions), r.value) for r in results], self.MAXIMIN)

    def test_dominant(self):
        results = [dominant(self.GAME, i) for i in range(self.GAME.num_players)]
        self.assertEqual([(r.action, r.kind) if r else None for r in results], self.DOMINANT)

    def test_pure_nash(self):
        self.assertEqual(pure_nash(self.GAME), self.PURE_NASH)

    def test_mixed_strategy(self):
        result = mixed_strategy(self.GAME)
        self.assertEqual(len(result.strategies), len(self.MIXED))
        for strategy, answer in zip(result.strategies, self.MIXED):
            self.assert_close(list(strategy.values()), answer)
        self.assertEqual(result.is_equilibrium, self.MIX_IS_EQUILIBRIUM)

    def test_average_payoffs(self):
        """Theory gives the right averages, and a long simulation comes close."""
        for result in compare_strategies(self.GAME, rounds=20_000, seed=1):
            with self.subTest(strategy=result.label):
                self.assert_close(result.expected, self.AVERAGES[result.label])
                self.assert_close(result.averages, result.expected, delta=0.15)


class PrisonersDilemmaTest(GameChecks, unittest.TestCase):
    GAME = prisoner_dilemma.build()
    MAXIMAX = [("Defect", 9)] * 2
    MAXIMIN = [("Defect", 1)] * 2
    DOMINANT = [("Defect", "strict")] * 2
    PURE_NASH = [("Defect", "Defect")]
    MIXED = [(0, 1)] * 2  # Cooperate, Defect
    MIX_IS_EQUILIBRIUM = True
    AVERAGES = {"Random": (3.5, 3.5), "Fixed": (1, 1), "Mixed": (1, 1)}


class BattleOfTheSexesTest(GameChecks, unittest.TestCase):
    GAME = battle_of_sexes.build()
    MAXIMAX = [("Concert", 5), ("Football", 5)]
    MAXIMIN = [("Concert", 1), ("Football", 1)]
    DOMINANT = [None, None]
    PURE_NASH = [("Concert", "Concert"), ("Football", "Football")]
    MIXED = [(5 / 7, 2 / 7), (2 / 7, 5 / 7)]  # Concert, Football
    MIX_IS_EQUILIBRIUM = True
    AVERAGES = {"Random": (2.25, 2.25), "Fixed": (5, 3), "Mixed": (15 / 7, 15 / 7)}


class StagHuntTest(GameChecks, unittest.TestCase):
    GAME = stag_hunt.build()
    MAXIMAX = [("Stag", 10)] * 2
    MAXIMIN = [("Hare", 5)] * 2
    DOMINANT = [None, None]
    PURE_NASH = [("Stag", "Stag"), ("Hare", "Hare")]
    MIXED = [(4 / 7, 3 / 7)] * 2  # Stag, Hare
    MIX_IS_EQUILIBRIUM = True
    AVERAGES = {"Random": (5.75, 5.75), "Fixed": (10, 10), "Mixed": (43 / 7, 43 / 7)}


class MatchingPenniesTest(GameChecks, unittest.TestCase):
    GAME = matching_pennies.build()
    MAXIMAX = [("Heads", 3), ("Heads or Tails", 2)]
    MAXIMIN = [("Heads or Tails", -2), ("Tails", -1)]
    DOMINANT = [None, None]
    PURE_NASH = []
    MIXED = [(3 / 8, 5 / 8)] * 2  # Heads, Tails
    MIX_IS_EQUILIBRIUM = True
    # Without a pure equilibrium, Fixed repeats the maximin actions: Heads, Tails.
    AVERAGES = {"Random": (0, 0), "Fixed": (-2, 2), "Mixed": (-1 / 8, 1 / 8)}


class TragedyOfTheCommonsTest(GameChecks, unittest.TestCase):
    GAME = tragedy_of_common.build(4)
    MAXIMAX = [("High", 24)] * 4
    MAXIMIN = [("High", 15)] * 4
    DOMINANT = [("High", "strict")] * 4
    PURE_NASH = [("High", "High", "High", "High")]
    MIXED = [(0, 1)] * 4  # Low, High
    MIX_IS_EQUILIBRIUM = True
    AVERAGES = {"Random": (17.25,) * 4, "Fixed": (15,) * 4, "Mixed": (15,) * 4}


class VotingTest(GameChecks, unittest.TestCase):
    GAME = voting.build(3)
    MAXIMAX = [("Park or Library or Market", 4)] * 3
    MAXIMIN = [("Park or Library or Market", 0)] * 3
    DOMINANT = [None, None, None]
    PURE_NASH = [
        ("Park", "Park", "Park"),
        ("Park", "Park", "Market"),
        ("Park", "Library", "Library"),
        ("Library", "Library", "Library"),
        ("Library", "Library", "Market"),
        ("Market", "Market", "Market"),
    ]
    MIXED = [(1 / 2, 1 / 2, 0), (1 / 2, 1 / 2, 0), (0, 1 / 2, 1 / 2)]  # Park, Library, Market
    MIX_IS_EQUILIBRIUM = False
    AVERAGES = {"Random": (7 / 3,) * 3, "Fixed": (3, 4, 3), "Mixed": (37 / 12, 10 / 3, 25 / 12)}


# ── Every group size ────────────────────────────────────────────────

class GroupSizeTest(unittest.TestCase):
    """The N-player games, at every size the menu offers."""

    def test_tragedy_of_the_commons(self):
        for n in range(2, 13):
            with self.subTest(herders=n):
                game = tragedy_of_common.build(n)
                best = dominant(game, 0)
                self.assertEqual((best.action, best.kind), ("High", "strict"))
                self.assertEqual(pure_nash(game), [("High",) * n])
                # Everyone would earn more if they all chose Low.
                self.assertEqual(game.payoff(("High",) * n), (3 * n + 3,) * n)
                self.assertEqual(game.payoff(("Low",) * n), (4 * n + 2,) * n)

    def test_voting(self):
        equilibria = {2: 1, 3: 6, 4: 6, 5: 42, 6: 144, 7: 341, 8: 1473}
        for n, count in equilibria.items():
            with self.subTest(voters=n):
                game = voting.build(n)
                self.assertEqual(len(pure_nash(game)), count)
                # Voting for your favourite is only stable with 2 voters.
                honest = (("Park", "Library", "Market") * 3)[:n]
                self.assertEqual(is_pure_nash(game, honest), n == 2)
                # With 3 or more voters, only a last choice is dominated.
                if n > 2:
                    for i, last_choice in enumerate(("Market", "Market", "Park")):
                        dominated = [(d.action, d.kind) for d in dominated_actions(game, i)]
                        self.assertEqual(dominated, [(last_choice, "weak")])


# ── Cases that none of the six games covers ─────────────────────────

class EngineTest(unittest.TestCase):

    def test_weak_dominance_and_equal_payoffs(self):
        """X never pays less than Y, and pays more when the other plays Y."""
        game = NormalFormGame.from_matrix("Test", ("A", "B"), ("X", "Y"), {
            ("X", "X"): (1, 1),
            ("X", "Y"): (1, 1),
            ("Y", "X"): (1, 1),
            ("Y", "Y"): (0, 0),
        })
        best = dominant(game, 0)
        self.assertEqual((best.action, best.kind), ("X", "weak"))
        # Switching for the same payoff does not break an equilibrium.
        self.assertEqual(pure_nash(game), [("X", "X"), ("X", "Y"), ("Y", "X")])

    def test_mixed_equilibrium_of_a_group(self):
        """One helper out of 3 is enough. Helping pays 8, and waiting pays 9 if
        somebody else helps and 0 if not. Waiting pays the same as helping when
        8 = 9 x (1 - w x w), so each player waits with probability w = 1/3."""
        def payoffs(profile):
            return [8 if a == "Help" else 9 if "Help" in profile else 0 for a in profile]

        players = make_players("Player", 3, ("Help", "Wait"))
        result = mixed_strategy(NormalFormGame("Test", players, payoffs, symmetric=True))
        self.assertTrue(result.is_equilibrium)
        for strategy in result.strategies:
            self.assertAlmostEqual(strategy["Wait"], 1 / 3)

    def test_mistakes_are_refused(self):
        with self.assertRaises(ValueError):  # three payoffs are missing
            NormalFormGame.from_matrix("Test", ("A", "B"), ("X", "Y"), {("X", "X"): (1, 1)})
        with self.assertRaises(ValueError):  # there is no such action
            prisoner_dilemma.build().payoff(("Defect", "Confess"))


class SimulationTest(unittest.TestCase):

    def test_a_seed_always_gives_the_same_rounds(self):
        first, again, other = (
            [result.rounds for result in compare_strategies(stag_hunt.build(), 50, seed)]
            for seed in (7, 7, 8)
        )
        self.assertEqual(first, again)
        self.assertNotEqual(first, other)

    def test_random_and_mixed_draw_different_rounds(self):
        """With the same random numbers, they would match in most rounds."""
        random, _, mixed = compare_strategies(stag_hunt.build(), 1000, 42)
        same = sum(a.profile == b.profile for a, b in zip(random.rounds, mixed.rounds))
        self.assertLess(same, 500)


# ── Report and menu ─────────────────────────────────────────────────

def play(function, *arguments, typed=()):
    """Call a function while the user types these answers.

    Returns its result, everything it printed, and the questions it asked.
    """
    output = io.StringIO()
    with redirect_stdout(output), patch("builtins.input", side_effect=typed) as asked:
        result = function(*arguments)
    return result, output.getvalue(), [call.args[0] for call in asked.call_args_list]


class ShowcaseTest(unittest.TestCase):

    def test_menu_options_open_the_right_games(self):
        for option, game in GAMES.items():
            self.assertEqual(game.build().name, MENU_OPTIONS[option])

    def test_full_report(self):
        _, report, _ = play(run_all, 10, 1)
        for option in GAMES:
            self.assertIn(f" {MENU_OPTIONS[option].upper()} ", report)
        self.assertEqual(report.count("[4] Simulation: 10 rounds, seed 1"), 6)
        # Other characters can crash Python when the report is saved to a file.
        self.assertTrue(report.isascii())

    def test_every_round_is_printed(self):
        _, report, _ = play(stag_hunt.run, 25, 1)
        rounds = re.findall(r"^\| (\d+) +\| (?:Stag|Hare) ", report, re.MULTILINE)
        self.assertEqual(rounds, [str(number) for number in range(1, 26)] * 3)

    def test_extra_sections_of_the_group_games(self):
        _, report, _ = play(tragedy_of_common.run, 10, 1, 4)
        self.assertIn("they lose 3 each on average", report)
        _, report, _ = play(voting.run, 10, 1, 3)
        self.assertRegex(report, r"\| Library +\| 3 +\| 3 +\|")  # wins 3, all without dominated votes
        self.assertIn("Honest voting is not an equilibrium", report)

    def test_menu_session(self):
        """Settings (50 rounds, seed 7), then Voting with 5 voters, then Exit."""
        answers = ["8", "50", "7", "6", "5", "", "0"]
        _, report, questions = play(run_menu, 100, 42, typed=answers)
        self.assertTrue(any("voters" in question for question in questions))
        self.assertIn("Voters:   5\n", report)
        self.assertIn("[4] Simulation: 50 rounds, seed 7", report)
        self.assertTrue(report.endswith("Goodbye!\n"))

    def test_wrong_answers_are_asked_again(self):
        number, _, _ = play(ask_int, "Herders", 2, 12, 4, typed=["abc", "1", "13", "2.5", "5"])
        self.assertEqual(number, 5)
        number, _, _ = play(ask_int, "Herders", 2, 12, 4, typed=[""])  # Enter gives the default
        self.assertEqual(number, 4)
        option, _, _ = play(ask_choice, "Option", ["1", "2"], typed=["", "x", "2"])
        self.assertEqual(option, "2")

    def test_number_formats(self):
        self.assertEqual(format_exact(15 / 7), "15/7 (2.14)")
        self.assertEqual(format_probability(5 / 7), "5/7 (71.4%)")
        self.assertEqual(format_average(-0.001), "0.00")

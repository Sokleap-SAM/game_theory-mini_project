"""Prisoner's Dilemma.

Defect is strictly dominant for both prisoners, so (Defect, Defect) is
the only equilibrium, although both would earn more by cooperating.
"""

from elements.payoff import NormalFormGame
from utils.console import print_matrix_game
from utils.constants import PD_ACTIONS, PD_DESCRIPTION, PD_NAME, PD_PAYOFFS, PD_PLAYERS


def build() -> NormalFormGame:
    """The game, built from its payoff matrix."""
    return NormalFormGame.from_matrix(PD_NAME, PD_PLAYERS, PD_ACTIONS, PD_PAYOFFS)


def run(rounds: int, seed: int) -> None:
    """Print the game's full report."""
    print_matrix_game(build(), PD_DESCRIPTION, rounds, seed)

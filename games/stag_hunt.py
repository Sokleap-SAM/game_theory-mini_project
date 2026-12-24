"""Stag Hunt.

Hunting the stag together pays the most, but the hare is the safer
choice. Both (Stag, Stag) and (Hare, Hare) are equilibria.
"""

from elements.payoff import NormalFormGame
from utils.console import print_matrix_game
from utils.constants import STAG_ACTIONS, STAG_DESCRIPTION, STAG_NAME, STAG_PAYOFFS, STAG_PLAYERS


def build() -> NormalFormGame:
    """The game, built from its payoff matrix."""
    return NormalFormGame.from_matrix(STAG_NAME, STAG_PLAYERS, STAG_ACTIONS, STAG_PAYOFFS)


def run(rounds: int, seed: int) -> None:
    """Print the game's full report."""
    print_matrix_game(build(), STAG_DESCRIPTION, rounds, seed)

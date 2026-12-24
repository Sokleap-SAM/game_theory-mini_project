"""Matching Pennies.

Whatever one player wins, the other loses. Someone always wants to
switch, so there is no pure equilibrium, only a mixed one.
"""

from elements.payoff import NormalFormGame
from utils.console import print_matrix_game
from utils.constants import MP_ACTIONS, MP_DESCRIPTION, MP_NAME, MP_PAYOFFS, MP_PLAYERS


def build() -> NormalFormGame:
    """The game, built from its payoff matrix."""
    return NormalFormGame.from_matrix(MP_NAME, MP_PLAYERS, MP_ACTIONS, MP_PAYOFFS)


def run(rounds: int, seed: int) -> None:
    """Print the game's full report."""
    print_matrix_game(build(), MP_DESCRIPTION, rounds, seed)

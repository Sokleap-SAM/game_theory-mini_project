"""Battle of the Sexes.

Both players want to coordinate, but each prefers a different place.
There are two pure equilibria, one for each place, and a mixed one.
"""

from elements.payoff import NormalFormGame
from utils.console import print_matrix_game
from utils.constants import BOS_ACTIONS, BOS_DESCRIPTION, BOS_NAME, BOS_PAYOFFS, BOS_PLAYERS


def build() -> NormalFormGame:
    """The game, built from its payoff matrix."""
    return NormalFormGame.from_matrix(BOS_NAME, BOS_PLAYERS, BOS_ACTIONS, BOS_PAYOFFS)


def run(rounds: int, seed: int) -> None:
    """Print the game's full report."""
    print_matrix_game(build(), BOS_DESCRIPTION, rounds, seed)

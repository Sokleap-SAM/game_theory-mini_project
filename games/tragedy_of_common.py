"""Tragedy of the Commons, for any number of herders.

Grazing High pays each herder more whatever the others do, so everyone
does it. The shared pasture suffers, and all of them earn less than if
they had all grazed Low.
"""

from elements.payoff import NormalFormGame, Profile
from elements.player import make_players
from elements.strategies import fixed_profile
from utils.console import (
    print_decision_rules,
    print_equilibria,
    print_section,
    print_simulation,
    print_table,
    print_title,
)
from utils.constants import (
    TOC_ACTIONS,
    TOC_CAPACITY_BASE,
    TOC_CAPACITY_PER_PLAYER,
    TOC_DEFAULT_PLAYERS,
    TOC_DESCRIPTION,
    TOC_NAME,
    TOC_PLAYER_LABEL,
)
from utils.helper_functions import format_number


def _capacity(num_players: int) -> int:
    """The number of goats at which the grass runs out."""
    return TOC_CAPACITY_PER_PLAYER * num_players + TOC_CAPACITY_BASE


def build(num_players: int = TOC_DEFAULT_PLAYERS) -> NormalFormGame:
    """The game for a given number of herders."""
    capacity = _capacity(num_players)

    def payoffs(profile: Profile) -> list[int]:
        """Every goat is worth the grass that is left."""
        goats = [TOC_ACTIONS[action] for action in profile]
        grass_left = capacity - sum(goats)
        return [own * grass_left for own in goats]

    players = make_players(TOC_PLAYER_LABEL, num_players, TOC_ACTIONS)
    return NormalFormGame(TOC_NAME, players, payoffs, symmetric=True)


def _print_setup(game: NormalFormGame) -> None:
    """Section 1: the rules, then what one herder earns in every situation."""
    herders = game.num_players
    low, high = TOC_ACTIONS
    choices = ", ".join(f"{action} = {goats} goats" for action, goats in TOC_ACTIONS.items())

    print_section(1, "Setup")
    print(f"Herders:  {herders}")
    print(f"Choices:  {choices}")
    print(f"Capacity: {_capacity(herders)} goats ({TOC_CAPACITY_PER_PLAYER} per herder + {TOC_CAPACITY_BASE})")
    print("Payoff:   own goats x (capacity - all goats on the pasture)")

    print("\nWhat one herder earns:")
    rows = []
    for k in range(herders):
        others = (high,) * k + (low,) * (herders - 1 - k)
        pays = [game.payoff_for(0, action, others) for action in (low, high)]
        rows.append([str(k), *(format_number(p) for p in pays)])
    print_table([f"Others choosing {high}", f"{low} pays", f"{high} pays"], rows)


def _print_tragedy(game: NormalFormGame) -> None:
    """Compare the equilibrium with the outcome that pays the group most."""

    def average(profile: Profile) -> float:
        return sum(game.payoff(profile)) / game.num_players

    equilibrium = fixed_profile(game)
    best = max(game.profiles(), key=average)

    print("\nThe equilibrium compared with the best outcome for the group")
    print_table(
        ["Outcome", *(f"Chose {action}" for action in TOC_ACTIONS), "Average payoff", "Group total"],
        [
            [
                label,
                *(str(profile.count(action)) for action in TOC_ACTIONS),
                format_number(average(profile)),
                format_number(sum(game.payoff(profile))),
            ]
            for label, profile in (("Equilibrium", equilibrium), ("Best for the group", best))
        ],
    )
    loss = average(best) - average(equilibrium)
    print(f"Because each herder chooses alone, they lose {format_number(loss)} each on average.")


def run(rounds: int, seed: int, num_players: int = TOC_DEFAULT_PLAYERS) -> None:
    """Print the game's full report."""
    game = build(num_players)
    print_title(game.name, TOC_DESCRIPTION)
    _print_setup(game)
    print_decision_rules(game)
    print_equilibria(game)
    _print_tragedy(game)
    print_simulation(game, rounds, seed)

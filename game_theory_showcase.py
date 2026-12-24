"""Game Theory Showcase: choose a game from the menu, or print every report.

    python game_theory_showcase.py          interactive menu
    python game_theory_showcase.py --all    full report for all six games
"""

from argparse import ArgumentParser

from games import (
    battle_of_sexes,
    matching_pennies,
    prisoner_dilemma,
    stag_hunt,
    tragedy_of_common,
    voting,
)
from utils.console import print_banner, print_menu
from utils.constants import (
    DEFAULT_ROUNDS,
    DEFAULT_SEED,
    MAX_ROUNDS,
    MAX_SEED,
    MENU_EXIT,
    MENU_OPTIONS,
    MENU_RUN_ALL,
    MENU_SETTINGS,
    MIN_ROUNDS,
    MIN_SEED,
    TOC_DEFAULT_PLAYERS,
    TOC_MAX_PLAYERS,
    TOC_MIN_PLAYERS,
    VOTE_DEFAULT_PLAYERS,
    VOTE_MAX_PLAYERS,
    VOTE_MIN_PLAYERS,
)
from utils.helper_functions import ask_choice, ask_int

# Menu option -> the module that prints that game's report.
GAMES = {
    "1": prisoner_dilemma,
    "2": battle_of_sexes,
    "3": stag_hunt,
    "4": matching_pennies,
    "5": tragedy_of_common,
    "6": voting,
}

# Games for any number of players: menu option -> the question to ask, then
# the smallest, largest and default answer.
GROUP_SIZES = {
    "5": ("Number of herders", TOC_MIN_PLAYERS, TOC_MAX_PLAYERS, TOC_DEFAULT_PLAYERS),
    "6": ("Number of voters", VOTE_MIN_PLAYERS, VOTE_MAX_PLAYERS, VOTE_DEFAULT_PLAYERS),
}


def run_game(option: str, rounds: int, seed: int) -> None:
    """Print one game's report, after asking for the group size if needed."""
    game = GAMES[option]
    if option in GROUP_SIZES:
        game.run(rounds, seed, ask_int(*GROUP_SIZES[option]))
    else:
        game.run(rounds, seed)


def run_all(rounds: int, seed: int) -> None:
    """Print all six reports, with the default group sizes."""
    for game in GAMES.values():
        game.run(rounds, seed)


def ask_settings(rounds: int, seed: int) -> tuple[int, int]:
    """Ask for new simulation settings. Pressing Enter keeps the current ones."""
    rounds = ask_int("Rounds per strategy", MIN_ROUNDS, MAX_ROUNDS, rounds)
    seed = ask_int("Random seed", MIN_SEED, MAX_SEED, seed)
    return rounds, seed


def run_menu(rounds: int, seed: int) -> None:
    """Show the menu again after every choice, until the user exits."""
    while True:
        print()
        print_banner()
        print_menu(rounds, seed)
        option = ask_choice("\nChoose an option: ", MENU_OPTIONS)

        if option == MENU_EXIT:
            print("Goodbye!")
            return
        if option == MENU_SETTINGS:
            rounds, seed = ask_settings(rounds, seed)
            continue
        if option == MENU_RUN_ALL:
            run_all(rounds, seed)
        else:
            run_game(option, rounds, seed)
        input("\nPress Enter to return to the menu...")


def main() -> None:
    parser = ArgumentParser(description="Six games, and how players choose in each of them.")
    parser.add_argument(
        "--all", action="store_true", help="print the full report for all six games, without the menu"
    )
    show_all = parser.parse_args().all

    try:
        if show_all:
            print_banner()
            run_all(DEFAULT_ROUNDS, DEFAULT_SEED)
        else:
            run_menu(DEFAULT_ROUNDS, DEFAULT_SEED)
    except (EOFError, KeyboardInterrupt):  # the input was closed, or Ctrl+C
        print("\nGoodbye!")


if __name__ == "__main__":
    main()

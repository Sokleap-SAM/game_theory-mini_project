"""Everything the showcase prints: banner, menu, tables and report sections.

Print plain ASCII only. Other characters, such as box-drawing lines, can
crash Python on Windows when the report is saved with `--all > output.txt`.
"""

from collections import Counter
from textwrap import fill
from typing import Iterable, Sequence

from elements.payoff import NormalFormGame, Profile
from elements.strategies import (
    RuleResult,
    compare_strategies,
    dominant,
    maximax,
    maximin,
    mixed_strategy,
    pure_nash,
)
from utils.constants import (
    APP_SUBTITLE,
    APP_TITLE,
    LINE_WIDTH,
    MAX_PLAYER_COLUMNS,
    MENU_OPTIONS,
    STRATEGY_NOTES,
)
from utils.helper_functions import (
    format_average,
    format_exact,
    format_number,
    format_payoffs,
    format_probability,
)


# ── Building blocks ─────────────────────────────────────────────────

def print_banner() -> None:
    """The app title, shown above the menu."""
    print("=" * LINE_WIDTH)
    print(APP_TITLE.center(LINE_WIDTH).rstrip())
    print(APP_SUBTITLE.center(LINE_WIDTH).rstrip())
    print("=" * LINE_WIDTH)


def print_menu(rounds: int, seed: int) -> None:
    """Every menu option, then the current simulation settings."""
    for key, label in MENU_OPTIONS.items():
        print(f"  {key}. {label}")
    print(f"\nSimulation settings: {rounds} rounds, seed {seed}")


def print_title(title: str, description: str) -> None:
    """The heading of one game's report, and what the game is about."""
    print("\n" + f" {title.upper()} ".center(LINE_WIDTH, "="))
    print(fill(description, LINE_WIDTH))


def print_section(number: int, title: str) -> None:
    """A numbered heading inside a game's report."""
    print(f"\n[{number}] {title}")


def print_table(headers: Sequence[str], rows: Iterable[Sequence[str]]) -> None:
    """Print rows of text in aligned columns: | Round # | Payoff |."""
    table = [headers, *rows]
    widths = [max(len(cell) for cell in column) for column in zip(*table)]
    lines = [
        "| " + " | ".join(cell.ljust(width) for cell, width in zip(row, widths)) + " |"
        for row in table
    ]
    lines.insert(1, "|" + "|".join("-" * (width + 2) for width in widths) + "|")
    print("\n".join(lines))


# ── Turning a game into table cells ─────────────────────────────────

def _player_rows(game: NormalFormGame) -> list[tuple[str, int]]:
    """The (label, index) of every player who needs a row of their own.

    In a symmetric game with more than 2 players, one row covers them all.
    """
    if game.symmetric and game.num_players > 2:
        return [("Everyone", 0)]
    return [(player.name, i) for i, player in enumerate(game.players)]


def _all_actions(game: NormalFormGame) -> list[str]:
    """Every action in the game, in order and without repeats."""
    return list(dict.fromkeys(a for player in game.players for a in player.actions))


def _profile_headers(game: NormalFormGame) -> list[str]:
    """The column headings for _profile_cells."""
    if game.num_players == 2:
        return [*(f"{player} action" for player in game.players), "Payoff"]
    if game.num_players <= MAX_PLAYER_COLUMNS:
        return [*(player.name for player in game.players), "Payoff"]
    return [*(f"Chose {action}" for action in _all_actions(game)), "Average payoff"]


def _profile_cells(game: NormalFormGame, profile: Profile) -> list[str]:
    """What everyone played and earned: one action per player, or in large
    groups the number of players who chose each action."""
    payoffs = game.payoff(profile)
    if game.num_players <= MAX_PLAYER_COLUMNS:
        return [*profile, format_payoffs(payoffs)]
    chosen = Counter(profile)
    average = sum(payoffs) / len(payoffs)
    return [*(str(chosen[action]) for action in _all_actions(game)), format_average(average)]


def _advice(result: RuleResult) -> str:
    """The recommended action and its score: "Stag (10)".

    Says "any action" when they all tie, because then the rule does not
    help the player choose.
    """
    all_tie = result.is_tie and len(result.actions) == len(result.scores)
    names = "any action" if all_tie else " or ".join(result.actions)
    return f"{names} ({format_number(result.value)})"


# ── Report sections ─────────────────────────────────────────────────

def print_payoff_matrix(game: NormalFormGame) -> None:
    """Section 1 of a 2-player game."""
    row_player, column_player = game.players
    print_section(1, "Payoff matrix")
    print(f"{row_player} chooses the row and {column_player} chooses the column.")
    print(f"Each cell shows ({row_player}'s payoff, {column_player}'s payoff).")
    print_table(
        ["", *column_player.actions],
        [
            [row, *(format_payoffs(game.payoff((row, column))) for column in column_player.actions)]
            for row in row_player.actions
        ],
    )


def print_decision_rules(game: NormalFormGame) -> None:
    """Section 2: what maximax, maximin and dominance advise."""
    print_section(2, "Decision rules")
    players = _player_rows(game)
    dominants = [dominant(game, i) for _, i in players]
    print_table(
        ["Player", "Maximax (best case)", "Maximin (worst case)", "Dominant strategy"],
        [
            [
                label,
                _advice(maximax(game, i)),
                _advice(maximin(game, i)),
                f"{best.action} ({best.kind})" if best else "none",
            ]
            for (label, i), best in zip(players, dominants)
        ],
    )
    if not any(dominants):
        print("Note: no player has a dominant strategy.")


def print_equilibria(game: NormalFormGame) -> None:
    """Section 3: every pure equilibrium, then the mixed strategy."""
    print_section(3, "Nash equilibria and mixed strategy")

    equilibria = pure_nash(game)
    if equilibria:
        print(f"Pure Nash equilibria: {len(equilibria)}")
        headers = _profile_headers(game)
        rows = [_profile_cells(game, profile) for profile in equilibria]
        if game.num_players > MAX_PLAYER_COLUMNS:
            # Many equilibria give the same row, so print it once with a count.
            headers.append("Equilibria")
            rows.sort(key=lambda row: [int(cell) for cell in row[:-1]], reverse=True)
            rows = [[*row, str(count)] for row, count in Counter(map(tuple, rows)).items()]
        print_table(headers, rows)
    else:
        print("Pure Nash equilibria: none. In every outcome, someone gains by switching.")

    mixed = mixed_strategy(game)
    if mixed.is_pure:
        note = "no real mix, because every player has a dominant strategy"
    elif mixed.is_equilibrium:
        note = "an equilibrium, because nobody gains by switching"
    else:
        note = "an equal mix of the actions that are not dominated (not an equilibrium)"
    print(f"\nMixed strategy: {note}")
    actions = _all_actions(game)
    print_table(
        ["Player", *actions, "Expected payoff"],
        [
            [
                label,
                *(format_probability(mixed.strategies[i].get(a, 0)) for a in actions),
                format_exact(mixed.payoffs[i]),
            ]
            for label, i in _player_rows(game)
        ],
    )


def print_simulation(game: NormalFormGame, rounds: int, seed: int) -> None:
    """Section 4: every round of each strategy, then the averages compared."""
    print_section(4, f"Simulation: {rounds} rounds, seed {seed}")
    comparison = [[player.name] for player in game.players]
    results = compare_strategies(game, rounds, seed)
    for result in results:
        print(f"\n* Strategy: {result.label} ({STRATEGY_NOTES[result.label]})")
        print_table(
            ["Round #", *_profile_headers(game)],
            [[str(r.number), *_profile_cells(game, r.profile)] for r in result.rounds],
        )

        averages = result.averages
        if game.num_players <= MAX_PLAYER_COLUMNS:
            earned = ", ".join(
                f"{player} = {format_average(a)}" for player, a in zip(game.players, averages)
            )
        else:
            earned = f"all players = {format_average(sum(averages) / len(averages))}"
        print(f"Result: average payoff {earned}")

        for row, average, expected in zip(comparison, averages, result.expected):
            row.append(f"{format_average(average)} ({format_average(expected)})")

    print("\nAverage payoffs compared (theory in brackets)")
    print_table(["Player", *(result.label for result in results)], comparison)


def print_matrix_game(game: NormalFormGame, description: str, rounds: int, seed: int) -> None:
    """The full report of a 2-player game."""
    print_title(game.name, description)
    print_payoff_matrix(game)
    print_decision_rules(game)
    print_equilibria(game)
    print_simulation(game, rounds, seed)

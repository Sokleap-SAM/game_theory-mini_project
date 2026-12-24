"""Voting, for any number of voters.

The project with the most votes wins. A vote for your favourite can be
wasted, so backing a compromise sometimes pays more than voting honestly.
"""

from collections import Counter
from itertools import cycle, islice

from elements.payoff import NormalFormGame, Profile
from elements.player import make_players
from elements.strategies import dominated_actions, is_pure_nash, pure_nash
from utils.console import (
    print_decision_rules,
    print_equilibria,
    print_section,
    print_simulation,
    print_table,
    print_title,
)
from utils.constants import (
    EPSILON,
    VOTE_CANDIDATES,
    VOTE_DEFAULT_PLAYERS,
    VOTE_DESCRIPTION,
    VOTE_NAME,
    VOTE_PLAYER_LABEL,
    VOTE_PREFERENCE_PATTERN,
    VOTE_RANK_UTILITY,
)
from utils.helper_functions import format_number


def _utilities(num_voters: int) -> list[dict[str, int]]:
    """What each voter earns from each project, if that project wins.

    The rankings start again when there are more voters than rankings.
    """
    rankings = islice(cycle(VOTE_PREFERENCE_PATTERN), num_voters)
    return [dict(zip(ranking, VOTE_RANK_UTILITY, strict=True)) for ranking in rankings]


def _winners(profile: Profile) -> list[str]:
    """The project with the most votes, or several projects if they tie."""
    votes = Counter(profile)
    most = max(votes.values())
    return [project for project in VOTE_CANDIDATES if votes[project] == most]


def build(num_players: int = VOTE_DEFAULT_PLAYERS) -> NormalFormGame:
    """The game for a given number of voters."""
    utilities = _utilities(num_players)

    def payoffs(profile: Profile) -> list[float]:
        """What the winner is worth to each voter. A tie is settled by a fair
        lottery, so it is worth the average of the tied projects."""
        winners = _winners(profile)
        return [sum(utility[w] for w in winners) / len(winners) for utility in utilities]

    players = make_players(VOTE_PLAYER_LABEL, num_players, VOTE_CANDIDATES)
    return NormalFormGame(VOTE_NAME, players, payoffs)


def _print_setup(game: NormalFormGame) -> None:
    """Section 1: the rules, then what every project is worth to each voter."""
    print_section(1, "Setup")
    print(f"Voters:   {game.num_players}")
    print(f"Projects: {', '.join(VOTE_CANDIDATES)}")
    print("Winner:   the project with the most votes")
    print("Tie:      a fair lottery, so it pays the average of the tied projects")

    print("\nWhat each voter earns if a project wins:")
    print_table(
        ["Player", *VOTE_CANDIDATES],
        [
            [voter.name, *(format_number(utility[project]) for project in VOTE_CANDIDATES)]
            for voter, utility in zip(game.players, _utilities(game.num_players))
        ],
    )


def _print_dominated_votes(game: NormalFormGame) -> None:
    """The votes a voter never needs, even without a dominant strategy."""
    rows = []
    for i, voter in enumerate(game.players):
        votes = [f"{result.action} ({result.kind})" for result in dominated_actions(game, i)]
        rows.append([voter.name, ", ".join(votes) or "none"])

    print("\nDominated votes (another vote always pays at least as much)")
    print_table(["Player", "Dominated votes"], rows)


def _print_winners(game: NormalFormGame) -> None:
    """Which project the equilibria elect, with and without dominated votes."""
    dominated = [
        {result.action for result in dominated_actions(game, i)}
        for i in range(game.num_players)
    ]
    total, sensible = Counter(), Counter()
    for profile in pure_nash(game):
        winners = _winners(profile)
        label = winners[0] if len(winners) == 1 else "-".join(winners) + " tie"
        total[label] += 1
        if not any(vote in votes for vote, votes in zip(profile, dominated)):
            sensible[label] += 1

    print("\nWhich project wins in the pure equilibria")
    print_table(
        ["Winner", "Equilibria", "Without dominated votes"],
        [[label, str(count), str(sensible[label])] for label, count in total.items()],
    )


def _print_honest_voting(game: NormalFormGame) -> None:
    """Check whether everyone voting for their favourite is an equilibrium."""
    honest = tuple(max(utility, key=utility.get) for utility in _utilities(game.num_players))
    rows = []
    for i, voter in enumerate(game.players):
        others = game.opponents_of(i, honest)
        pays = {vote: game.payoff_for(i, vote, others) for vote in voter.actions}
        now, best = honest[i], max(pays, key=pays.get)
        gains = pays[best] > pays[now] + EPSILON
        rows.append([
            voter.name,
            f"{now} ({format_number(pays[now])})",
            f"{best} ({format_number(pays[best])})" if gains else "none",
        ])

    print("\nIf everyone votes for their favourite (payoffs in brackets)")
    print_table(["Player", "Honest vote", "Better vote"], rows)
    if is_pure_nash(game, honest):
        print("Honest voting is an equilibrium, because nobody gains by switching.")
    else:
        print("Honest voting is not an equilibrium, because someone gains by switching.")


def run(rounds: int, seed: int, num_players: int = VOTE_DEFAULT_PLAYERS) -> None:
    """Print the game's full report."""
    game = build(num_players)
    print_title(game.name, VOTE_DESCRIPTION)
    _print_setup(game)
    print_decision_rules(game)
    _print_dominated_votes(game)
    print_equilibria(game)
    _print_winners(game)
    _print_honest_voting(game)
    print_simulation(game, rounds, seed)

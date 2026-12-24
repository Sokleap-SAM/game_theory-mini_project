"""Decision rules and equilibrium concepts: the shared evaluation engine.

Every function here takes a NormalFormGame and a player index, so the
same code evaluates a 2x2 matrix game and an N-player game. Nothing in
this module knows about any specific game.
"""

from dataclasses import dataclass
from typing import Callable, Iterable

from elements.payoff import NormalFormGame
from utils.constants import EPSILON


@dataclass(frozen=True)
class RuleResult:
    """The outcome of applying a decision rule for one player."""

    rule: str                    # e.g. "Maximax"
    actions: tuple[str, ...]     # recommended action(s); several means a tie
    value: float                 # the score of the recommended action(s)
    scores: dict[str, float]     # the score the rule gives every action

    @property
    def is_tie(self) -> bool:
        return len(self.actions) > 1


def _best_actions(rule: str, scores: dict[str, float]) -> RuleResult:
    """Pick every action whose score equals the highest score (within EPSILON)."""
    best = max(scores.values())
    winners = tuple(a for a, s in scores.items() if s >= best - EPSILON)
    return RuleResult(rule, winners, best, scores)


def _score_actions(
    game: NormalFormGame,
    i: int,
    summarise: Callable[[Iterable[float]], float],
) -> dict[str, float]:
    """For each of player i's actions, summarise its payoffs over every
    combination of the other players' actions (with max, min, ...)."""
    return {
        action: summarise(
            game.payoff_for(i, action, opponents)
            for opponents in game.opponent_profiles(i)
        )
        for action in game.players[i].actions
    }


# ── Maximax ─────────────────────────────────────────────────────────

def maximax(game: NormalFormGame, i: int) -> RuleResult:
    """Optimistic rule: choose the action with the highest best-case payoff.

    Each action is scored by the most it could ever earn, assuming the
    other players happen to act in the way that suits player i best.
    """
    return _best_actions("Maximax", _score_actions(game, i, max))


# ── Maximin ─────────────────────────────────────────────────────────

def maximin(game: NormalFormGame, i: int) -> RuleResult:
    """Pessimistic (security) rule: choose the action with the highest
    worst-case payoff.

    Each action is scored by the least it could earn, so the chosen
    action guarantees at least `value` whatever the others do.
    """
    return _best_actions("Maximin", _score_actions(game, i, min))

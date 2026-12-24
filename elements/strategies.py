"""Decision rules and equilibrium concepts: the shared evaluation engine.

Every function here takes a NormalFormGame, so the same code evaluates a
2x2 matrix game and an N-player game. Nothing in this module knows about
any specific game.

The decision rules (maximax, maximin, dominant) advise one player, so
they also take a player index. The equilibrium functions look at all
players at once, so they take only the game.
"""

from dataclasses import dataclass
from typing import Callable, Iterable

from elements.payoff import NormalFormGame, Profile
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


# ── Dominance ───────────────────────────────────────────────────────

STRICT = "strict"
WEAK = "weak"


@dataclass(frozen=True)
class DominanceResult:
    """An action that dominates, or is dominated, and how strongly."""

    action: str
    kind: str                    # STRICT or WEAK


def dominance(game: NormalFormGame, i: int, a: str, b: str) -> str | None:
    """Say how player i's action `a` dominates their action `b`, if it does.

    The two payoffs are compared against every combination of the other
    players' actions:
      STRICT -- a pays more every time
      WEAK   -- a never pays less, and pays more at least once
      None   -- a does not dominate b
    """
    gains = [
        game.payoff_for(i, a, opponents) - game.payoff_for(i, b, opponents)
        for opponents in game.opponent_profiles(i)
    ]
    if min(gains) > EPSILON:
        return STRICT
    if min(gains) >= -EPSILON and max(gains) > EPSILON:
        return WEAK
    return None


def dominant(game: NormalFormGame, i: int) -> DominanceResult | None:
    """Dominant strategy: the action that is best whatever the others do.

    It must dominate every other action of player i, so there is at most
    one. It counts as WEAK if any of those comparisons is only weak.
    Returns None when player i has no dominant strategy.
    """
    actions = game.players[i].actions
    for action in actions:
        kinds = [dominance(game, i, action, other) for other in actions if other != action]
        if None not in kinds:
            return DominanceResult(action, WEAK if WEAK in kinds else STRICT)
    return None


def dominated_actions(game: NormalFormGame, i: int) -> list[DominanceResult]:
    """Player i's actions that another of their actions dominates.

    Something else always does at least as well, so the player never needs
    these. A player can have dominated actions without having a dominant
    one, because the remaining actions may not dominate each other.
    """
    actions = game.players[i].actions
    results = []
    for action in actions:
        kinds = [dominance(game, i, other, action) for other in actions if other != action]
        if STRICT in kinds:
            results.append(DominanceResult(action, STRICT))
        elif WEAK in kinds:
            results.append(DominanceResult(action, WEAK))
    return results


# ── Pure Nash equilibrium ───────────────────────────────────────────

def is_pure_nash(game: NormalFormGame, profile: Profile) -> bool:
    """True if no player can earn more by changing only their own action.

    A switch that pays exactly the same does not break an equilibrium.
    """
    current = game.payoff(profile)
    for i, player in enumerate(game.players):
        opponents = game.opponents_of(i, profile)
        best = max(game.payoff_for(i, action, opponents) for action in player.actions)
        if best > current[i] + EPSILON:
            return False
    return True


def pure_nash(game: NormalFormGame) -> list[Profile]:
    """Every pure Nash equilibrium, found by checking all action profiles.

    The list is empty when the game has none.
    """
    return [profile for profile in game.profiles() if is_pure_nash(game, profile)]

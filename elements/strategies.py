"""Decision rules, equilibria and simulation: the shared evaluation engine.

Every function here takes a NormalFormGame, so the same code evaluates a
2x2 matrix game and an N-player game. Nothing in this module knows about
any specific game.

The decision rules (maximax, maximin, dominant) advise one player, so
they also take a player index. The equilibrium functions look at all
players at once, so they do not.
"""

from dataclasses import dataclass
from itertools import product
from math import comb, prod
from random import Random
from typing import Callable, Iterable

from elements.payoff import NormalFormGame, Profile
from utils.constants import DEFAULT_ROUNDS, DEFAULT_SEED, EPSILON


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


# ── Mixed strategy ──────────────────────────────────────────────────

# One player's mixed strategy: the probability of playing each action.
MixedStrategy = dict[str, float]


@dataclass(frozen=True)
class MixedResult:
    """A mixed strategy for every player, and what it earns on average."""

    strategies: tuple[MixedStrategy, ...]    # one per player, in player order
    payoffs: tuple[float, ...]               # expected payoff of each player
    is_equilibrium: bool                     # True if nobody gains by switching

    @property
    def is_pure(self) -> bool:
        """True if every player puts all their probability on one action."""
        return all(max(s.values()) > 1 - EPSILON for s in self.strategies)


def expected_payoffs(
    game: NormalFormGame, strategies: tuple[MixedStrategy, ...]
) -> tuple[float, ...]:
    """Each player's average payoff when everyone plays their mixed strategy.

    Every action profile counts in proportion to its probability. Players
    choose independently, so that is the product of their probabilities.
    """
    used = [[(a, p) for a, p in s.items() if p > 0] for s in strategies]
    totals = [0.0] * game.num_players
    for choices in product(*used):
        probability = prod(p for _, p in choices)
        payoffs = game.payoff(tuple(action for action, _ in choices))
        for i, payoff in enumerate(payoffs):
            totals[i] += probability * payoff
    return tuple(totals)


def is_mixed_nash(game: NormalFormGame, strategies: tuple[MixedStrategy, ...]) -> bool:
    """True if no player can raise their expected payoff by switching.

    Only switches to a single action are checked, because a mix never
    pays more than the best action in it.
    """
    current = expected_payoffs(game, strategies)
    for i, player in enumerate(game.players):
        for action in player.actions:
            switched = strategies[:i] + ({action: 1.0},) + strategies[i + 1:]
            if expected_payoffs(game, switched)[i] > current[i] + EPSILON:
                return False
    return True


def _opposite_signs(a: float, b: float) -> bool:
    return min(a, b) < -EPSILON and max(a, b) > EPSILON


def _mix_two_players(game: NormalFormGame) -> tuple[MixedStrategy, ...] | None:
    """The equilibrium of a 2x2 game in which both players randomise.

    Each player mixes so that the *other* player earns the same from both
    actions. With p as the probability of a player's first action:
        p * if_first + (1 - p) * if_second = 0
    Returns None if no p strictly between 0 and 1 solves this.
    """
    strategies = []
    for i in (0, 1):
        other = 1 - i
        first, second = game.players[i].actions
        x, y = game.players[other].actions
        # What the other player gains from x over y, for each action of player i.
        if_first = game.payoff_for(other, x, (first,)) - game.payoff_for(other, y, (first,))
        if_second = game.payoff_for(other, x, (second,)) - game.payoff_for(other, y, (second,))
        if not _opposite_signs(if_first, if_second):
            return None
        p = if_second / (if_second - if_first)
        strategies.append({first: p, second: 1 - p})
    return tuple(strategies)


def _mix_symmetric(game: NormalFormGame) -> tuple[MixedStrategy, ...] | None:
    """The equilibrium of a symmetric 2-action game in which every player
    uses the same mix, for any number of players.

    Finds the probability p of the first action at which a player earns
    the same from both actions while all the others also play p. Returns
    None if the same action is better at p = 0 and at p = 1.
    """
    first, second = game.players[0].actions
    others = game.num_players - 1

    # gains[k]: what a player gains from `first` over `second` when k of
    # the others choose `first`.
    gains = []
    for k in range(others + 1):
        opponents = (first,) * k + (second,) * (others - k)
        gains.append(game.payoff_for(0, first, opponents) - game.payoff_for(0, second, opponents))
    if not _opposite_signs(gains[0], gains[-1]):
        return None

    def expected_gain(p: float) -> float:
        """Average the gains, using the binomial probability of each k."""
        return sum(
            comb(others, k) * p**k * (1 - p) ** (others - k) * gain
            for k, gain in enumerate(gains)
        )

    # Bisection: halve the interval that contains the sign change until p
    # is as precise as a float can be.
    low, high = 0.0, 1.0
    for _ in range(60):
        p = (low + high) / 2
        if (expected_gain(p) > 0) == (gains[0] > 0):
            low = p
        else:
            high = p
    return tuple({first: p, second: 1 - p} for _ in game.players)


def _mix_undominated(game: NormalFormGame) -> tuple[MixedStrategy, ...]:
    """Every player shares the probability equally between the actions that
    nothing dominates, so a dominant action gets probability 1."""
    strategies = []
    for i, player in enumerate(game.players):
        dominated = {result.action for result in dominated_actions(game, i)}
        share = 1 / (player.num_actions - len(dominated))
        strategies.append({a: 0.0 if a in dominated else share for a in player.actions})
    return tuple(strategies)


def mixed_strategy(game: NormalFormGame) -> MixedResult:
    """A mixed strategy for every player: an equilibrium when possible.

    Solves for the equilibrium in which players really randomise, in 2x2
    games and in symmetric 2-action games with more players. If there is
    none, or the game has another shape, every player mixes equally
    between their undominated actions. With a dominant strategy, that is
    the dominant action. Without one, the mix may not be an equilibrium,
    so check `is_equilibrium`.
    """
    strategies = None
    if all(player.num_actions == 2 for player in game.players):
        if game.num_players == 2:
            strategies = _mix_two_players(game)
        elif game.symmetric:
            strategies = _mix_symmetric(game)
    if strategies is None:
        strategies = _mix_undominated(game)
    return MixedResult(
        strategies, expected_payoffs(game, strategies), is_mixed_nash(game, strategies)
    )


# ── Simulation ──────────────────────────────────────────────────────

@dataclass(frozen=True)
class RoundResult:
    """One round of a simulation: what everyone played and earned."""

    number: int                              # 1 for the first round
    profile: Profile                         # the action each player drew
    payoffs: tuple[float, ...]               # what each player earned


@dataclass(frozen=True)
class SimulationResult:
    """Repeated rounds in which all players used one kind of strategy."""

    label: str                               # "Random", "Fixed" or "Mixed"
    strategies: tuple[MixedStrategy, ...]    # one per player, in player order
    rounds: list[RoundResult]                # every round, in order
    expected: tuple[float, ...]              # average payoffs in theory

    @property
    def averages(self) -> tuple[float, ...]:
        """The average payoff each player earned over all the rounds."""
        per_player = zip(*(r.payoffs for r in self.rounds))
        return tuple(sum(payoffs) / len(self.rounds) for payoffs in per_player)


def simulate(
    game: NormalFormGame,
    strategies: tuple[MixedStrategy, ...],
    rounds: int = DEFAULT_ROUNDS,
    seed: int = DEFAULT_SEED,
) -> list[RoundResult]:
    """Play the game for many rounds and return what happened in each one.

    In every round, each player draws an action using the probabilities
    in their strategy. The same seed always gives the same rounds.
    """
    if rounds < 1:
        raise ValueError("rounds must be at least 1.")
    rng = Random(seed)
    plays = [rng.choices(list(s), weights=list(s.values()), k=rounds) for s in strategies]
    return [
        RoundResult(number, profile, game.payoff(profile))
        for number, profile in enumerate(zip(*plays), start=1)
    ]


def fixed_profile(game: NormalFormGame) -> Profile:
    """The pure action each player repeats in the "Fixed" simulation.

    This is the pure equilibrium with the highest total payoff (the first
    one if several tie). If the game has no pure equilibrium, each player
    repeats their maximin action instead.
    """
    equilibria = pure_nash(game)
    if equilibria:
        return max(equilibria, key=lambda profile: sum(game.payoff(profile)))
    return tuple(maximin(game, i).actions[0] for i in range(game.num_players))


def compare_strategies(
    game: NormalFormGame, rounds: int = DEFAULT_ROUNDS, seed: int = DEFAULT_SEED
) -> list[SimulationResult]:
    """Simulate the game with every player random, then fixed, then mixed.

    All three are mixed strategies: Random gives every action the same
    probability, and Fixed gives one action probability 1.

    Each strategy gets its own seed. If they shared one, Random and Mixed
    would draw nearly the same rounds when their probabilities are close.
    """
    line_up = {
        "Random": tuple({a: 1 / p.num_actions for a in p.actions} for p in game.players),
        "Fixed": tuple({action: 1.0} for action in fixed_profile(game)),
        "Mixed": mixed_strategy(game).strategies,
    }
    return [
        SimulationResult(
            label,
            strategies,
            simulate(game, strategies, rounds, seed + k),
            expected_payoffs(game, strategies),
        )
        for k, (label, strategies) in enumerate(line_up.items())
    ]

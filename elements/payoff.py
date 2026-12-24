"""Normal-form game: the common structure every game is built on.

A game is a list of players plus a payoff function that maps an action
profile (one action per player) to a payoff for each player. A 2-player
payoff matrix is just the N = 2 case, built with NormalFormGame.from_matrix.

The engine (elements/strategies.py) only uses the methods below, so it
works the same way for a 2x2 matrix game and for an N-player game such
as Tragedy of the Commons or Voting.
"""

from itertools import product
from typing import Callable, Iterator, Mapping, Sequence

from elements.player import Player

# One action per player, in player order, e.g. ("Defect", "Cooperate").
Profile = tuple[str, ...]
# What the other players do, in player order, with player i left out.
OpponentProfile = tuple[str, ...]
PayoffFunction = Callable[[Profile], Sequence[float]]


class NormalFormGame:
    """A simultaneous-move game with any number of players."""

    def __init__(
        self,
        name: str,
        players: Sequence[Player],
        payoff_fn: PayoffFunction,
        symmetric: bool = False,
    ) -> None:
        """
        name       -- title shown in the report
        players    -- the players, in the order used by every profile
        payoff_fn  -- profile -> one payoff per player
        symmetric  -- True when every player has the same actions and
                      swapping players swaps payoffs (e.g. Tragedy of the
                      Commons). The report then shows one "any player" row.
        """
        if len(players) < 2:
            raise ValueError("A game needs at least 2 players.")
        names = [p.name for p in players]
        if len(set(names)) != len(names):
            raise ValueError(f"Player names must be unique: {names}")

        self.name = name
        self.players: tuple[Player, ...] = tuple(players)
        self.symmetric = symmetric
        self._payoff_fn = payoff_fn
        self._cache: dict[Profile, tuple[float, ...]] = {}

    # ── Construction from a payoff matrix ───────────────────────────

    @classmethod
    def from_matrix(
        cls,
        name: str,
        player_names: Sequence[str],
        actions: Sequence[str],
        payoffs: Mapping[tuple[str, str], tuple[float, float]],
    ) -> "NormalFormGame":
        """Build a 2-player game from {(row, col): (p1, p2)}.

        Both players share the same action names (true for all four matrix
        games in this project). Every (row, col) pair must have a payoff.
        """
        if len(player_names) != 2:
            raise ValueError("A payoff matrix game needs exactly 2 players.")

        missing = [pair for pair in product(actions, repeat=2) if pair not in payoffs]
        if missing:
            raise ValueError(f"{name}: no payoff for {missing}")

        players = [Player(n, actions) for n in player_names]
        table = {pair: tuple(values) for pair, values in payoffs.items()}

        # The matrix is symmetric when swapping the two players swaps payoffs.
        symmetric = all(
            table[(a, b)] == table[(b, a)][::-1] for a, b in product(actions, repeat=2)
        )
        return cls(name, players, lambda profile: table[profile], symmetric)

    # ── Basic information ───────────────────────────────────────────

    @property
    def num_players(self) -> int:
        return len(self.players)

    @property
    def action_sets(self) -> tuple[tuple[str, ...], ...]:
        return tuple(p.actions for p in self.players)

    @property
    def num_profiles(self) -> int:
        count = 1
        for player in self.players:
            count *= player.num_actions
        return count

    def is_matrix_game(self) -> bool:
        """True for a 2-player game, which the report prints as a matrix."""
        return self.num_players == 2

    # ── Profiles ────────────────────────────────────────────────────

    def profiles(self) -> Iterator[Profile]:
        """Every combination of actions, one per player."""
        return product(*self.action_sets)

    def opponent_profiles(self, i: int) -> Iterator[OpponentProfile]:
        """Every combination of actions the players other than i can choose."""
        others = [p.actions for k, p in enumerate(self.players) if k != i]
        return product(*others)

    @staticmethod
    def build_profile(i: int, action: str, opponents: OpponentProfile) -> Profile:
        """Insert player i's action into the others' actions to get a full profile."""
        return opponents[:i] + (action,) + opponents[i:]

    @staticmethod
    def opponents_of(i: int, profile: Profile) -> OpponentProfile:
        """Remove player i's action from a full profile."""
        return profile[:i] + profile[i + 1:]

    # ── Payoffs ─────────────────────────────────────────────────────

    def payoff(self, profile: Sequence[str]) -> tuple[float, ...]:
        """Payoffs for every player when they play `profile`."""
        profile = tuple(profile)
        if profile not in self._cache:
            self._check_profile(profile)
            values = tuple(float(v) for v in self._payoff_fn(profile))
            if len(values) != self.num_players:
                raise ValueError(
                    f"{self.name}: payoff function returned {len(values)} "
                    f"values for {self.num_players} players."
                )
            self._cache[profile] = values
        return self._cache[profile]

    def payoff_for(self, i: int, action: str, opponents: OpponentProfile) -> float:
        """Player i's payoff for playing `action` while the others play `opponents`."""
        return self.payoff(self.build_profile(i, action, opponents))[i]

    def _check_profile(self, profile: Profile) -> None:
        if len(profile) != self.num_players:
            raise ValueError(
                f"{self.name}: profile {profile} has {len(profile)} actions "
                f"for {self.num_players} players."
            )
        for player, action in zip(self.players, profile):
            if not player.has_action(action):
                raise ValueError(f"{self.name}: {player} has no action '{action}'.")

    def __repr__(self) -> str:
        return (
            f"NormalFormGame({self.name!r}, players={self.num_players}, "
            f"profiles={self.num_profiles}, symmetric={self.symmetric})"
        )

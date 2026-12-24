"""Player model shared by every game.

A Player only knows its name and the actions it may choose. How it picks
an action (maximax, maximin, mixed, random ...) lives in
elements/strategies.py, so the same player can be evaluated under every
rule.
"""

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class Player:
    """A participant in a game, identified by name, with a fixed action set."""

    name: str
    actions: tuple[str, ...]

    def __post_init__(self) -> None:
        # Accept any iterable (list, dict keys, ...) but store an immutable tuple.
        object.__setattr__(self, "actions", tuple(self.actions))

        if not self.name or not self.name.strip():
            raise ValueError("Player name must not be empty.")
        if not self.actions:
            raise ValueError(f"{self.name} must have at least one action.")
        if len(set(self.actions)) != len(self.actions):
            raise ValueError(f"{self.name} has duplicate actions: {self.actions}")

    @property
    def num_actions(self) -> int:
        return len(self.actions)

    def has_action(self, action: str) -> bool:
        return action in self.actions

    def __str__(self) -> str:
        return self.name


def make_players(label: str, count: int, actions: Iterable[str]) -> list[Player]:
    """Create `count` numbered players who share the same actions.

    Used by the N-player games, e.g. make_players("Herder", 4, ("Low", "High"))
    returns Herder 1 ... Herder 4.
    """
    if count < 1:
        raise ValueError("count must be at least 1.")
    actions = tuple(actions)
    return [Player(f"{label} {i}", actions) for i in range(1, count + 1)]

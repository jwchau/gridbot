from __future__ import annotations

from gridbot.domain.types import Direction, Position


class Robot:
    """Represents a robot with a mutable position and direction.

    Validation is the Simulator's responsibility — Robot never checks room rules.
    _move_to is intentionally private; only Simulator should call it.

    MVP note: state is mutated in place. For the immutable production upgrade,
    Robot becomes a frozen dataclass and Simulator constructs a new instance on
    each state change (see design doc transition plan).
    """

    def __init__(self, position: Position, direction: Direction) -> None:
        self._position = position
        self._direction = direction

    @property
    def position(self) -> Position:
        return self._position

    @property
    def direction(self) -> Direction:
        return self._direction

    def turn_left(self) -> None:
        self._direction = self._direction.turn_left()

    def turn_right(self) -> None:
        self._direction = self._direction.turn_right()

    def next_position(self) -> Position:
        """Return the cell directly ahead without moving the robot."""
        return self._position + self._direction.delta()

    def _move_to(self, pos: Position) -> None:
        self._position = pos

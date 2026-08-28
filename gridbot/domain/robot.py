from __future__ import annotations

from dataclasses import dataclass

from gridbot.domain.types import Direction, Position


@dataclass(frozen=True)
class Robot:
    """Immutable robot value object — position and direction cannot be changed in place.

    All state-changing methods return a new Robot instance; the original is
    untouched. Simulator is responsible for storing the returned instance.
    Validation is the Simulator's responsibility — Robot never checks room rules.
    """

    position: Position
    direction: Direction

    def turn_left(self) -> "Robot":
        return Robot(self.position, self.direction.turn_left())

    def turn_right(self) -> "Robot":
        return Robot(self.position, self.direction.turn_right())

    def next_position(self) -> Position:
        """Return the cell directly ahead without producing a new Robot."""
        return self.position + self.direction.delta()

    def _move_to(self, pos: Position) -> "Robot":
        return Robot(pos, self.direction)

from __future__ import annotations

from gridbot.domain.exceptions import RoomConfigError
from gridbot.domain.types import Position


class Room:
    """A rectangular grid room with optional obstacles.

    Coordinate origin is top-left: x increases right, y increases downward.
    Obstacles are stored in a set for O(1) membership checks.

    Subclass and override is_passable() to add new cell types (doors, traps,
    teleporters) without changing Simulator.
    """

    def __init__(
        self,
        width: int,
        height: int,
        obstacles: set[Position] | None = None,
    ) -> None:
        if width < 1 or height < 1:
            raise RoomConfigError(
                f"Room dimensions must be at least 1x1, got {width}x{height}"
            )
        self._width = width
        self._height = height
        self._obstacles: set[Position] = set()

        for pos in obstacles or set():
            if not self._bounds_check(pos):
                raise RoomConfigError(
                    f"Obstacle at {pos} is outside room bounds ({width}x{height})"
                )
            self._obstacles.add(pos)

    @property
    def width(self) -> int:
        return self._width

    @property
    def height(self) -> int:
        return self._height

    @property
    def obstacles(self) -> frozenset[Position]:
        return frozenset(self._obstacles)

    def is_in_bounds(self, pos: Position) -> bool:
        return 0 <= pos.x < self._width and 0 <= pos.y < self._height

    def is_obstacle(self, pos: Position) -> bool:
        return pos in self._obstacles

    def is_passable(self, pos: Position) -> bool:
        """Return True if the cell is within bounds and not an obstacle."""
        return self.is_in_bounds(pos) and not self.is_obstacle(pos)

    def add_obstacle(self, pos: Position) -> None:
        if not self._bounds_check(pos):
            raise RoomConfigError(
                f"Cannot add obstacle at {pos}: outside room bounds ({self._width}x{self._height})"
            )
        self._obstacles.add(pos)

    def remove_obstacle(self, pos: Position) -> None:
        if pos not in self._obstacles:
            raise RoomConfigError(f"No obstacle at {pos} to remove")
        self._obstacles.discard(pos)

    def _bounds_check(self, pos: Position) -> bool:
        return 0 <= pos.x < self._width and 0 <= pos.y < self._height

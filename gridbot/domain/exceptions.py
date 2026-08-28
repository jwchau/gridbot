from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from gridbot.domain.types import Position


class GridbotError(Exception):
    """Base for all gridbot errors."""


class RoomConfigError(GridbotError):
    """Raised when room dimensions or obstacle placement is invalid."""


class InvalidPositionError(GridbotError):
    """Raised when a robot is placed on an impassable or out-of-bounds cell."""


class InvalidCommandError(GridbotError):
    """Raised when a command string contains an unrecognised character."""


class MoveBlockedError(GridbotError):
    """Raised when a forward move cannot be completed.

    Attributes:
        attempted_position: The cell the robot tried to enter.
    """

    def __init__(self, message: str, attempted_position: "Position") -> None:
        super().__init__(message)
        self.attempted_position = attempted_position


class BoundaryBlockedError(MoveBlockedError):
    """Forward move would exit the grid boundary."""


class ObstacleBlockedError(MoveBlockedError):
    """Forward move would enter an obstacle cell."""

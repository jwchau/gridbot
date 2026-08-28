from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from gridbot.domain.exceptions import InvalidCommandError


_ROTATION_ORDER = ["NORTH", "EAST", "SOUTH", "WEST"]

_DELTAS: dict[str, tuple[int, int]] = {
    # top-left origin: NORTH moves up (y decreases), SOUTH moves down (y increases)
    "NORTH": (0, -1),
    "EAST": (1, 0),
    "SOUTH": (0, 1),
    "WEST": (-1, 0),
}


class Direction(Enum):
    NORTH = "NORTH"
    EAST = "EAST"
    SOUTH = "SOUTH"
    WEST = "WEST"

    def turn_left(self) -> "Direction":
        idx = _ROTATION_ORDER.index(self.value)
        return Direction(_ROTATION_ORDER[(idx - 1) % 4])

    def turn_right(self) -> "Direction":
        idx = _ROTATION_ORDER.index(self.value)
        return Direction(_ROTATION_ORDER[(idx + 1) % 4])

    def delta(self) -> tuple[int, int]:
        return _DELTAS[self.value]

    @classmethod
    def from_string(cls, s: str) -> "Direction":
        try:
            return cls(s.upper())
        except ValueError:
            raise InvalidCommandError(f"Unknown direction: {s!r}")


@dataclass(frozen=True)
class Position:
    x: int
    y: int

    def __add__(self, delta: tuple[int, int]) -> "Position":
        return Position(self.x + delta[0], self.y + delta[1])


class Command(Enum):
    LEFT = "L"
    RIGHT = "R"
    FORWARD = "F"

    @classmethod
    def from_char(cls, c: str) -> "Command":
        try:
            return cls(c.upper())
        except ValueError:
            raise InvalidCommandError(
                f"Unknown command character: {c!r}. Valid commands: L, R, F"
            )

    @classmethod
    def from_string(cls, s: str) -> list["Command"]:
        if not s:
            raise InvalidCommandError("Command string must not be empty")
        return [cls.from_char(c) for c in s]

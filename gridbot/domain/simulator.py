from __future__ import annotations

from dataclasses import dataclass

from gridbot.domain.exceptions import (
    BoundaryBlockedError,
    InvalidPositionError,
    ObstacleBlockedError,
)
from gridbot.domain.robot import Robot
from gridbot.domain.room import Room
from gridbot.domain.types import Command, Direction, Position


@dataclass(frozen=True)
class RobotState:
    position: Position
    direction: Direction


@dataclass(frozen=True)
class SimulatorState:
    robot: RobotState
    room_width: int
    room_height: int
    obstacles: frozenset[Position]
    command_history: tuple[Command, ...]


class Simulator:
    """Orchestrates a Room and Robot, enforcing all movement rules.

    execute() raises on any blocked move; command_history only contains
    commands that were successfully applied.

    execute_sequence() halts on the first blocked move, leaving all prior
    successful commands in history. This preserves the invariant that
    history == what actually happened.

    Each call to execute() stores a newly constructed Robot — no Robot state
    is mutated in place. Simulator itself remains mutable (see design doc for
    the next step: execute() returning a new Simulator instance).
    """

    def __init__(
        self,
        room: Room,
        start_position: Position,
        start_direction: Direction,
    ) -> None:
        if not room.is_passable(start_position):
            raise InvalidPositionError(
                f"Start position {start_position} is not passable "
                f"(out of bounds or obstacle)"
            )
        self._room = room
        self._robot = Robot(start_position, start_direction)
        self._command_history: list[Command] = []

    def execute(self, command: Command) -> None:
        if command is Command.LEFT:
            self._robot = self._robot.turn_left()
        elif command is Command.RIGHT:
            self._robot = self._robot.turn_right()
        else:
            next_pos = self._robot.next_position()
            if not self._room.is_in_bounds(next_pos):
                raise BoundaryBlockedError(
                    f"Move FORWARD blocked: {next_pos} is outside the room",
                    attempted_position=next_pos,
                )
            if self._room.is_obstacle(next_pos):
                raise ObstacleBlockedError(
                    f"Move FORWARD blocked: {next_pos} is an obstacle",
                    attempted_position=next_pos,
                )
            self._robot = self._robot._move_to(next_pos)

        self._command_history.append(command)

    def execute_sequence(self, commands: list[Command]) -> None:
        """Execute commands in order; halt and re-raise on the first blocked move."""
        for command in commands:
            self.execute(command)

    def execute_string(self, s: str) -> None:
        """Parse s strictly then execute. InvalidCommandError raised before any move."""
        commands = Command.from_string(s)
        self.execute_sequence(commands)

    def get_state(self) -> SimulatorState:
        return SimulatorState(
            robot=RobotState(
                position=self._robot.position,
                direction=self._robot.direction,
            ),
            room_width=self._room.width,
            room_height=self._room.height,
            obstacles=self._room.obstacles,
            command_history=tuple(self._command_history),
        )

    def get_robot_state(self) -> RobotState:
        return RobotState(
            position=self._robot.position,
            direction=self._robot.direction,
        )

    def reset(self, position: Position, direction: Direction) -> None:
        """Reset robot to a new position and direction; clears command history."""
        if not self._room.is_passable(position):
            raise InvalidPositionError(
                f"Reset position {position} is not passable"
            )
        self._robot = Robot(position, direction)
        self._command_history.clear()

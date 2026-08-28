from __future__ import annotations

import cmd

from gridbot.cli.display import render_grid, render_status
from gridbot.domain.exceptions import (
    GridbotError,
    InvalidCommandError,
    MoveBlockedError,
)
from gridbot.domain.simulator import Simulator
from gridbot.domain.types import Command, Direction, Position
from gridbot.domain.room import Room


def _build_default_simulator() -> Simulator:
    room = Room(
        width=8,
        height=6,
        obstacles={
            Position(2, 2),
            Position(3, 2),
            Position(5, 1),
            Position(5, 3),
        },
    )
    return Simulator(room, Position(0, 0), Direction.EAST)


class GridbotRepl(cmd.Cmd):
    intro = (
        "Welcome to gridbot!\n"
        "Type 'help' for commands. Single: L R F  |  Sequence: move LLRFF\n"
    )
    prompt = "> "

    def __init__(self) -> None:
        super().__init__()
        self._sim = _build_default_simulator()
        self._initial_sim_factory = _build_default_simulator

    def preloop(self) -> None:
        self._display()

    def _display(self) -> None:
        state = self._sim.get_state()
        print(render_grid(state))
        print(render_status(state))
        print()

    def _safe_execute(self, command: Command) -> None:
        try:
            self._sim.execute(command)
            self._display()
        except MoveBlockedError as exc:
            print(f"Blocked: {exc}\n")

    def do_L(self, _arg: str) -> None:
        """Turn left."""
        self._safe_execute(Command.LEFT)

    def do_R(self, _arg: str) -> None:
        """Turn right."""
        self._safe_execute(Command.RIGHT)

    def do_F(self, _arg: str) -> None:
        """Move forward one cell."""
        self._safe_execute(Command.FORWARD)

    def do_move(self, arg: str) -> None:
        """Execute a sequence of commands. Usage: move LLRFF"""
        arg = arg.strip()
        if not arg:
            print("Usage: move <commands>  e.g. move LLRFF\n")
            return
        try:
            self._sim.execute_string(arg)
            self._display()
        except InvalidCommandError as exc:
            print(f"Invalid command: {exc}\n")
        except MoveBlockedError as exc:
            print(f"Blocked mid-sequence: {exc}")
            self._display()

    def do_status(self, _arg: str) -> None:
        """Show current grid and robot status."""
        self._display()

    def do_reset(self, _arg: str) -> None:
        """Reset the simulator to its initial state."""
        self._sim = self._initial_sim_factory()
        print("Reset to initial state.")
        self._display()

    def do_help(self, arg: str) -> None:
        if arg:
            super().do_help(arg)
            return
        print(
            "\nCommands:\n"
            "  L              Turn left\n"
            "  R              Turn right\n"
            "  F              Move forward\n"
            "  move <seq>     Execute a sequence, e.g. move LLRFF\n"
            "  status         Show current grid\n"
            "  reset          Reset to initial state\n"
            "  help           Show this message\n"
            "  quit / EOF     Exit\n"
        )

    def do_quit(self, _arg: str) -> bool:  # type: ignore[override]
        """Exit gridbot."""
        print("Goodbye!")
        return True

    def do_EOF(self, _arg: str) -> bool:  # type: ignore[override]
        print()
        return True

    def default(self, line: str) -> None:
        print(
            f"Unknown command: {line!r}. "
            "Type 'help' for available commands.\n"
        )

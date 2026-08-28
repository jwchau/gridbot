from __future__ import annotations

from gridbot.domain.simulator import SimulatorState
from gridbot.domain.types import Direction

_ROBOT_GLYPH: dict[Direction, str] = {
    Direction.NORTH: "^",
    Direction.EAST: ">",
    Direction.SOUTH: "v",
    Direction.WEST: "<",
}


def render_grid(state: SimulatorState) -> str:
    """Return a multi-line ASCII grid string.

    Legend:
      ^  >  v  <  robot facing N/E/S/W
      #        obstacle
      .        empty cell
    """
    grid = [["." for _ in range(state.room_width)] for _ in range(state.room_height)]

    for obs in state.obstacles:
        grid[obs.y][obs.x] = "#"

    rp = state.robot.position
    grid[rp.y][rp.x] = _ROBOT_GLYPH[state.robot.direction]

    inner_width = state.room_width * 2 + 1
    border = "+" + "-" * inner_width + "+"
    rows = ["| " + " ".join(row) + " |" for row in grid]
    return "\n".join([border, *rows, border])


def render_status(state: SimulatorState) -> str:
    rp = state.robot.position
    return (
        f"Position: ({rp.x}, {rp.y}) | "
        f"Facing: {state.robot.direction.value} | "
        f"Commands executed: {len(state.command_history)}"
    )

import pytest

from gridbot.cli.display import render_grid, render_status
from gridbot.domain.simulator import RobotState, SimulatorState
from gridbot.domain.types import Command, Direction, Position


def make_state(
    robot_pos: Position = Position(0, 0),
    direction: Direction = Direction.NORTH,
    width: int = 3,
    height: int = 3,
    obstacles: frozenset[Position] = frozenset(),
    history: tuple[Command, ...] = (),
) -> SimulatorState:
    return SimulatorState(
        robot=RobotState(position=robot_pos, direction=direction),
        room_width=width,
        room_height=height,
        obstacles=obstacles,
        command_history=history,
    )


class TestRenderGrid:
    def test_robot_north_glyph(self):
        state = make_state(direction=Direction.NORTH)
        grid = render_grid(state)
        assert "^" in grid

    def test_robot_east_glyph(self):
        state = make_state(direction=Direction.EAST)
        assert ">" in render_grid(state)

    def test_robot_south_glyph(self):
        state = make_state(direction=Direction.SOUTH)
        assert "v" in render_grid(state)

    def test_robot_west_glyph(self):
        state = make_state(direction=Direction.WEST)
        assert "<" in render_grid(state)

    def test_obstacle_glyph(self):
        state = make_state(obstacles=frozenset({Position(1, 1)}))
        assert "#" in render_grid(state)

    def test_border_present(self):
        state = make_state()
        grid = render_grid(state)
        assert grid.startswith("+")
        assert grid.endswith("+")

    def test_grid_row_count(self):
        state = make_state(width=4, height=3)
        lines = render_grid(state).splitlines()
        # height rows + 2 border lines
        assert len(lines) == 3 + 2

    def test_robot_position_in_correct_row(self):
        # Robot at (0,1) — second row (y=1)
        state = make_state(robot_pos=Position(0, 1), direction=Direction.EAST, height=3)
        lines = render_grid(state).splitlines()
        # lines[0] = top border, lines[1] = row y=0, lines[2] = row y=1
        assert ">" in lines[2]
        assert ">" not in lines[1]


class TestRenderStatus:
    def test_contains_position(self):
        state = make_state(robot_pos=Position(2, 3))
        assert "(2, 3)" in render_status(state)

    def test_contains_direction(self):
        state = make_state(direction=Direction.SOUTH)
        assert "SOUTH" in render_status(state)

    def test_contains_command_count(self):
        state = make_state(history=(Command.LEFT, Command.FORWARD))
        assert "2" in render_status(state)

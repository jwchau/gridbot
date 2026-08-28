import pytest

from gridbot.domain.exceptions import (
    BoundaryBlockedError,
    InvalidCommandError,
    InvalidPositionError,
    MoveBlockedError,
    ObstacleBlockedError,
    RoomConfigError,
)
from gridbot.domain.room import Room
from gridbot.domain.simulator import Simulator
from gridbot.domain.types import Command, Direction, Position


@pytest.fixture
def room():
    return Room(5, 5, obstacles={Position(2, 2), Position(3, 1)})


@pytest.fixture
def sim(room):
    return Simulator(room, Position(0, 0), Direction.EAST)


class TestInit:
    def test_valid_init(self, room):
        s = Simulator(room, Position(1, 1), Direction.NORTH)
        state = s.get_robot_state()
        assert state.position == Position(1, 1)
        assert state.direction == Direction.NORTH

    def test_init_on_obstacle_raises(self, room):
        with pytest.raises(InvalidPositionError):
            Simulator(room, Position(2, 2), Direction.NORTH)

    def test_init_out_of_bounds_raises(self, room):
        with pytest.raises(InvalidPositionError):
            Simulator(room, Position(10, 10), Direction.NORTH)

    def test_history_starts_empty(self, sim):
        assert sim.get_state().command_history == ()


class TestExecuteTurn:
    def test_left_turn(self, sim):
        sim.execute(Command.LEFT)
        assert sim.get_robot_state().direction == Direction.NORTH

    def test_right_turn(self, sim):
        sim.execute(Command.RIGHT)
        assert sim.get_robot_state().direction == Direction.SOUTH

    def test_turn_recorded_in_history(self, sim):
        sim.execute(Command.LEFT)
        assert Command.LEFT in sim.get_state().command_history

    def test_turn_does_not_change_position(self, sim):
        sim.execute(Command.LEFT)
        assert sim.get_robot_state().position == Position(0, 0)


class TestExecuteForward:
    def test_forward_moves_robot(self, sim):
        sim.execute(Command.FORWARD)
        assert sim.get_robot_state().position == Position(1, 0)

    def test_forward_recorded_in_history(self, sim):
        sim.execute(Command.FORWARD)
        assert Command.FORWARD in sim.get_state().command_history

    def test_forward_into_boundary_raises_boundary_error(self, room):
        s = Simulator(room, Position(0, 0), Direction.WEST)
        with pytest.raises(BoundaryBlockedError) as exc_info:
            s.execute(Command.FORWARD)
        assert exc_info.value.attempted_position == Position(-1, 0)

    def test_forward_into_obstacle_raises_obstacle_error(self, room):
        s = Simulator(room, Position(1, 2), Direction.EAST)
        with pytest.raises(ObstacleBlockedError) as exc_info:
            s.execute(Command.FORWARD)
        assert exc_info.value.attempted_position == Position(2, 2)

    def test_blocked_move_not_recorded_in_history(self, room):
        s = Simulator(room, Position(0, 0), Direction.WEST)
        with pytest.raises(MoveBlockedError):
            s.execute(Command.FORWARD)
        assert Command.FORWARD not in s.get_state().command_history

    def test_blocked_move_does_not_change_position(self, room):
        s = Simulator(room, Position(0, 0), Direction.WEST)
        with pytest.raises(MoveBlockedError):
            s.execute(Command.FORWARD)
        assert s.get_robot_state().position == Position(0, 0)

    def test_boundary_error_is_move_blocked_error(self, room):
        s = Simulator(room, Position(0, 0), Direction.NORTH)
        with pytest.raises(MoveBlockedError):
            s.execute(Command.FORWARD)

    def test_obstacle_error_is_move_blocked_error(self, room):
        s = Simulator(room, Position(1, 2), Direction.EAST)
        with pytest.raises(MoveBlockedError):
            s.execute(Command.FORWARD)


class TestExecuteSequence:
    def test_sequence_applies_all_commands(self, sim):
        sim.execute_sequence([Command.FORWARD, Command.FORWARD])
        assert sim.get_robot_state().position == Position(2, 0)

    def test_sequence_halts_on_first_blocked(self, room):
        s = Simulator(room, Position(0, 0), Direction.WEST)
        with pytest.raises(MoveBlockedError):
            s.execute_sequence([Command.FORWARD, Command.LEFT])
        # LEFT was never reached
        assert s.get_robot_state().direction == Direction.WEST

    def test_history_contains_only_applied_commands(self, room):
        s = Simulator(room, Position(0, 0), Direction.EAST)
        s.execute_sequence([Command.FORWARD, Command.RIGHT])
        history = s.get_state().command_history
        assert Command.FORWARD in history
        assert Command.RIGHT in history

    def test_one_x_room_all_forward_blocked(self):
        r = Room(1, 1)
        s = Simulator(r, Position(0, 0), Direction.NORTH)
        with pytest.raises(MoveBlockedError):
            s.execute(Command.FORWARD)


class TestExecuteString:
    def test_valid_string_executes(self, sim):
        sim.execute_string("FF")
        assert sim.get_robot_state().position == Position(2, 0)

    def test_lowercase_accepted(self, sim):
        sim.execute_string("ff")
        assert sim.get_robot_state().position == Position(2, 0)

    def test_invalid_char_raises_before_any_execution(self, sim):
        with pytest.raises(InvalidCommandError):
            sim.execute_string("FXF")
        # No commands should have been applied
        assert sim.get_state().command_history == ()

    def test_empty_string_raises(self, sim):
        with pytest.raises(InvalidCommandError):
            sim.execute_string("")

    def test_spaces_raise(self, sim):
        with pytest.raises(InvalidCommandError):
            sim.execute_string("F F")


class TestGetState:
    def test_state_is_snapshot(self, sim):
        state_before = sim.get_state()
        sim.execute(Command.FORWARD)
        state_after = sim.get_state()
        # Original snapshot unchanged
        assert state_before.robot.position == Position(0, 0)
        assert state_after.robot.position == Position(1, 0)

    def test_state_command_history_is_tuple(self, sim):
        sim.execute(Command.LEFT)
        assert isinstance(sim.get_state().command_history, tuple)

    def test_state_obstacles_is_frozenset(self, sim):
        assert isinstance(sim.get_state().obstacles, frozenset)


class TestReset:
    def test_reset_updates_position_and_direction(self, sim):
        sim.execute(Command.FORWARD)
        sim.reset(Position(3, 3), Direction.SOUTH)
        state = sim.get_robot_state()
        assert state.position == Position(3, 3)
        assert state.direction == Direction.SOUTH

    def test_reset_clears_history(self, sim):
        sim.execute(Command.FORWARD)
        sim.reset(Position(0, 0), Direction.EAST)
        assert sim.get_state().command_history == ()

    def test_reset_to_obstacle_raises(self, room):
        s = Simulator(room, Position(0, 0), Direction.EAST)
        with pytest.raises(InvalidPositionError):
            s.reset(Position(2, 2), Direction.NORTH)

    def test_reset_to_out_of_bounds_raises(self, room):
        s = Simulator(room, Position(0, 0), Direction.EAST)
        with pytest.raises(InvalidPositionError):
            s.reset(Position(99, 99), Direction.NORTH)


class TestImmutableRobot:
    def test_execute_left_constructs_new_robot(self, sim):
        robot_before = sim._robot
        sim.execute(Command.LEFT)
        assert sim._robot is not robot_before

    def test_execute_right_constructs_new_robot(self, sim):
        robot_before = sim._robot
        sim.execute(Command.RIGHT)
        assert sim._robot is not robot_before

    def test_execute_forward_constructs_new_robot(self, sim):
        robot_before = sim._robot
        sim.execute(Command.FORWARD)
        assert sim._robot is not robot_before


class TestStartPositionNotSurrounded:
    def test_surrounded_by_four_obstacles_raises(self):
        r = Room(5, 5, obstacles={
            Position(2, 1), Position(2, 3),
            Position(1, 2), Position(3, 2),
        })
        with pytest.raises(InvalidPositionError):
            Simulator(r, Position(2, 2), Direction.NORTH)

    def test_three_obstacles_one_open_neighbor_is_valid(self):
        r = Room(5, 5, obstacles={
            Position(2, 1), Position(2, 3), Position(1, 2),
            # (3, 2) is open
        })
        Simulator(r, Position(2, 2), Direction.NORTH)  # must not raise

    def test_corner_both_in_bounds_neighbors_obstacles_raises(self):
        r = Room(5, 5, obstacles={Position(1, 0), Position(0, 1)})
        with pytest.raises(InvalidPositionError):
            Simulator(r, Position(0, 0), Direction.NORTH)

    def test_corner_one_open_in_bounds_neighbor_is_valid(self):
        r = Room(5, 5, obstacles={Position(1, 0)})
        Simulator(r, Position(0, 0), Direction.NORTH)  # must not raise

    def test_one_by_one_room_is_valid(self):
        # No in-bounds neighbors at all — not "surrounded by obstacles"
        r = Room(1, 1)
        Simulator(r, Position(0, 0), Direction.NORTH)  # must not raise

    def test_reset_to_surrounded_position_raises(self, sim):
        r = Room(5, 5, obstacles={
            Position(2, 1), Position(2, 3),
            Position(1, 2), Position(3, 2),
        })
        s = Simulator(r, Position(0, 0), Direction.EAST)
        with pytest.raises(InvalidPositionError):
            s.reset(Position(2, 2), Direction.NORTH)


class TestSimulatorAddObstacle:
    def test_add_obstacle_at_robot_position_raises(self, sim):
        with pytest.raises(RoomConfigError):
            sim.add_obstacle(Position(0, 0))

    def test_add_obstacle_that_would_surround_robot_raises(self):
        r = Room(5, 5, obstacles={
            Position(2, 1), Position(1, 2), Position(2, 3),
            # (3, 2) east is the last open neighbor
        })
        s = Simulator(r, Position(2, 2), Direction.NORTH)
        with pytest.raises(RoomConfigError):
            s.add_obstacle(Position(3, 2))

    def test_rejected_obstacle_not_persisted_in_room(self):
        r = Room(5, 5, obstacles={
            Position(2, 1), Position(1, 2), Position(2, 3),
        })
        s = Simulator(r, Position(2, 2), Direction.NORTH)
        with pytest.raises(RoomConfigError):
            s.add_obstacle(Position(3, 2))
        assert not r.is_obstacle(Position(3, 2))

    def test_add_valid_obstacle_far_from_robot_succeeds(self, sim):
        sim.add_obstacle(Position(4, 4))
        assert sim._room.is_obstacle(Position(4, 4))

    def test_add_valid_neighbor_obstacle_with_other_open_neighbors_succeeds(self):
        r = Room(5, 5)
        s = Simulator(r, Position(2, 2), Direction.NORTH)
        # Adding one neighbor still leaves 3 open — valid
        s.add_obstacle(Position(2, 1))
        assert r.is_obstacle(Position(2, 1))

    def test_add_obstacle_out_of_bounds_raises(self, sim):
        with pytest.raises(RoomConfigError):
            sim.add_obstacle(Position(99, 99))

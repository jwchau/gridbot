import pytest

from gridbot.domain.robot import Robot
from gridbot.domain.types import Direction, Position


@pytest.fixture
def robot():
    return Robot(Position(2, 2), Direction.NORTH)


class TestTurns:
    def test_turn_left_updates_direction(self, robot):
        new_robot = robot.turn_left()
        assert new_robot.direction == Direction.WEST

    def test_turn_right_updates_direction(self, robot):
        new_robot = robot.turn_right()
        assert new_robot.direction == Direction.EAST

    def test_four_left_turns_returns_to_start(self, robot):
        r = robot
        for _ in range(4):
            r = r.turn_left()
        assert r.direction == Direction.NORTH

    def test_four_right_turns_returns_to_start(self, robot):
        r = robot
        for _ in range(4):
            r = r.turn_right()
        assert r.direction == Direction.NORTH

    def test_turn_preserves_position(self, robot):
        new_robot = robot.turn_left()
        assert new_robot.position == Position(2, 2)


class TestNextPosition:
    @pytest.mark.parametrize("direction,expected", [
        (Direction.NORTH, Position(2, 1)),
        (Direction.EAST,  Position(3, 2)),
        (Direction.SOUTH, Position(2, 3)),
        (Direction.WEST,  Position(1, 2)),
    ])
    def test_next_position_all_directions(self, direction, expected):
        robot = Robot(Position(2, 2), direction)
        assert robot.next_position() == expected

    def test_next_position_does_not_move_robot(self, robot):
        robot.next_position()
        assert robot.position == Position(2, 2)


class TestMoveTo:
    def test_move_to_updates_position(self, robot):
        new_robot = robot._move_to(Position(5, 5))
        assert new_robot.position == Position(5, 5)

    def test_direction_preserved_after_move(self, robot):
        new_robot = robot._move_to(Position(1, 1))
        assert new_robot.direction == Direction.NORTH


class TestImmutability:
    def test_position_is_read_only(self, robot):
        with pytest.raises(AttributeError):
            robot.position = Position(0, 0)  # type: ignore[misc]

    def test_direction_is_read_only(self, robot):
        with pytest.raises(AttributeError):
            robot.direction = Direction.EAST  # type: ignore[misc]

    def test_turn_left_returns_new_robot(self, robot):
        new_robot = robot.turn_left()
        assert isinstance(new_robot, Robot)
        assert new_robot is not robot
        assert new_robot.direction == Direction.WEST

    def test_turn_right_returns_new_robot(self, robot):
        new_robot = robot.turn_right()
        assert isinstance(new_robot, Robot)
        assert new_robot is not robot
        assert new_robot.direction == Direction.EAST

    def test_move_to_returns_new_robot(self, robot):
        new_robot = robot._move_to(Position(1, 1))
        assert isinstance(new_robot, Robot)
        assert new_robot is not robot
        assert new_robot.position == Position(1, 1)

    def test_original_direction_unchanged_after_turn_left(self, robot):
        robot.turn_left()
        assert robot.direction == Direction.NORTH

    def test_original_direction_unchanged_after_turn_right(self, robot):
        robot.turn_right()
        assert robot.direction == Direction.NORTH

    def test_original_position_unchanged_after_move_to(self, robot):
        robot._move_to(Position(5, 5))
        assert robot.position == Position(2, 2)

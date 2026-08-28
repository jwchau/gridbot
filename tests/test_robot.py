import pytest

from gridbot.domain.robot import Robot
from gridbot.domain.types import Direction, Position


@pytest.fixture
def robot():
    return Robot(Position(2, 2), Direction.NORTH)


class TestTurns:
    def test_turn_left_updates_direction(self, robot):
        robot.turn_left()
        assert robot.direction == Direction.WEST

    def test_turn_right_updates_direction(self, robot):
        robot.turn_right()
        assert robot.direction == Direction.EAST

    def test_four_left_turns_returns_to_start(self, robot):
        for _ in range(4):
            robot.turn_left()
        assert robot.direction == Direction.NORTH

    def test_four_right_turns_returns_to_start(self, robot):
        for _ in range(4):
            robot.turn_right()
        assert robot.direction == Direction.NORTH

    def test_turn_does_not_change_position(self, robot):
        robot.turn_left()
        assert robot.position == Position(2, 2)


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
        robot._move_to(Position(5, 5))
        assert robot.position == Position(5, 5)

    def test_direction_unchanged_after_move(self, robot):
        robot._move_to(Position(1, 1))
        assert robot.direction == Direction.NORTH

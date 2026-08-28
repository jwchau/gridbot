import pytest

from gridbot.domain.exceptions import InvalidCommandError
from gridbot.domain.types import Direction


class TestTurnLeft:
    def test_north_to_west(self):
        assert Direction.NORTH.turn_left() == Direction.WEST

    def test_west_to_south(self):
        assert Direction.WEST.turn_left() == Direction.SOUTH

    def test_south_to_east(self):
        assert Direction.SOUTH.turn_left() == Direction.EAST

    def test_east_to_north(self):
        assert Direction.EAST.turn_left() == Direction.NORTH

    def test_full_rotation_returns_to_start(self):
        d = Direction.NORTH
        for _ in range(4):
            d = d.turn_left()
        assert d == Direction.NORTH


class TestTurnRight:
    def test_north_to_east(self):
        assert Direction.NORTH.turn_right() == Direction.EAST

    def test_east_to_south(self):
        assert Direction.EAST.turn_right() == Direction.SOUTH

    def test_south_to_west(self):
        assert Direction.SOUTH.turn_right() == Direction.WEST

    def test_west_to_north(self):
        assert Direction.WEST.turn_right() == Direction.NORTH

    def test_full_rotation_returns_to_start(self):
        d = Direction.EAST
        for _ in range(4):
            d = d.turn_right()
        assert d == Direction.EAST


class TestDelta:
    def test_north_decreases_y(self):
        assert Direction.NORTH.delta() == (0, -1)

    def test_east_increases_x(self):
        assert Direction.EAST.delta() == (1, 0)

    def test_south_increases_y(self):
        assert Direction.SOUTH.delta() == (0, 1)

    def test_west_decreases_x(self):
        assert Direction.WEST.delta() == (-1, 0)


class TestFromString:
    @pytest.mark.parametrize("s,expected", [
        ("NORTH", Direction.NORTH),
        ("north", Direction.NORTH),
        ("East", Direction.EAST),
        ("SOUTH", Direction.SOUTH),
        ("west", Direction.WEST),
    ])
    def test_valid(self, s, expected):
        assert Direction.from_string(s) == expected

    @pytest.mark.parametrize("s", ["UP", "DOWN", "N", "NE", "", "123"])
    def test_invalid_raises(self, s):
        with pytest.raises(InvalidCommandError):
            Direction.from_string(s)

import pytest

from gridbot.domain.exceptions import RoomConfigError
from gridbot.domain.room import Room
from gridbot.domain.types import Position


@pytest.fixture
def room():
    return Room(5, 4, obstacles={Position(2, 1), Position(3, 3)})


class TestRoomInit:
    def test_valid_room_no_obstacles(self):
        r = Room(3, 3)
        assert r.width == 3
        assert r.height == 3
        assert r.obstacles == frozenset()

    def test_valid_room_with_obstacles(self):
        r = Room(5, 5, obstacles={Position(1, 1)})
        assert Position(1, 1) in r.obstacles

    def test_obstacles_are_internal_copy(self):
        obs = {Position(0, 0)}
        r = Room(3, 3, obstacles=obs)
        obs.add(Position(1, 1))
        assert Position(1, 1) not in r.obstacles

    def test_zero_width_raises(self):
        with pytest.raises(RoomConfigError):
            Room(0, 5)

    def test_zero_height_raises(self):
        with pytest.raises(RoomConfigError):
            Room(5, 0)

    def test_negative_dimensions_raise(self):
        with pytest.raises(RoomConfigError):
            Room(-1, -1)

    def test_obstacle_outside_bounds_raises(self):
        with pytest.raises(RoomConfigError):
            Room(3, 3, obstacles={Position(5, 5)})

    def test_obstacle_on_boundary_corner_valid(self):
        r = Room(3, 3, obstacles={Position(2, 2)})
        assert Position(2, 2) in r.obstacles


class TestIsInBounds:
    def test_origin_in_bounds(self, room):
        assert room.is_in_bounds(Position(0, 0))

    def test_far_corner_in_bounds(self, room):
        assert room.is_in_bounds(Position(4, 3))

    def test_negative_x_out_of_bounds(self, room):
        assert not room.is_in_bounds(Position(-1, 0))

    def test_negative_y_out_of_bounds(self, room):
        assert not room.is_in_bounds(Position(0, -1))

    def test_x_equal_width_out_of_bounds(self, room):
        assert not room.is_in_bounds(Position(5, 0))

    def test_y_equal_height_out_of_bounds(self, room):
        assert not room.is_in_bounds(Position(0, 4))


class TestIsObstacle:
    def test_known_obstacle(self, room):
        assert room.is_obstacle(Position(2, 1))

    def test_empty_cell(self, room):
        assert not room.is_obstacle(Position(0, 0))


class TestIsPassable:
    def test_empty_in_bounds_is_passable(self, room):
        assert room.is_passable(Position(0, 0))

    def test_obstacle_is_not_passable(self, room):
        assert not room.is_passable(Position(2, 1))

    def test_out_of_bounds_is_not_passable(self, room):
        assert not room.is_passable(Position(10, 10))


class TestAddRemoveObstacle:
    def test_add_obstacle(self):
        r = Room(3, 3)
        r.add_obstacle(Position(1, 1))
        assert r.is_obstacle(Position(1, 1))

    def test_add_obstacle_out_of_bounds_raises(self):
        r = Room(3, 3)
        with pytest.raises(RoomConfigError):
            r.add_obstacle(Position(5, 5))

    def test_remove_obstacle(self):
        r = Room(3, 3, obstacles={Position(1, 1)})
        r.remove_obstacle(Position(1, 1))
        assert not r.is_obstacle(Position(1, 1))

    def test_remove_nonexistent_obstacle_raises(self):
        r = Room(3, 3)
        with pytest.raises(RoomConfigError):
            r.remove_obstacle(Position(1, 1))

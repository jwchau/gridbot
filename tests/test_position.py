from gridbot.domain.types import Position


class TestPositionAdd:
    def test_add_positive_delta(self):
        assert Position(1, 2) + (3, 4) == Position(4, 6)

    def test_add_zero_delta(self):
        assert Position(5, 5) + (0, 0) == Position(5, 5)

    def test_add_negative_delta(self):
        assert Position(3, 3) + (-1, -2) == Position(2, 1)

    def test_returns_new_instance(self):
        p = Position(1, 1)
        result = p + (1, 0)
        assert result is not p


class TestPositionEquality:
    def test_equal(self):
        assert Position(2, 3) == Position(2, 3)

    def test_not_equal_x(self):
        assert Position(1, 3) != Position(2, 3)

    def test_not_equal_y(self):
        assert Position(2, 3) != Position(2, 4)


class TestPositionHashable:
    def test_can_be_added_to_set(self):
        s: set[Position] = {Position(0, 0), Position(1, 1)}
        assert len(s) == 2

    def test_deduplicates_in_set(self):
        s: set[Position] = {Position(1, 1), Position(1, 1)}
        assert len(s) == 1

    def test_membership_check(self):
        s: set[Position] = {Position(3, 4)}
        assert Position(3, 4) in s
        assert Position(3, 5) not in s

import unittest
from contextlib import contextmanager

from app.game import PokerTable
from app.redis_state import RedisTableState


class FakeRedis:
    def __init__(self):
        self.values = {}

    @contextmanager
    def lock(self, key, timeout, blocking_timeout):
        yield

    def get(self, key):
        return self.values.get(key)

    def set(self, key, value):
        self.values[key] = value


class FakeSocketIO:
    def emit(self, *args, **kwargs):
        pass


class RedisTableStateTests(unittest.TestCase):
    def test_state_is_restored_and_saved_across_table_instances(self):
        store = RedisTableState(FakeRedis())
        first_table = PokerTable(FakeSocketIO())
        first_table.add_player("player-1", "Player 1")
        first_table.pot = 25

        with store.synchronized(first_table):
            pass

        second_table = PokerTable(FakeSocketIO())
        with store.synchronized(second_table):
            self.assertEqual(second_table.players["player-1"]["name"], "Player 1")
            self.assertEqual(second_table.pot, 25)
            second_table.pot = 50

        third_table = PokerTable(FakeSocketIO())
        with store.synchronized(third_table):
            self.assertEqual(third_table.pot, 50)


if __name__ == "__main__":
    unittest.main()

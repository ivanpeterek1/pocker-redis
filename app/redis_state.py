import json
from contextlib import contextmanager


class RedisTableState:
    STATE_KEY = "poker-table:state"
    LOCK_KEY = "poker-table:state:lock"
    STATE_FIELDS = (
        "players",
        "deck",
        "community",
        "pot",
        "current_bet",
        "dealer_index",
        "turn_index",
        "turn_order",
        "stage",
        "stage_index",
        "game_started",
        "last_message",
    )

    def __init__(self, client):
        self.client = client

    @contextmanager
    def synchronized(self, table):
        with self.client.lock(self.LOCK_KEY, timeout=60, blocking_timeout=10):
            saved_state = self.client.get(self.STATE_KEY)
            if saved_state is not None:
                state = json.loads(saved_state)
                for field in self.STATE_FIELDS:
                    setattr(table, field, state[field])

            yield

            state = {field: getattr(table, field) for field in self.STATE_FIELDS}
            self.client.set(self.STATE_KEY, json.dumps(state))

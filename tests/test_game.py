import unittest

from app.game import PokerTable


class FakeSocketIO:
    def __init__(self):
        self.events = []

    def emit(self, *args, **kwargs):
        self.events.append((args, kwargs))


class PokerTableActionTests(unittest.TestCase):
    def setUp(self):
        self.table = PokerTable(FakeSocketIO())
        self.table.add_player("player-1", "Player 1")
        self.table.add_player("player-2", "Player 2")
        self.table.game_started = True
        self.table.stage = "flop"
        self.table.turn_order = ["player-1", "player-2"]
        self.table.turn_index = 0
        self.table.current_bet = 100

    def test_check_with_unmatched_bet_calls_and_updates_pot(self):
        self.table.process_action("player-1", "check")

        player = self.table.players["player-1"]
        self.assertEqual(player["chips"], 900)
        self.assertEqual(player["bet"], 100)
        self.assertEqual(self.table.pot, 100)
        self.assertEqual(self.table.last_message, "Player 1 called 100.")

    def test_check_calls_only_remaining_amount(self):
        player = self.table.players["player-1"]
        player["bet"] = 40
        player["chips"] = 960
        self.table.pot = 40

        self.table.process_action("player-1", "check")

        self.assertEqual(player["chips"], 900)
        self.assertEqual(player["bet"], 100)
        self.assertEqual(self.table.pot, 100)

    def test_short_stack_call_marks_player_all_in(self):
        player = self.table.players["player-1"]
        player["chips"] = 30

        self.table.process_action("player-1", "check")

        self.assertEqual(player["chips"], 0)
        self.assertEqual(player["bet"], 30)
        self.assertTrue(player["all_in"])
        self.assertEqual(self.table.pot, 30)

    def test_game_cannot_start_with_one_player(self):
        table = PokerTable(FakeSocketIO())
        table.add_player("player-1", "Player 1")

        self.assertFalse(table.start_game())
        self.assertFalse(table.game_started)
        self.assertIn("At least 2 players", table.last_message)

    def test_game_cannot_be_restarted_mid_hand(self):
        self.assertFalse(self.table.start_game())
        self.assertTrue(self.table.game_started)
        self.assertEqual(self.table.stage, "flop")

    def test_disconnect_removes_current_player_and_prompts_next(self):
        self.table.add_player("player-3", "Player 3")
        self.table.turn_order = ["player-1", "player-2", "player-3"]
        self.table.turn_index = 1

        self.table.remove_player("player-2")

        self.assertEqual(self.table.turn_order, ["player-1", "player-3"])
        self.assertEqual(self.table.turn_index, 1)
        self.assertTrue(
            any(
                args[0] == "request_action" and kwargs.get("room") == "player-3"
                for args, kwargs in self.table.socketio.events
            )
        )

    def test_new_player_reuses_a_free_seat(self):
        self.table.add_player("player-3", "Player 3")
        self.table.game_started = False
        self.table.remove_player("player-2")

        self.assertTrue(self.table.add_player("player-4", "Player 4"))
        self.assertEqual(self.table.players["player-4"]["seat"], 1)


if __name__ == "__main__":
    unittest.main()

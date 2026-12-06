from contextlib import nullcontext
from functools import wraps

from flask import request
from flask_socketio import emit, join_room


def register_socket_handlers(socketio, table, state_store=None):
    def synchronized(handler):
        @wraps(handler)
        def wrapper(*args, **kwargs):
            context = (
                state_store.synchronized(table) if state_store else nullcontext()
            )
            with context:
                return handler(*args, **kwargs)

        return wrapper

    @socketio.on("connect")
    @synchronized
    def on_connect():
        emit("table_state", table.get_public_state(request.sid))

    @socketio.on("disconnect")
    @synchronized
    def on_disconnect():
        table.remove_player(request.sid)
        table.broadcast_state()

    @socketio.on("join_game")
    @synchronized
    def on_join_game(data):
        if table.game_started:
            table.last_message = "Cannot join while a hand is in progress."
            emit("table_state", table.get_public_state(request.sid))
            return
        if not isinstance(data, dict) or not isinstance(data.get("name", "Player"), str):
            table.last_message = "Invalid player name."
            emit("table_state", table.get_public_state(request.sid))
            return
        name = data.get("name", "Player").strip()[:12] or "Player"
        if not table.add_player(request.sid, name):
            emit("table_state", {"last_message": "Table is full."})
            return
        join_room(request.sid)
        table.last_message = f"{name} joined the table."
        table.broadcast_state()

    @socketio.on("start_game")
    @synchronized
    def on_start_game():
        if request.sid not in table.players:
            return
        if table.start_game():
            table.broadcast_state()
        else:
            emit("table_state", table.get_public_state(request.sid))

    @socketio.on("player_action")
    @synchronized
    def on_player_action(data):
        if not isinstance(data, dict):
            table.last_message = "Invalid action."
            table.broadcast_state()
            return
        action = data.get("action", "check")
        if not isinstance(action, str):
            table.last_message = "Invalid action."
            table.broadcast_state()
            return
        raw_amount = data.get("amount", 0) or 0
        if isinstance(raw_amount, bool) or not isinstance(raw_amount, (int, float)):
            table.last_message = "Invalid bet amount."
            table.broadcast_state()
            return
        if isinstance(raw_amount, float) and not raw_amount.is_integer():
            table.last_message = "Bet amount must be a whole number."
            table.broadcast_state()
            return
        amount = int(raw_amount)
        table.process_action(request.sid, action, amount)
        table.broadcast_state()

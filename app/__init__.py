import os
import secrets

from flask import Flask, render_template
from flask_socketio import SocketIO
from redis import Redis

from .game import PokerTable
from .redis_state import RedisTableState
from .socket_handlers import register_socket_handlers

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

redis_url = os.environ.get("REDIS_URL")
redis_client = None
state_store = None
if redis_url:
    redis_client = Redis.from_url(
        redis_url,
        decode_responses=True,
        socket_connect_timeout=5,
        socket_timeout=5,
    )
    redis_client.ping()
    state_store = RedisTableState(redis_client)

socketio = SocketIO(app, message_queue=redis_url or None)
table = PokerTable(socketio)

register_socket_handlers(socketio, table, state_store)


@app.route("/")
def index():
    return render_template("index.html")

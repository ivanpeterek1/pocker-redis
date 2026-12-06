import os

from app import app, socketio


if __name__ == "__main__":
    hosts = os.environ.get("HOST", "127.0.0.1")
    ports = int(os.environ.get("PORT", "5000"))
    socketio.run(app, host=hosts, port=ports, allow_unsafe_werkzeug=True)

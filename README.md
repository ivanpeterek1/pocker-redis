# Poker Table

A small browser-based poker table built with Flask and Flask-SocketIO. It is a
local multiplayer prototype, not a production-ready or real-money poker
service.

## Requirements

- Python 3.10 or newer
- pip

## Run on Windows

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Open <http://127.0.0.1:5000> in your browser. Open the same address in another
browser window to join from another player. The server binds to localhost by
default and does not enable Flask's development debugger.

## Run with Docker

Start the application and Redis from the project directory:

```powershell
docker compose up --build
```

Then open <http://127.0.0.1:5000>. The game state and Socket.IO messages are
shared through Redis. Redis data is stored in the `redis_data` Docker volume.
To stop the services, run `docker compose down`; the data volume is preserved.

## Run the published image from GitHub

The GitHub Actions workflow publishes the image to GitHub Container Registry
after a push to the repository's default branch. Before the first pull, make
the package public in the repository's GitHub Packages settings. Replace
`<owner>` and `<repository>` with the GitHub account or organization and the
repository name. Then run these two commands:

```sh
docker pull ghcr.io/<owner>/<repository>:latest
docker run -d --name poker-table --restart unless-stopped -p 5000:5000 ghcr.io/<owner>/<repository>:latest
```

Open <http://127.0.0.1:5000> in a browser. The image is not available until the
workflow has completed successfully at least once.

## Run with Kubernetes

The Kubernetes manifests in `k8s/` were generated from `compose.yaml` with
Kompose, with Redis resources added for this deployment. Build the image and
make it available to your Kubernetes cluster (for example, Docker Desktop
Kubernetes can use a locally built image), then apply the manifests:

```sh
docker build -t poker-table:latest .
kubectl apply -f k8s/
kubectl port-forward service/poker-table 5000:5000
```

Open <http://127.0.0.1:5000>. For clusters that cannot access the local Docker
image, push it to a registry the cluster can access and update the image in
`k8s/poker-table-deployment.yaml`.

## Run on macOS or Linux

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

## Tests

Run the game logic tests with:

```sh
python -m unittest discover -s tests
```

## Notes

- Set the `SECRET_KEY` environment variable to a persistent, private value when
  deploying. If it is not set, a random key is generated at startup.
- Set `REDIS_URL` to enable shared table state and Socket.IO messaging through
  Redis. It is configured automatically by Docker Compose and the Kubernetes
  manifests. Without it, the app runs locally with in-memory state.
- This project has no license yet. Choose and add a license before publishing
  if you want to grant others permission to reuse or modify it.

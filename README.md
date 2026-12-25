# MATURE

**M**oney **A**uditing **T**ransaction **U**nderstanding **R**untime **E**ngine

MATURE uses a hybrid setup: the FastAPI backend and `pnpm` frontend run in Docker, while LLM inference runs natively on macOS (`llm_server.py`) so `mlx-lm` keeps Apple Silicon Metal GPU acceleration without bundling MLX into Linux containers.

## Architecture

| Component         | Runs On              | Port   | Details                                                                     |
| :---------------- | :------------------- | :----- | :-------------------------------------------------------------------------- |
| `llm_server.py`   | Native macOS (Metal) | `8001` | Local MLX + `outlines` inference (`mlx-community/Qwen3-8B-4bit-DWQ-053125`) |
| `mature-backend`  | Docker               | `8000` | FastAPI + SQLModel API (`src/main.py`)                                      |
| `mature-frontend` | Docker               | `5173` | Vite dev server via `pnpm`                                                  |
| SQLite Database   | Host volume mount    | —      | `backend/data/database.db` mounted to `/app/data/database.db`               |

No environment variables are required:

- `backend/src/llm.py` detects Docker via `/.dockerenv` and automatically routes extraction requests to `http://host.docker.internal:8001` (inside Docker) or `http://127.0.0.1:8001` (locally).
- `backend/src/schema.py` resolves the SQLite path relative to the project (`backend/data/database.db` locally, `/app/data/database.db` in Docker).

## How to Run

### 1. Start the Native Inference Worker (Required)

Run from the **`backend`** folder (keep this terminal open):

```bash
uv run --extra ml uvicorn llm_server:app --host 127.0.0.1 --port 8001
```

> If the backend container returns `503` or connection refused when reaching port `8001`, restart the worker with `--host 0.0.0.0`.

### 2. Start the App with Docker Compose (Recommended)

Make sure Docker Desktop is running, then run from the **project root (`MATURE/`)**:

```bash
# Start containers using existing images
docker compose up -d

# Rebuild and start after editing backend/ or frontend/ code or dependencies
docker compose up --build -d

# Check status and logs
docker compose ps
docker compose logs -f backend frontend

# Stop and remove containers (preserves backend/data/database.db)
docker compose down
```

- **Frontend:** `http://localhost:5173`
- **Backend API docs:** `http://localhost:8000/docs`

### 3. Run Locally Without Docker

With the inference worker (`:8001`) still running in Terminal 1:

**Backend** (from **`backend/`**):

```bash
uv run --no-sync uvicorn src.main:app --reload --port 8000
```

> `--no-sync` prevents `uv` from removing the optional `ml` extra from the shared `.venv` while `llm_server.py` is running.

**Frontend** (from **`frontend/`**):

```bash
pnpm dev
```

## Testing Standalone Dockerfiles

Run from the **project root (`MATURE/`)** to build and test each image individually without `compose.yaml`:

```bash
# Build images
docker build -t mature-backend:latest ./backend
docker build -t mature-frontend:latest ./frontend

# Run backend
docker run -d --rm --name mature-backend -p 8000:8000 \
  --add-host=host.docker.internal:host-gateway \
  -v "$(pwd)/backend/data:/app/data" \
  mature-backend:latest

# Run frontend
docker run -d --rm --name mature-frontend -p 5173:5173 \
  mature-frontend:latest

# Stop standalone containers (--rm cleans them up automatically)
docker stop mature-backend mature-frontend
```

### Quick Verification

```bash
# Native inference worker health
curl http://localhost:8001/health

# Full extraction round trip (Docker backend -> macOS Metal worker)
curl -X POST http://localhost:8000/api/extract \
  -H "Content-Type: application/json" \
  -d '{"text": "8 oct\nLunch: 8.6\nDinner: 8.8"}'

# Frontend dev server
curl -I http://localhost:5173
```

## Database (SQLite)

Data is persisted at `backend/data/database.db` (mounted to `/app/data/database.db` inside Docker so rows survive rebuilds and `docker compose down`).

Run from the **`backend`** folder:

```bash
sqlite3 data/database.db
```

Useful commands inside the SQLite shell:

| Command                        | Description                                                    |
| :----------------------------- | :------------------------------------------------------------- |
| `.tables`                      | List all tables                                                |
| `.schema`                      | Show full schema                                               |
| `SELECT * FROM "transaction";` | Query all transactions (double quotes required; reserved word) |
| `.quit`                        | Exit the shell                                                 |

# MATURE

**M**oney **A**uditing **T**ransaction **U**nderstanding **R**untime **E**ngine

## How to Run

### Backend

```bash
uv run uvicorn src.main:app --reload
```

# Testing Dockerfile

docker build -t <image_name> .
docker run -p 8000:8000 mature-backend

### Frontend

```bash
pnpm dev
```

### Database (SQLite)

Run from the **backend** folder:

```bash
sqlite3 database.db
```

Useful commands inside the SQLite shell:

| Command   | Description      |
| --------- | ---------------- |
| `.tables` | List all tables  |
| `.schema` | Show full schema |
| `.quit`   | Exit the shell   |

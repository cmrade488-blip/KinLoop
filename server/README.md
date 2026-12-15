# KinLoop Server

FastAPI + PostgreSQL (PostGIS) + Redis. Python 3.12.

## Run

```bash
cp .env.example .env
docker compose up --build      # from repo root: `make dev`
curl localhost:8000/health         # {"status":"ok","version":"0.1.0"}
curl localhost:8000/health/ready   # checks the database
```

Interactive docs at `/docs` (disabled when `APP_ENV=prod`).

## Without Docker

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

## Quality checks (also run in CI)

```bash
ruff check . && black --check . && mypy app && pytest
```

## Migrations

```bash
alembic revision --autogenerate -m "add users"
alembic upgrade head
```

## Layout

```
app/
  main.py        app factory, request-id and security-header middleware
  db.py          async engine and session dependency
  api/           routers (health now; v1/ from M1)
  core/          config (env), logging (JSON, redacts sensitive keys)
  models/        SQLAlchemy models (Base only in M0)
  schemas/ services/ realtime/ workers/   filled from M1 onward
migrations/      Alembic (async)
tests/
```

## Rules

- Never log coordinates, tokens or passwords (the JSON formatter redacts known keys).
- All access checks go through `services/visibility.py` (arrives in M2).
- In production `JWT_SECRET` must be set or the app refuses to start.

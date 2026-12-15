# KinLoop Server

FastAPI + PostgreSQL (PostGIS) + Redis. Python 3.12.

```
app/
  main.py
  core/       config, security, JWT, rate limit, logging
  api/v1/     auth, users, devices, circles, grants, locations, commands,
              updates, alerts, history, chat
  models/     SQLAlchemy models
  schemas/    Pydantic schemas
  services/   visibility rules, fcm, audit, geofence, retention
  realtime/   WebSocket hub
  workers/    retention cleanup, offline detector
migrations/   Alembic
tests/
```

Copy `.env.example` to `.env` before running. Never commit `.env`.

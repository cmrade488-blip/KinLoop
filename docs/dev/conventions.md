# Conventions

## Git

Branches: `feat/`, `fix/`, `docs/`, `security/`. Squash merge. Conventional Commits. Tag releases `vMAJOR.MINOR.PATCH`.

## Android

- MVVM, unidirectional data flow, Hilt for DI
- One feature per package, no cross-package imports except through `core/`
- Secrets never in code; use `BuildConfig` from local properties
- All network calls go through one authenticated client

## Server

- Routers thin, logic in `services/`
- All access checks through `services/visibility.py`
- Pydantic schemas for every request and response
- Migrations via Alembic only, never manual schema edits
- Log events, never log coordinates, tokens or passwords

## Naming

REST nouns plural, snake_case JSON, ISO 8601 UTC timestamps.

## Docs

Design changes update the matching doc and add an ADR when the decision is hard to reverse.

# ADR 0005: FastAPI, PostgreSQL, Redis

Status: Accepted
Date: 2026-12-15

## Context
Need a self-hosted backend with WebSockets, geospatial queries, and good security tooling, that a security student can fully understand and audit.

## Decision
FastAPI (Python 3.12), PostgreSQL with PostGIS, Redis for caching, rate limits and pub/sub. Docker Compose on a single VPS for v1.

## Consequences
Fast to build and test. Can be swapped for Node later because the API contract lives in OpenAPI and shared schemas.

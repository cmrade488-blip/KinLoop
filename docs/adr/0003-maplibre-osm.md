# ADR 0003: MapLibre and OpenStreetMap data

Status: Accepted
Date: 2026-12-15

## Context
Replicating Google Maps is not feasible. Google Maps SDK needs billing and an API key.

## Decision
Use MapLibre with OSM-based tiles from a provider with a free tier, with optional self-hosted tiles later.

## Consequences
No billing dependency for v1. Tile provider limits must be monitored. Routing and search are out of scope until needed.

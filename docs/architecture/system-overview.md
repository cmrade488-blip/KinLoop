# System overview

```
 Android app ──HTTPS/WSS──▶ nginx (TLS) ──▶ FastAPI ──▶ PostgreSQL (+PostGIS)
     ▲                                          │  └────▶ Redis (latest location, rate limits, pub/sub)
     │  FCM wake-up                             │
     └──────────── Firebase Cloud Messaging ◀───┘
 Web dashboard ──HTTPS/WSS──▶ same API
 Release host ──HTTPS──▶ signed manifest + APK
```

## Components

| Component | Responsibility |
|---|---|
| Android client | Collect location, show map, execute commands, self-update |
| API server | Auth, visibility rules, storage, command dispatch, alerts |
| Realtime hub | WebSocket fan-out of location updates to authorised viewers |
| Workers | Offline detector, retention purge, geofence evaluation |
| FCM | Wake sleeping devices for locate, ring, lock |
| Release host | Serves signed update manifest and APKs |

## Key flows

**Location upload:** device signs request, server validates device and consent, writes latest to Redis, appends to history (v2), publishes to authorised viewers over WebSocket.

**Locate now:** viewer calls API, server checks visibility rule and scope, creates signed command, sends FCM high-priority data message, device wakes, gets one fix, uploads.

**Update:** app fetches manifest over HTTPS, verifies Ed25519 signature, downloads APK, checks SHA-256, checks signing certificate matches installed app, installs via PackageInstaller.

## Deployment

Single VPS with Docker Compose behind nginx for v1. Nightly encrypted backups. Scale-out is not needed for family-scale use.

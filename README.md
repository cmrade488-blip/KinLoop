# KinLoop

> Your people, in the loop.

KinLoop is a **consent-based** device-safety and anti-theft platform for families and trusted circles. It is built for internal distribution (no Google Play), with an Android client, a self-hosted server, and a web dashboard.

## What it does

- Live location of devices that **opted in** (adaptive, battery-aware)
- Locate now, ring, remote lock, Lost mode
- Theft alerts (SIM change, sudden offline, last-known location on low battery)
- Three ways to connect: **Solo**, **Trusted Helper**, **Circle**
- Self-hosted signed-APK update system
- Later: E2EE location, E2EE chat, trips, iOS and web clients

## Core principles

1. **Consent first.** The device owner installs the app and accepts the consent screen. KinLoop is never installed covertly on someone else's phone.
2. **Visible.** A persistent notification shows whenever location sharing is active.
3. **Owner controls access.** Owners decide who sees their device, which scopes, and for how long, and can revoke at any time.
4. **Least data.** Short retention, no IMEI-based identity, encrypted at rest, E2EE in v3.
5. **Auditable.** Every view of a device is written to an audit log the owner can read.

## Repository layout

| Path | Purpose |
|---|---|
| `android/` | Kotlin + Jetpack Compose client |
| `server/` | FastAPI + PostgreSQL + Redis backend |
| `web/` | Admin dashboard (v2), full web client (v4) |
| `ios/` | iOS client (v4, placeholder) |
| `infra/` | nginx, deployment, release hosting, tiles |
| `scripts/` | Signing and publishing helpers |
| `shared/contracts/` | JSON schemas shared across clients |
| `docs/` | Vision, roadmap, architecture, security, privacy, ADRs |

## Roadmap

| Version | Theme |
|---|---|
| v1 | Core: auth, devices, circles, grants, live map, locate/ring, self-updater |
| v2 | Theft and safety: Lost mode, lock, alerts, history, geofences, SOS, web admin |
| v3 | Hardened and smart: E2EE location, driving detection, tamper detection, staged rollouts |
| v4 | Platform: E2EE chat, trips and ETA, offline maps, iOS and full web |

See [docs/01-roadmap.md](docs/01-roadmap.md) and [docs/versions/](docs/versions/).

## Documentation index

- [Vision](docs/00-vision.md)
- [Roadmap](docs/01-roadmap.md)
- Versions: [v1](docs/versions/v1-core.md), [v2](docs/versions/v2-theft-safety.md), [v3](docs/versions/v3-hardening.md), [v4](docs/versions/v4-platform.md)
- Architecture: [overview](docs/architecture/system-overview.md), [data model](docs/architecture/data-model.md), [realtime](docs/architecture/realtime.md), [update system](docs/architecture/update-system.md), [visibility rules](docs/architecture/visibility-rules.md)
- Security: [threat model](docs/security/threat-model.md), [crypto design](docs/security/crypto-design.md), [device identity](docs/security/device-identity.md), [update signing](docs/security/update-signing.md)
- Privacy: [consent flow](docs/privacy/consent-flow.md), [data retention](docs/privacy/data-retention.md), [NDPA notes](docs/privacy/ndpa-notes.md)
- API: [API overview](docs/api/README.md), [openapi.yaml](docs/api/openapi.yaml)
- Dev: [setup](docs/dev/setup.md), [conventions](docs/dev/conventions.md), [testing](docs/dev/testing.md), [release process](docs/dev/release-process.md), [backlog](docs/dev/backlog.md)
- Decisions: [ADRs](docs/adr/)

## Quick start (dev)

```bash
cp server/.env.example server/.env
make dev        # starts server, postgres, redis
make test
```

Android: open `android/` in Android Studio.

## Status

Milestone 0 (foundations) done: server skeleton and Android shell. Next: M1 identity. See `docs/dev/backlog.md`.

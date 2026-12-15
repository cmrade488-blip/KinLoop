# Roadmap

| Version | Theme | Headline features |
|---|---|---|
| v1 | Core | Auth, Keystore device identity, Circles, Grants, live map, locate/ring, self-updater |
| v2 | Theft and safety | Lost mode, remote lock, alerts, history, geofences, SOS, web admin |
| v3 | Hardened and smart | E2EE location, per-member precision, driving/crash detection, tamper detection, staged rollouts |
| v4 | Platform | E2EE chat, trips and ETA, offline maps, iOS and full web, analytics |

## Milestones (suggested)

| Milestone | Scope | Exit criteria |
|---|---|---|
| M0 Foundations | Repo, CI, docker-compose, docs | `make dev` runs, `/health` returns ok |
| M1 Identity | Signup, login, device registration, Keystore keys | Two phones registered, tokens rotate |
| M2 Sharing | Circles, invites, Grants, consent screen | Visibility rules enforced by tests |
| M3 Live map | Location service, uploads, WebSocket, MapLibre map | Member moves on another phone's map within 10 s |
| M4 Commands | FCM locate and ring | Ring works with app swiped away |
| M5 Updater | Signed manifest, in-app update | Tampered APK is rejected |
| M6 v1 release | Hardening, OEM testing, docs | v1 acceptance checklist passes |

Each later version follows the same shape. Details live in `docs/versions/`.

## Cross-version tracks

- **Security:** threat model reviewed at the start of each version
- **Privacy:** consent screen and retention reviewed each version
- **Quality:** test coverage targets, OEM device matrix
- **Ops:** backups, monitoring, release process

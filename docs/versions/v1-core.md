# v1: Core

Goal: a safe, working foundation. Sign up, register devices, share with the right people, see them on a map, locate and ring, update the app securely.

## Client (Android)

- Signup and login (email or phone, OTP verification)
- Device registration with Keystore key pair and app-generated UUID
- Create or join a Circle (invite code or QR)
- Trusted-helper Grants (invite one person with chosen scopes)
- Consent screen before any sharing begins
- Foreground location service with persistent notification
- Adaptive tracking: frequent while moving, sparse when idle
- Map screen (MapLibre): member markers with name, photo, battery, last seen, status colour
- Bottom sheet member list, tap to focus
- Actions: Locate now, Ring phone
- Battery, last-seen and network status reporting
- Settings: pause sharing, leave circle, see what is collected, manual IMEI note (optional, encrypted, not used for auth)
- Self-updater: manifest check, SHA-256 and signature verification, PackageInstaller

## Server

- Auth: JWT access tokens (15 min) and rotating refresh tokens
- REST API and WebSocket for live updates
- PostgreSQL (PostGIS ready), Redis for latest-location cache and rate limits
- Visibility service: single place that decides who can see what
- Audit log of every view and command
- FCM sender for wake-up commands
- Update endpoint serving signed manifest and APK
- Rate limiting, TLS via nginx, structured logging

## Acceptance criteria

- A stranger who is in no Circle and has no Grant can never fetch another user's location (tested)
- Registration retries never create duplicate devices (idempotency tested)
- Ring works with the app closed on at least 3 OEM devices
- A modified APK or manifest is rejected by the updater
- Owner can see who viewed their device
- Pausing sharing stops uploads within 5 seconds

## Risks

| Risk | Mitigation |
|---|---|
| OEM battery killers stop the service | Exemption onboarding, OEM guide, WorkManager fallback |
| FCM delay | High-priority messages, fallback polling when Lost mode is on |
| Update channel compromise | Signature check with embedded public key, same signing cert |
| Location battery drain | Adaptive intervals, batching |

## Out of scope

History trails, geofences, SOS, remote lock, alerts, chat, E2EE.

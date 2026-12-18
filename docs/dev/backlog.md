# Backlog

## M0 Foundations (done)
- [x] Server skeleton: settings, JSON logging, async DB session, Alembic, health and readiness
- [x] Server CI: ruff, black, mypy, pytest
- [x] Android project: Compose, Hilt, Retrofit, ktlint, health-check home screen
- [x] Android CI: ktlint, unit tests, assembleDebug (needs Gradle wrapper committed)
- [ ] Generate and commit the Gradle wrapper
- [ ] Run the app on a real phone against a local server

## M1 Identity
- [x] User model and migration (UUID, email/phone unique, Argon2id hash)
- [x] Signup, OTP verify, login, refresh rotation with reuse detection
- [x] Device model and idempotent registration
- [x] Android: Keystore key pair, request-signing interceptor, certificate pinning
- [ ] Android: signup/login screens, secure token storage
- [x] Rate limiting on auth endpoints

## M2 Sharing
- [ ] Circle, Membership, Invite models and endpoints
- [ ] Grant flow (invite, accept, revoke)
- [ ] Visibility service plus full test matrix
- [ ] Consent screen and API
- [ ] Audit log

## M3 Live map
- [ ] Foreground service and adaptive tracking
- [ ] Location upload and Redis latest cache
- [ ] WebSocket hub
- [ ] MapLibre screen and member sheet

## M4 Commands
- [ ] FCM sender and receiver
- [ ] Locate now and Ring

## M5 Updater
- [ ] Manifest endpoint and signing script
- [ ] Client verification and install
- [ ] Updater negative tests

## M6 Release
- [ ] OEM matrix run
- [ ] Threat model review
- [ ] v1 acceptance checklist

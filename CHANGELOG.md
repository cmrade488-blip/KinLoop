# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/). Versioning: [SemVer](https://semver.org/).

## [Unreleased]

### Added
- M1 slice 1 (server identity): `User`, `EmailVerification`, `RefreshToken` models with an Alembic migration (up and down).
- M1 slice 1: `/api/v1/auth/{signup,verify,login,refresh,logout}` and `GET /api/v1/users/me` — identical 202 signup (no enumeration), generic login errors, Argon2id passwords, 15-minute HS256 access tokens, opaque rotating refresh tokens with reuse detection and family revocation, single-use 6-digit email codes.
- M1 slice 1: Redis rate limiting per IP and per email with `429` + `Retry-After`.
- M1 slice 1: server CI now runs PostgreSQL and Redis service containers and applies migrations before the test suite.
- M1 slice 2 (server devices): `Device` and `AuditLog` models with an Alembic migration, `POST/GET/PATCH/DELETE /api/v1/devices`, idempotent registration with a proof-of-possession signature, ECDSA P-256 request signing (timestamp window + nonce replay protection), revocation that invalidates the device's refresh tokens, and audit rows for register/revoke/failed signatures.
- M1 slice 3 (Android core): Keystore-backed `DeviceIdentity` (UUID + ECDSA P-256, StrongBox with TEE fallback), encrypted `SecureTokenStore` (AES-GCM in Keystore, ciphertext in DataStore), bearer/signature OkHttp interceptors, single-flight token refresh with logout on failure, fail-closed certificate pinning hook, Retrofit DTOs for the auth/user/device endpoints, and JVM tests locked to `shared/contracts/signing-vectors.json`.
- M0: server skeleton (config, JSON logging with redaction, async DB, Alembic, health and readiness endpoints, tests).
- M0: Android project skeleton (Compose, Hilt, Retrofit, ktlint) with a server health-check screen.
- CI for server (ruff, black, mypy, pytest) and Android (ktlint, unit tests, assembleDebug).
- Initial repository structure and documentation.

# API overview

Base path: `/api/v1`. JSON. Auth: `Authorization: Bearer <access token>` plus device signature headers on device endpoints.

## Endpoint groups (v1)

| Group | Endpoints |
|---|---|
| Auth | `POST /auth/signup`, `POST /auth/verify`, `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout` |
| Users | `GET /users/me`, `PATCH /users/me`, `DELETE /users/me` |
| Devices | `POST /devices` (idempotent), `GET /devices`, `PATCH /devices/{id}`, `DELETE /devices/{id}` (revoke) |
| Circles | `POST /circles`, `GET /circles`, `GET /circles/{id}`, `POST /circles/{id}/invites`, `POST /circles/join`, `DELETE /circles/{id}/members/{uid}` |
| Grants | `POST /grants`, `GET /grants`, `POST /grants/{id}/accept`, `DELETE /grants/{id}` |
| Locations | `POST /locations` (device), `GET /devices/{id}/location`, `GET /circles/{id}/locations` |
| Commands | `POST /devices/{id}/commands` (locate, ring), `GET /commands/{id}` |
| Consent | `POST /consent`, `GET /consent` |
| Updates | `GET /updates/manifest`, `GET /updates/apk/{file}` |
| Audit | `GET /devices/{id}/audit` (owner only) |
| Realtime | `GET /ws` |

## Added in v2

`POST /devices/{id}/lost-mode`, `POST /devices/{id}/commands` (lock), `GET /devices/{id}/history`, `/places`, `/geofences`, `POST /sos`, `/alerts`, `/notification-preferences`.

## Added in v3 and v4

Group key endpoints (wrap, rotate), rollout admin, `/conversations`, `/messages`, `/trips`.

## Conventions

- Errors: `{ "error": { "code": "...", "message": "..." } }`
- Pagination: cursor based
- Idempotency: `Idempotency-Key` header on registration and command creation
- Rate limit headers on every response; `429` responses carry `Retry-After`

## Auth (implemented, M1 slice 1)

All bodies are JSON. Rate limits are fixed windows in Redis, keyed per IP and per
email (`429` + `Retry-After`).

| Endpoint | Success | Failure |
|---|---|---|
| `POST /auth/signup` | `202 {"status":"pending_verification"}` — identical for new and existing addresses | `422` weak password / bad input, `429` |
| `POST /auth/verify` | `200 {"status":"verified"}` | `400 {"error":{"code":"invalid_code",...}}` for wrong/expired/exhausted/unknown — one shape |
| `POST /auth/login` | `200 {"access_token","refresh_token","expires_in","token_type"}` | `401 {"error":{"code":"invalid_credentials",...}}` — identical for unknown email, wrong password, unverified, disabled |
| `POST /auth/refresh` | `200` new token pair (rotation) | `401 {"error":{"code":"invalid_refresh_token",...}}`; replaying a spent token revokes the whole family |
| `POST /auth/logout` | `200 {"status":"logged_out"}` — idempotent, revokes the family | `422` bad body |
| `GET /users/me` | `200 {"id","email","display_name"}` | `401` with `WWW-Authenticate: Bearer` |

Details:

- Passwords: Argon2id, policy is 10-128 characters and not whitespace-only.
- Access token: JWT HS256, 15 minutes, `sub` = user id, `type: "access"`.
- Refresh token: opaque 384-bit value, 30 days, stored as SHA-256, single-use and
  rotated on every refresh; reuse of a spent token revokes its `family_id`.
- Verification code: 6 digits, SHA-256 at rest, 10 minute lifetime, 5 attempts,
  single use. Signup never reveals whether an address already exists.
- `POST /auth/login` accepts an optional `device_id`; when it matches an owned,
  non-revoked device the issued refresh tokens are linked to it, so revoking the
  device revokes those tokens.

## Devices (implemented, M1 slice 2)

`POST /devices` and `PATCH /devices/{id}` must be signed by the device key
(`X-Device-Id`, `X-Timestamp`, `X-Nonce`, `X-Signature`; scheme in
`docs/security/device-identity.md`). `GET /devices` and `DELETE /devices/{id}`
only need the bearer token. Errors: `401 invalid_device_signature`,
`403 device_revoked`, `404 device_not_found` (also for another user's device),
`409 device_conflict`.

| Endpoint | Success | Notes |
|---|---|---|
| `POST /devices` | `201` new device, `200` on an idempotent retry | Body `{device_id,name,public_key,platform,app_version,fcm_token?}` + `Idempotency-Key` header (honoured for 24 h). The proof must be signed by the body's public key. |
| `GET /devices` | `200 {"devices":[...]}` | Only the caller's devices. |
| `PATCH /devices/{id}` | `200` updated device | Signed request required; owner only. Partial body: `name`, `fcm_token`, `app_version`. |
| `DELETE /devices/{id}` | `200` revoked device | Owner only, idempotent. Sets `revoked_at` and revokes every refresh token issued for the device. |

Register, revoke and every failed signature attempt are written to `audit_logs`
(`device.register`, `device.revoke`, `device.sign_failed`) with actor, target and
IP - never request bodies or key material.

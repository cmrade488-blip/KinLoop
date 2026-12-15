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
- Rate limit headers on every response

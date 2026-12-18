# Shared contracts

JSON Schemas for payloads shared by Android, server and web.

Schemas: `auth-token-pair` (login/refresh response), `update-manifest`, `location-update`.
Cross-platform test vectors: `signing-vectors.json` (canonical request string and ECDSA P-256 signatures; verification only, no private key) - `SigningStringTest` on the server and `SigningStringTest` on Android both consume this file, so the two ends cannot drift apart.
Planned schemas: `command-envelope`, `alert-event`, `grant`.
The server OpenAPI spec lives in `docs/api/openapi.yaml`.

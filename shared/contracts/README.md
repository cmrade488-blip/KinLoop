# Shared contracts

JSON Schemas for payloads shared by Android, server and web.

Schemas: `auth-token-pair` (login/refresh response), `update-manifest`, `location-update`.
Cross-platform test vectors: `signing-vectors.json` (canonical request string and ECDSA P-256 signatures; verification only, no private key) - the Android slice-3 tests must reproduce them byte for byte.
Planned schemas: `command-envelope`, `alert-event`, `grant`.
The server OpenAPI spec lives in `docs/api/openapi.yaml`.

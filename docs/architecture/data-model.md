# Data model

## Entities

| Entity | Key fields |
|---|---|
| `User` | id (UUID), email or phone (unique), password_hash (Argon2id), display_name, avatar, created_at |
| `EmailVerification` | id (UUID), user_id FK, code_hash (SHA-256), attempts, expires_at, used_at, created_at |
| `RefreshToken` | id (UUID), user_id FK, family_id, token_hash (SHA-256, unique), device_id, expires_at, used_at, revoked_at, created_at |
| `Device` | id (UUID from app), user_id, name, public_key (unique), platform, app_version, fcm_token, last_seen_at, revoked_at, created_at |
| `Circle` | id, name, type (family or friends), owner_id |
| `Membership` | user_id, circle_id, role (owner, admin, member), sharing_state, precision |
| `Invite` | code_hash, circle_id, expires_at, max_uses, uses, created_by, revoked_at |
| `Grant` | id, owner_user_id, grantee_user_id, scopes[], mode (always or lost_only), status (pending, active, revoked), expires_at |
| `Location` | device_id, lat, lng, accuracy, speed, battery, charging, network, recorded_at |
| `LatestLocation` | device_id, same fields (Redis cache plus table row) |
| `Command` | id, device_id, type, issued_by, nonce, expires_at, status |
| `Alert` | id, device_id, type, payload, created_at, acknowledged_by |
| `Place` / `Geofence` | id, circle_id, name, centre, radius_m |
| `AuditLog` | id, actor_user_id, action, target_device_id, at, ip |
| `Consent` | user_id, version, accepted_at, scope_summary |
| `Message` (v4) | id, conversation_id, sender_device_id, ciphertext, sent_at |

## Constraints

- UUID primary keys, unique constraints on email/phone and device public key
- Foreign keys everywhere, soft-revoke rather than delete for Device and Grant
- Idempotency keys on registration and command creation
- Location rows partitioned by month once history is enabled (v2)
- Email verification codes and refresh tokens are stored as SHA-256 hashes and are single-use; refresh tokens rotate on every use and share a `family_id`, and presenting a spent token revokes the whole family
- Device registration is idempotent: `Idempotency-Key` is remembered in Redis for 24 h and `device_id`/`public_key` are unique, so a retry returns the original row and a conflict answers 409
- Refresh tokens issued at login carry `device_id` when the caller names a valid device; revoking the device revokes those tokens
- `audit_logs` records device register, revoke and failed signature attempts (actor, action, target, at, ip) - never request bodies or key material

## Scopes (Grant)

`view_location`, `ring`, `lock`, `lost_mode`, `receive_alerts`, `view_history`.

## Index hints

- `Location (device_id, recorded_at DESC)`
- `Geofence` GiST index on geography
- `AuditLog (target_device_id, at DESC)`

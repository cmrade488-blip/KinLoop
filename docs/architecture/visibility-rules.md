# Visibility rules

One service decides access: `server/app/services/visibility.py`. Every endpoint that returns device data or accepts a command calls it. No endpoint checks access by itself.

A user U may act on device D with scope S only if one of these is true:

1. U owns D (all scopes).
2. There is an **active Grant** from D's owner to U that includes S, is not expired, and whose mode is `always` (or `lost_only` while D is in Lost mode).
3. U and D's owner share a **Circle** where the owner's membership `sharing_state` is active and the circle permits S (location view and SOS only by default).

Additional rules:

- Paused sharing overrides rules 2 and 3 for location (owner still sees own).
- Revoked or expired grants fail immediately.
- Precision setting (v3) transforms coordinates before returning them.
- Every allowed and denied decision on sensitive scopes is written to `AuditLog`.

## Test matrix (must exist)

Stranger, circle member, ex-member, grantee, expired grantee, lost-only grantee outside Lost mode, paused owner, revoked device.

# Crypto design

## Device identity

- Key pair generated in Android Keystore (StrongBox or TEE when available), not exportable.
- Algorithm: ECDSA P-256 for signing. X25519 key agreement is added in v3 for E2EE.
- Server stores the public key and verifies request signatures.

## Transport

TLS 1.2+ with certificate pinning (pin set with a backup pin). How pins are
configured, and why release builds fail closed without them:
`docs/security/certificate-pinning.md`.

## Tokens

- Access JWT: 15 minutes
- Refresh token: opaque, rotating, stored hashed server-side, reuse detection revokes the family
- Passwords: Argon2id

## Command envelope

```
{ id, deviceId, type, issuedBy, issuedAt, expiresAt, nonce, signature }
```

Server signs commands. Device verifies signature, expiry and nonce (stored to block replay).

## E2EE locations (v3)

- Each Circle has a symmetric group key (AES-256-GCM)
- The group key is wrapped to each member device's public key
- Devices encrypt each location, the server relays ciphertext
- Member removal triggers key rotation
- Recovery: user keeps a recovery passphrase-derived backup key (Argon2id), optional

## E2EE chat (v4)

Per-conversation keys using the same wrapping design. Evaluate Signal-style double ratchet if 1:1 forward secrecy is required.

## Do not

Roll custom primitives. Use libsodium, Tink or platform crypto.

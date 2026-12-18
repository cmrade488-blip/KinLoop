# Device identity

## What identifies a device

1. App-generated device UUID (first install)
2. Keystore public key registered with the server

## What does not

IMEI, serial number, Android ID, advertising ID. See `docs/adr/0001-no-imei.md`.

## Registration flow

1. User logs in.
2. App generates UUID and key pair, sends `{uuid, publicKey, fcmToken, name, appVersion}` with an idempotency key.
3. Server creates or returns the same Device row.
4. Every later request is signed by the device key and carries the access token.

## Request signing scheme (M1 slice 2)

Headers on every signed request:

```
X-Device-Id   device UUID (must match the device_id in the body on registration)
X-Timestamp   unix seconds
X-Nonce       base64url of 16+ random bytes
X-Signature   base64 of the DER ECDSA P-256 / SHA-256 signature
```

Signed string (UTF-8, newline separated):

```
METHOD
PATH_WITH_QUERY
X-Timestamp
X-Nonce
SHA256_HEX(body)      # of the exact raw body bytes; empty body -> hash of empty string
```

Server checks, in order: timestamp within +/-300 s, nonce not seen before (Redis
`SET NX`, TTL 600 s), signature verifies against the device public key. Failures
answer `401 {"error":{"code":"invalid_device_signature"}}` and are written to
`audit_logs` as `device.sign_failed`.

`POST /devices` uses the same scheme, but verifies against the `public_key` in the
body (proof of possession): a registration the new key did not sign is rejected.

Test vectors both ends must reproduce: `shared/contracts/signing-vectors.json`
(verification only - the private key is never included).

## Client implementation (M1 slice 3)

- `com.kinloop.core.security.KeystoreDeviceIdentity` generates the UUID once
  (persisted in app storage) and the ECDSA P-256 key pair in the Android
  Keystore: StrongBox is requested first on API 28+, falling back to TEE. Which
  hardware was used is logged at INFO at generation time, never any key material.
- `com.kinloop.core.network.DeviceSignatureInterceptor` builds the signed string
  over the exact body bytes that go on the wire and sets all four headers;
  `com.kinloop.core.security.SigningString` is the single canonical-string
  builder, locked to the contract by `SigningStringTest` (JVM) against
  `shared/contracts/signing-vectors.json`.
- `com.kinloop.core.network.TokenAuthenticator` refreshes the access token once
  on 401 (single in-flight refresh) and logs out when the refresh fails.

## Reinstall or new phone

Log in again, a new Device row is created, the owner can revoke the old one from any device or the web dashboard.

## Optional manual IMEI

Owner may type the IMEI (dial `*#06#`) into settings. Stored encrypted, shown only to the owner, never used for auth. Purpose: have it ready for a police or carrier report.

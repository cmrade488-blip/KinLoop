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

## Reinstall or new phone

Log in again, a new Device row is created, the owner can revoke the old one from any device or the web dashboard.

## Optional manual IMEI

Owner may type the IMEI (dial `*#06#`) into settings. Stored encrypted, shown only to the owner, never used for auth. Purpose: have it ready for a police or carrier report.

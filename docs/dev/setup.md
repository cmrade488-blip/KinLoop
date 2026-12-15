# Dev setup

## Prerequisites

Docker and Docker Compose, Python 3.12, Android Studio (latest stable), JDK 17, Node 20 (for web), `make`.

## Server

```bash
cp server/.env.example server/.env
make dev          # postgres, redis, api on :8000
curl localhost:8000/health
make migrate
make test
```

## Android

1. Open `android/` in Android Studio.
2. Add your own `google-services.json` (Firebase project) to `android/app/`. It is git-ignored.
3. Set `API_BASE_URL` in `local.properties` (use your LAN IP for a real phone, `10.0.2.2` for the emulator).
4. Run on a device or emulator.

## Firebase

Create a Firebase project, enable Cloud Messaging, download the service account JSON for the server (`server/secrets/fcm.json`, git-ignored).

## Signing keys

Run `scripts/gen-signing-key.sh` and store outputs offline. Never commit them.

## Test devices

Keep a small matrix: at least one Tecno or Infinix, one Samsung, one Xiaomi or Pixel. See `oem-battery-guide.md`.

# KinLoop Android

Kotlin + Jetpack Compose. Package: `com.kinloop`. minSdk 26, targetSdk latest.

## Packages (`app/src/main/java/com/kinloop/`)

| Package | Version | Purpose |
|---|---|---|
| `core/` | v1 | network, Keystore crypto, storage, DI (Hilt) |
| `auth/` | v1 | signup, login, OTP |
| `circles/` | v1 | create/join, invites, QR |
| `grants/` | v1 | trusted-helper links, Lost mode toggle |
| `location/` | v1 | foreground service, adaptive tracking |
| `map/` | v1 | MapLibre screen, markers, member sheet |
| `commands/` | v1 | FCM handler: locate, ring, lock |
| `updater/` | v1 | version check, SHA-256 + signature check, PackageInstaller |
| `settings/` | v1 | pause sharing, consent view, data export |
| `alerts/` | v2 | SIM change, offline, geofence |
| `history/` | v2 | trails |
| `sos/` | v2 | SOS to circle |
| `tamper/` | v3 | root/tamper detection |
| `chat/` | v4 | E2EE messaging |

## Key libraries (planned)

Jetpack Compose, Hilt, Retrofit/OkHttp (cert pinning), Room, WorkManager, Fused Location Provider, Firebase Messaging, MapLibre Android SDK, kotlinx.serialization.

## OEM battery note

Tecno, Infinix, Xiaomi and Samsung aggressively kill background services. See `docs/dev/oem-battery-guide.md`.

# KinLoop Android

Kotlin + Jetpack Compose. Package: `com.kinloop`. minSdk 26, compile/target SDK 35.

## Run it

1. Open the `android/` folder in Android Studio (JDK 17). Let Gradle sync. Studio generates the Gradle wrapper (see `gradle/wrapper-README.md`).
2. Start the server (`make dev` from the repo root).
3. Emulator: works out of the box (`http://10.0.2.2:8000/`).
   Real phone: add your PC's LAN IP to `android/local.properties` (git-ignored):
   ```
   api.base.url=http://192.168.1.50:8000/
   ```
4. Run the app. The home screen shows "Server online" when it can reach `/health`.

Cleartext HTTP is enabled for debug builds only. Release builds require HTTPS.

## Checks

```
./gradlew ktlintCheck testDebugUnitTest assembleDebug
```

## Packages (`app/src/main/java/com/kinloop/`)

| Package | Status | Purpose |
|---|---|---|
| `core/di`, `core/network` | M0 | Hilt modules, Retrofit/OkHttp, API interfaces |
| `home/` | M0 | Placeholder home screen with server health check |
| `ui/theme` | M0 | Compose theme |
| `auth/` | M1 | signup, login, OTP |
| `circles/` | M2 | create/join, invites, QR |
| `grants/` | M2 | trusted-helper links, Lost mode toggle |
| `location/` | M3 | foreground service, adaptive tracking |
| `map/` | M3 | MapLibre screen, markers, member sheet |
| `commands/` | M4 | FCM handler: locate, ring, lock |
| `updater/` | M5 | version check, SHA-256 + signature check, PackageInstaller |
| `settings/` | v1 | pause sharing, consent view, data export |
| `alerts/`, `history/`, `sos/` | v2 | |
| `tamper/` | v3 | |
| `chat/` | v4 | |

## Notes

- The launcher icon is a system placeholder. Replace it with a real adaptive icon.
- Dependency versions in `gradle/libs.versions.toml` are a starting point. Bump them with Android Studio's upgrade assistant.
- OEM battery handling: `docs/dev/oem-battery-guide.md`.

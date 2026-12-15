# Update system (self-hosted, no Play Store)

## Manifest

`GET /api/v1/updates/manifest?channel=stable&code=<installed versionCode>`

```json
{
  "version": "1.0.1",
  "versionCode": 2,
  "apkFile": "kinloop-1.0.1.apk",
  "sha256": "<64 hex>",
  "signature": "<base64 Ed25519 over version|versionCode|sha256>",
  "minSupportedCode": 1,
  "rolloutPercent": 100,
  "notes": "Bug fixes"
}
```

## Client algorithm

1. Fetch manifest over HTTPS (pinned).
2. Verify the Ed25519 signature with the public key embedded in the app.
3. Reject if `versionCode` is not greater than installed (prevents downgrade).
4. Download the APK, compute SHA-256, compare to manifest.
5. Verify the APK signing certificate equals the installed app's certificate.
6. Install with `PackageInstaller` (user confirms; Android 12+ can reduce prompts for updates).
7. Report success or failure to the server.

## Two keys, two jobs

- **APK signing key** (Android keystore): Android itself refuses updates signed by a different key.
- **Manifest signing key** (Ed25519): protects the manifest so a hijacked server cannot push a bad URL or hash.

Both are kept offline. See `docs/security/update-signing.md`.

## Rollouts (v3)

`rolloutPercent` is applied by hashing the device ID. Halting a rollout sets it to 0. Rollback publishes a higher `versionCode` that contains the old code.

# Update signing

## Keys

| Key | Purpose | Storage |
|---|---|---|
| Android release keystore | Signs APKs; Android enforces same-key updates | Offline, encrypted, backed up in two places |
| Manifest Ed25519 key | Signs `version|versionCode|sha256` | Offline, used on the release machine only |

## Generation

`scripts/gen-signing-key.sh` creates both. Public manifest key is compiled into the app.

## Release steps

1. Build release APK, sign with the keystore.
2. Run `scripts/sign-and-publish-apk.sh <apk> <version> <code> "<notes>"`.
3. Upload `infra/releases/stable/` to the release host.
4. Verify on a test phone before widening the rollout.

## Loss or leak of a key

- Manifest key: ship a new app version through the existing channel with a new embedded key (rotation plan), then retire the old one.
- Keystore: cannot be replaced for existing installs. Keep multiple secured backups. Users would need to reinstall if lost.

## Never

Commit keys, put them in CI logs, or use them on shared machines.

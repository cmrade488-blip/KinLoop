# Release process

1. Freeze scope, update `CHANGELOG.md`.
2. Bump `versionName` and `versionCode`.
3. Run full test suite and the device matrix.
4. Tag `vX.Y.Z`.
5. Build release APK and sign with the release keystore (offline machine).
6. Run `scripts/sign-and-publish-apk.sh`.
7. Upload to the release host at 10%, check crash and error rates for 24 h.
8. Raise to 50%, then 100%.
9. Announce to users in the app (release notes in manifest).

## Rollback

Set rollout to 0%. Publish a fixed higher `versionCode`. Downgrades are not allowed by Android or by the updater.

## Server releases

Docker image tag, migrations first, health check, then switch traffic. Keep the previous image for fast rollback.

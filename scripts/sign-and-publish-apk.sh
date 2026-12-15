#!/usr/bin/env bash
# Usage: ./scripts/sign-and-publish-apk.sh path/to/app-release.apk 1.0.0 10 "notes"
set -euo pipefail
APK="$1"; VERSION="$2"; CODE="$3"; NOTES="${4:-}"
OUT="infra/releases/stable"
mkdir -p "$OUT"
cp "$APK" "$OUT/kinloop-$VERSION.apk"
SHA=$(sha256sum "$OUT/kinloop-$VERSION.apk" | cut -d' ' -f1)
# Sign "version|code|sha256" with the manifest key
printf '%s|%s|%s' "$VERSION" "$CODE" "$SHA" > /tmp/payload
openssl pkeyutl -sign -inkey manifest-signing.pem -rawin -in /tmp/payload | base64 -w0 > /tmp/sig
cat > "$OUT/manifest.json" <<JSON
{"version":"$VERSION","versionCode":$CODE,"apkFile":"kinloop-$VERSION.apk","sha256":"$SHA","signature":"$(cat /tmp/sig)","minSupportedCode":1,"notes":"$NOTES"}
JSON
echo "Published $VERSION ($SHA)"

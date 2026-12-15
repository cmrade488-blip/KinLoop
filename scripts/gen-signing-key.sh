#!/usr/bin/env bash
# Generates the Android release keystore and the manifest-signing Ed25519 key.
# Store both OFFLINE. Never commit them.
set -euo pipefail
keytool -genkeypair -v -keystore kinloop-release.jks -alias kinloop \
  -keyalg RSA -keysize 4096 -validity 10000
openssl genpkey -algorithm ed25519 -out manifest-signing.pem
openssl pkey -in manifest-signing.pem -pubout -out manifest-signing.pub
echo "Embed manifest-signing.pub in the app. Keep the .jks and .pem private."

# Certificate pinning

TLS already authenticates the server; pinning additionally locks the app to the
certificate (or public key) we expect, so a compromised or rogue CA cannot
silently intercept traffic even with a device-installed root certificate.

## How pins are configured

Pins live in `local.properties` (git-ignored, one line, comma separated):

```properties
cert.pins=kinloop.example.com:sha256/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
```

- Format per entry: `host:sha256/<base64-of-the-sha256-of-the-leaf-cert>`.
  OkHttp's own syntax, so `host:sha256/...` entries also support wildcards
  (`*.example.com`).
- `build.gradle.kts` copies the value into `BuildConfig.CERT_PINS`; there is no
  default pin in the repo (there is no production domain yet).

## Fail-open vs fail-closed

| Build | Pins configured | Behaviour |
|---|---|---|
| debug | no | Pinning skipped (local dev servers have no pin-able certificate). |
| debug | yes | Pinning enforced; a mismatch fails the request. |
| release | no | **App refuses to start** (`IllegalStateException` in `CertificatePinning.build`). |
| release | yes | Pinning enforced. |

The release behaviour is deliberate: an unpinned release build must never ship
and never connect. This is enforced in code
(`com.kinloop.core.network.CertificatePinning`), not by convention, and is
covered by `CertificatePinningTest`.

## Computing a pin

```bash
echo | openssl s_client -servername kinloop.example.com -connect kinloop.example.com:443 2>/dev/null |
  openssl x509 -pubkey -noout |
  openssl pkey -pubin -outform der |
  openssl dgst -sha256 -binary |
  openssl base64
```

## Setting the real pins (when a domain exists)

1. Put **at least two** entries: the current certificate's pin and a **backup
   pin** issued from a different key, so a certificate rotation does not brick
   every installed app (rotation then happens by shipping the new leaf with the
   old pin still present, or via the backup).
2. Keep the backup pin under your control (a second key pair you can re-issue
   from), never a copy of the current key.
3. Set `cert.pins` in `local.properties` for release builds; debug builds may
   stay unpinned.

Real pins are added in a later slice once the production domain exists; until
then release builds are expected to fail closed by design.

## Related

- `docs/security/crypto-design.md` - Transport section.
- `docs/security/device-identity.md` - request signing (a second, independent
  layer: pinning protects the channel, signatures protect the request itself).

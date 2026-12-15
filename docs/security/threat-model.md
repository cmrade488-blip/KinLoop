# Threat model (STRIDE summary)

| Threat | Example | Mitigation |
|---|---|---|
| Spoofing | Fake device or user uploads locations | Per-device Keystore key, signed requests, short-lived tokens |
| Spoofing | Fake "wipe/lock" command | Signed command envelope, nonce, expiry, device checks issuer |
| Tampering | Modified APK pushed as update | Manifest signature, SHA-256, same-cert check, no downgrade |
| Tampering | Altered API traffic | TLS 1.2+, certificate pinning |
| Repudiation | "I never looked at her location" | Audit log of every view and command |
| Info disclosure | Database leak | Encryption at rest, E2EE locations (v3), short retention |
| Info disclosure | Stranger reads a device | Central visibility service plus test matrix |
| Info disclosure | Insecure backups | Encrypted backups, restricted access |
| DoS | Request floods | Rate limits per IP, user and device |
| Elevation | Member becomes admin | Role checks server-side, audit on role changes |
| Abuse | Stalkerware use | Mandatory consent, persistent notification, no hidden icon, owner-visible access list |
| Physical | Thief powers off phone | Last-known location push, Find Hub alongside |
| Physical | Thief factory resets | Out of scope; document limits to users |

## Trust boundaries

Device, network, server, release host, admin workstation (holds signing keys).

## Review cadence

At the start of each version and after any major feature.

# ADR 0002: Self-hosted signed-APK updates

Status: Accepted
Date: 2026-12-15

## Context
KinLoop is internal and not on Google Play, so Play In-App Updates is unavailable.

## Decision
Serve a signed manifest and APK from our own host. The client verifies an Ed25519 manifest signature, SHA-256, the APK signing certificate, and refuses downgrades. Install via PackageInstaller with user confirmation.

## Consequences
We own key management and rollout tooling. A compromised release host cannot push a malicious update without the offline manifest key.

# v3: Hardened and smart

Goal: raise security and privacy, and add smarter behaviours.

## Features

- **End-to-end encrypted locations:** the server stores ciphertext only
- **Per-member precision:** share exact, approximate (fuzzed) or off, per Circle
- **Driving detection**, speed alerts, crash detection with confirmation prompt
- **Adaptive tracking v2:** activity recognition, battery-aware
- **Tamper detection:** root, debugger, hooking framework, modified APK signal
- **Multi-admin roles** and finer permissions
- **Staged update rollouts** with percentage control and rollback
- **Security hardening:** certificate pinning review, key rotation, pen-test pass

## Acceptance criteria

- Database dump does not reveal any plaintext coordinates
- Key rotation does not lose access for legitimate members
- Rollout can be halted and rolled back from the admin tooling
- Crash detection has a cancel window and never auto-calls without confirmation

## Risks

E2EE key distribution complexity, lost-device key recovery. See `docs/security/crypto-design.md`.

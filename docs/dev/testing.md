# Testing strategy

| Layer | Tool | Focus |
|---|---|---|
| Server unit | pytest | services, visibility matrix, token rotation |
| Server API | pytest + httpx | auth, idempotency, rate limits |
| Server security | custom tests, Bandit, pip-audit | IDOR, privilege escalation, replay |
| Android unit | JUnit, MockK | view models, updater verification, adaptive tracking logic |
| Android UI | Compose test, Espresso | onboarding, consent, map |
| Device | manual matrix | background survival on OEM devices, ring with app closed |
| Updater | dedicated tests | tampered APK, wrong hash, wrong signature, downgrade, wrong cert |
| Load | locust | 200 devices at 15 s intervals |

## Must-pass security tests

- Stranger cannot read any device (every endpoint)
- Expired or revoked grant denied immediately
- Replayed command rejected
- Modified manifest rejected
- Refresh token reuse revokes the token family

## CI gates

Lint, unit tests, dependency audit, CodeQL, secret scanning.

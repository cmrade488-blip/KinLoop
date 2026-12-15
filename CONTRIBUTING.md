# Contributing to KinLoop

## Workflow

1. Branch from `main`: `feat/<name>`, `fix/<name>`, `docs/<name>`.
2. Keep PRs small and focused. Link the issue.
3. CI must pass (lint, tests, CodeQL).
4. Significant design decisions need an ADR in `docs/adr/`.

## Commit style

Conventional Commits: `feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`, `security:`.

## Code style

- Android: Kotlin, ktlint, Jetpack Compose, MVVM, Hilt.
- Server: Python 3.12, ruff + black, mypy, type hints required.
- Web: TypeScript strict, ESLint, Prettier.

## Privacy checklist for every PR

- Does this collect new data? Document it in `docs/privacy/`.
- Is it covered by the consent screen?
- Does it respect retention limits and visibility rules?
- Is access written to the audit log?

See `docs/dev/` for setup, conventions and testing.

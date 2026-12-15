# Security Policy

KinLoop handles location data, so security reports are taken seriously.

## Reporting a vulnerability

Do **not** open a public issue. Use GitHub Security Advisories on this repo, or contact the maintainer privately.

Include: affected component, steps to reproduce, impact, and any suggested fix. Expect an acknowledgement within 72 hours.

## Scope

Android app, server API, update/signing system, web dashboard, infra configs.

## Out of scope

Social engineering, physical attacks on devices, third-party services (Firebase, map providers).

## Hard rules for contributors

- Never commit secrets, signing keys, keystores, `.env` files or real user data.
- Never add covert or hidden-app behaviour. KinLoop must stay visible and consent-based.
- Update signature verification must never be bypassed, even in debug builds, without an ADR.

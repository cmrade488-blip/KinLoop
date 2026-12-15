# ADR 0004: One access model (Solo, Grant, Circle)

Status: Accepted
Date: 2026-12-15

## Context
Some users want only personal theft protection, some want a single trusted helper, some want a family group.

## Decision
One model: the device owner controls access. Solo is the default. A Grant gives one person chosen scopes (always or lost-only, optional expiry). A Circle shares location among members with per-member sharing controls.

## Consequences
One visibility service and one test matrix cover all cases. Strangers using the app never see each other's data.

# ADR 0006: Consent-first and visible always

Status: Accepted
Date: 2026-12-15

## Context
Location tracking apps can be abused as stalkerware. This harms people and is blocked by platforms and antivirus vendors.

## Decision
Require explicit consent by the device owner, show a persistent notification while sharing, keep the launcher icon visible, notify on grants and revocations, and let owners see who viewed them. Covert features are rejected.

## Consequences
Some features (silent enabling, hidden icon) are permanently out of scope. This protects users and the project.

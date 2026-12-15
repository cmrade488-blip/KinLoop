# ADR 0001: Do not use IMEI as device identity

Status: Accepted
Date: 2026-12-15

## Context
Apps cannot read IMEI or serial on Android 10+ without system or carrier privileges. Dual-SIM and eSIM phones have several IMEIs. IMEI can be changed on stolen phones. Storing IMEIs of other people is a privacy and legal burden.

## Decision
Identify a device by an app-generated UUID plus a hardware-backed Keystore key pair. IMEI may be entered manually by the owner, stored encrypted, and is never used for authentication.

## Consequences
Works on all supported Android versions, supports signed commands and E2EE later. Owners must enter IMEI themselves if they want it stored for a police report.

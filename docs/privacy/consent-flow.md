# Consent flow

## Principles

Plain language, specific, revocable, and shown before any data leaves the phone.

## Screens

1. **What KinLoop collects:** location, battery, network type, device name, last seen.
2. **Who can see it:** shows the exact people and groups, and what they can do (see, ring, lock).
3. **How long we keep it:** retention periods.
4. **Your controls:** pause, leave, delete data, export data.
5. **Accept:** explicit button, stored as a `Consent` row with version and time.

## Persistent visibility

- Foreground notification whenever sharing is active
- App icon always visible in the launcher
- "Who can see me" screen always available
- Notification when someone is granted or revoked access

## Re-consent

Required when scopes, retention or recipients change materially.

## Not allowed

Silent install, hidden icon, remote enabling of sharing, collecting data before consent.

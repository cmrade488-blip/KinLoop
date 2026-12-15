# v2: Theft and safety

Goal: make KinLoop genuinely useful when a phone is stolen, and add everyday safety features.

## Features

- **Lost mode:** owner (or an allowed helper) switches it on. Frequent tracking, loud ring, lock message, alert to helpers.
- **Remote lock** with a message and contact number
- **Alerts:** SIM change, sudden offline, device powered off, low battery, leaving a place, arriving at a place
- **Last-known location push** on low battery and shutdown signals
- **Location history and trails** with 30-day retention and owner-controlled deletion
- **Places and geofences** (Home, School, Work) with arrive/leave notifications
- **SOS button:** alerts the whole Circle with live location
- **Push notifications** for all alerts with per-user preferences
- **Web admin dashboard:** map, devices, members, audit log, invites

## Server additions

- Alert engine and offline detector worker
- Geofence evaluation (PostGIS)
- Retention worker (history purge)
- Notification preferences
- Signed command envelope with expiry and nonce

## Acceptance criteria

- Lost mode raises update frequency within 60 s of activation
- SIM change alert reaches helpers within 2 minutes of the event
- History older than retention is purged automatically
- Replayed or expired commands are rejected

## Risks

False alarms from geofences and offline detection. Mitigate with hysteresis and grace periods.

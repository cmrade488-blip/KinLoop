# v4: Platform

Goal: grow KinLoop into a full platform.

## Features

- **E2EE chat** (1:1 and Circle) using device keys
- **Trip sharing and ETA**
- **Offline map caching**
- **iOS client** and **full web client**
- **Check-ins** ("I arrived safely")
- **Analytics and crash reporting** (privacy-preserving, opt-in)
- Data export and account deletion tooling

## Acceptance criteria

- Chat messages are unreadable by the server
- iOS and Android feature parity for core flows
- Export produces a complete personal data bundle

## Risks

iOS background location limits, push reliability without FCM on iOS (APNs), scope creep.

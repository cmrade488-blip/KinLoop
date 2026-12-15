# Vision

## Problem

Phones get stolen, lost, and left behind. Families and friends want a trustworthy way to find devices and know their people are safe, without handing their data to a third party or being tracked covertly.

## Solution

KinLoop is a self-hosted, consent-based device-safety platform. Each person owns their device data and decides who can see it.

## Goals

- Help recover stolen or lost phones (last-known location, ring, lock, Lost mode)
- Let people share live location with family and friends, on their terms
- Work for a single person, a person with one trusted helper, or a whole family
- Be fully self-hosted and internally distributed (no Play Store dependency)
- Be a strong security engineering project: signed updates, device-bound keys, E2EE

## Non-goals

- Covert surveillance or stalkerware. KinLoop is always visible and consent-based.
- Tracking people who have not installed the app themselves.
- Reading messages, calls, photos or other content from devices.
- Replacing the OS-level Find Hub / Find My. KinLoop complements it.

## Principles

1. Consent first, visible always
2. Owner controls access
3. Least data, shortest retention
4. Everything auditable
5. Secure by default (TLS, signed commands, signed updates, E2EE later)

## Users

| Persona | Need |
|---|---|
| Solo user | Recover my own phone if stolen |
| Device owner with a helper | Let one trusted person help me when I lose my phone |
| Family member | See my family on a map, SOS, arrive/leave alerts |
| Circle admin | Manage members, invites, roles |
| Maintainer | Ship signed updates, keep the system healthy |

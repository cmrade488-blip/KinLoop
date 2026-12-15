# Realtime

## Transport

WebSocket `wss://api/.../ws` authenticated with access token. Server fans out location and alert events through Redis pub/sub so multiple workers stay consistent.

## Channels

| Channel | Content |
|---|---|
| `circle:{id}` | member location updates, SOS |
| `device:{id}` | status, command results (owner and grantees) |
| `user:{id}` | alerts, grant requests |

## Rules

- Subscription is checked by the visibility service at subscribe time and on every membership or grant change
- Heartbeat every 25 s, client reconnects with backoff
- Messages carry a monotonic sequence to let clients detect gaps

## Adaptive tracking (client)

| State | Interval |
|---|---|
| Moving (>1.5 m/s) | 5 to 15 s |
| Slow or walking | 30 to 60 s |
| Stationary | 5 min or significant-motion trigger |
| Lost mode | 5 to 10 s |
| Battery under 15% | 5 min, plus last-known push |

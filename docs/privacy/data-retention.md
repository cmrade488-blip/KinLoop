# Data retention

| Data | Retention | Notes |
|---|---|---|
| Latest location | Until replaced or sharing paused | Redis plus DB |
| Location history (v2) | 30 days default, owner can shorten or delete | Monthly partitions, purge worker |
| Audit log | 12 months | Owner can view entries about their devices |
| Alerts | 90 days | |
| Commands | 30 days | |
| Chat (v4) | Until deleted by participants | Ciphertext only |
| Revoked device rows | 90 days then anonymised | |
| Account deletion | Hard delete within 30 days | Includes backups on next rotation |

## Controls

- Per-user history length setting
- "Delete my data" and "Export my data" in settings
- Retention worker runs daily and logs counts (no personal data)

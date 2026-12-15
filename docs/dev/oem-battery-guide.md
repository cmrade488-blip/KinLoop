# OEM battery and background guide

Android manufacturers kill background apps aggressively. KinLoop must guide users through exemptions during onboarding.

| OEM | What to do |
|---|---|
| Tecno / Infinix / Itel (HiOS, XOS) | Phone Master or Settings > Battery > App launch: allow auto-start, background activity, no restrictions. Lock app in Recents. |
| Xiaomi / Redmi / Poco (MIUI, HyperOS) | Autostart on, Battery saver > No restrictions, lock app in Recents |
| Samsung (One UI) | Battery > Background usage limits: remove from sleeping and deep sleeping apps, set Unrestricted |
| Oppo / Realme / OnePlus | Allow auto-launch, background activity, disable battery optimisation |
| Pixel / stock | Battery > Unrestricted |

## In-app

- Detect OEM and show the matching steps
- Request ignore battery optimisations
- Show a health card: "Last check-in 3 min ago" so users notice when the service dies
- Link to dontkillmyapp.com for current OEM instructions

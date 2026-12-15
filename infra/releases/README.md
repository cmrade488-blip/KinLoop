# Release hosting layout

```
releases/
  stable/
    manifest.json      # version, versionCode, apkUrl, sha256, signature, minSupported, notes
    kinloop-1.0.0.apk
  beta/
```

APKs are git-ignored. Only the layout is documented here. See `docs/architecture/update-system.md`.

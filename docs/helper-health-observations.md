# Optional helper observations (E09)

This opt-in sidecar gives an organizer limited **helper-reported observations**, not a live health monitor. It is off by default and independent of automatic updates and pilot-channel consent.

In the helper, select the private connection and choose **Start syncing**. After the current check completes, enable **Share limited helper observations for this connection** and confirm the disclosure. The next ordinary sync cycle (including `--once` when consent was previously saved) may publish observations. No additional cloud request, game reload, Discord operation or elevated permission is initiated. Consent is stored locally in `health-report-settings.json`, keyed by a non-exported hash of connection identity, secret and character scope. A changed key or scope requires fresh opt-in; enabling one connection does not enable another.

The version-1 signed `helper-health-v1.json` sidecar contains only the normalized running helper version (or unknown), recorded incoming-feed/upload/game-save timestamps, a schema number and opaque connection-scope binding. Its existing bridge envelope carries the private connection/guild identity needed for verification. Never distribute raw shared-folder packets publicly. Report payloads contain no character names, notes, locations, paths, raw errors, action IDs or credentials. These are self-reports authenticated with the existing connection key, not independent device, package, version or game-import attestation.

Reports are at most 4 KiB and normally published no more than once per five minutes; a changed running version can be reported immediately. Publication requires a valid enabled feed with an approved character intersection. Recorded game-save time is read only from an already-signed upload for an approved character. No helper/private game scanning is added by this report module. Missing or future observations stay unknown; existing online/game-import fields remain UNKNOWN.

A paused helper can revoke an already saved consent without starting syncing first. Turning sharing off immediately prevents future publication and attempts a signed withdrawal for that connection. The organizer picks the newest valid sequence across its provider folders, so an older delayed report does not override a newer withdrawal. At an equal maximum sequence, withdrawal wins over an active copy regardless of provider order. Conflicting active copies remain unknown; identical copies remain usable, and a strictly newer observation can resolve the fork. If withdrawal writing/delivery fails, old observations expire **30 minutes after their signed issue time**. Replayed files cannot extend that time. Organizer disabling/removing the connection, changing its secret or scope also suppresses reports. Raw files may remain in a provider's storage/history; expiry means the report consumer stops using them, not a promise to delete cloud history.

The existing read-only organizer command consumes this evidence:

```text
python epu-discord/helper_fleet.py --config <absolute-private-config> [--json]
```

Output keeps ordinal labels and distinguishes `HELPER_REPORTED`, `WITHDRAWN` and `UNKNOWN`. A displayed version is explicitly helper-reported; source timestamps are separate from the organizer's signed upload/feed observations. No timestamp means online/offline, successful Discord application, successful game import or provider lag. Invalid schema, oversized, tampered, future, expired, cross-connection and revoked reports are ignored without raw error output. The consumer never writes a receipt or initiates a probe.

Implementation is a new `epu-discord/helper_health.py` module imported statically by the helper and organizer. `shared_bridge.py`, its upload payload and the E02 optional timeline/import-observation hook are unchanged. The public source package allowlists and unpublished release-gate module inventory explicitly include the new file. Tests use isolated synthetic folders, signed fixtures and mock GUI widgets only. Actual consent, native UI layout, real provider delivery, packaged execution and live E06 remain **NOT RUN**.

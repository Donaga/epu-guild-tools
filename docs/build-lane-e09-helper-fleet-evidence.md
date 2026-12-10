# E09 helper-fleet evidence lane

Date: 2026-12-10. Partial E09 backend/report candidate; organizer UI and live validation remain pending.

- Branch: `feat/helper-fleet-evidence`.
- Checkout: `C:/Users/Owner/.codex/worktrees/roadmap-multi-helper-tests-fleet/epu-guild-tools`.
- Foundation base: `7098bf7d3aa8e6eae4c83cf26c58948b213dae15`.
- Exact implementation/test head: `67ea95dc303b0e0145078d0bffc57ea0e5158d84`. Later lane-record commits are documentation only; publication head is available from `git rev-parse HEAD`.
- Draft PR: https://github.com/Donaga/epu-guild-tools/pull/134 (base `feat/roadmap-foundation`).
- E02 reference: `a265b186d9c006033bdff6e431d30a66a56a9df8`. Existing bridge protocol matches; no E02 cherry-pick, schema or protocol change.
- Related E07 delivery fixtures: draft PR #127, final head `1e6ab02b7337dd9421b22ee6f53b133ef65d934a`; 25 new checks and 3,093 full-suite checks passed. Exact-head PR workflow 48564797313 passed. E09 does not depend on its code.

## Integration contract

Import `helper_fleet` from the organizer bot module directory. Pass an already authorized, in-memory organizer configuration to `helper_fleet.collect(cfg)`, then optionally render `helper_fleet.format_report(rows)`. There is deliberately no auto-loading CLI, GUI hook, Discord command, scheduler or network send in this candidate. Root owns UI integration.

Rows contain only these safe groups:

- `connection`: ordinal `Connection N` in configuration insertion order; `enabled`; `status`: UNKNOWN, DISABLED or UPLOAD_OBSERVED.
- `online`, `helper_version`, `game_import`: always UNKNOWN with current evidence.
- `upload_at/age`, `game_save_at/age`, `feed_at/age`: signed packet observations and approved saved export timestamp, or null.
- `queued_count`, `oldest_queued_age`, `queue_unknown_age_count`: queue snapshot at signed feed publication, not proof of outstanding game work. The oldest age is among known timestamps; unknown counts remain explicit.
- `receipt`: UNKNOWN, NOT_YET_PUBLISHED or PUBLISHED_FOR_OBSERVED_UPLOAD. This compares the signed feed receipt sequence with the newest approved upload observed locally.
- `probe_at/age`, `probe_reply_at`; `probe_reply`: UNKNOWN, NOT_OBSERVED or PUBLISHED_LOCALLY. Only existing opt-in signed probes are read; matching nonce and non-older reply are required. The organizer cannot prove the helper received that reply.

Timestamps are Unix seconds and ages are integer seconds. Future observation timestamps stay unknown even inside the bridge verifier's clock-skew allowance. Missing, invalid and expired evidence is unknown, never inferred offline. The existing bridge verifier's 24-hour expiration applies; this is not a historical audit store. Latest valid sequence wins across provider folders. Disabled connections expose no retained observations. Report collection does not write or create probes.

Ordinal labels are intentionally not persistent identity keys. For a private UI, the integration owner may correlate configuration order in memory; shareable exports must retain safe ordinal labels. Do not add helper IDs, names, paths, secrets, notes, locations, raw packets, exception strings or probe nonces to this report.

## Validation

- `python tests/test_helper_fleet.py`: PASS, 29 checks using synthetic signed temporary folders.
- Full suite: `python tests/run_all.py`: PASS, 3,097 checks in 100 seconds, including the 29 new checks.
- UTF-8 environment: `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`; interpreter `C:/Users/Owner/AppData/Local/Temp/epu-foundation-tests/Scripts/python.exe`.
- Focused checks cover read-only behavior, config immutability, output redaction, disabled connections, missing/tampered/expired/cross-helper/unapproved uploads, future times, provider ordering, receipt sequence types, probe nonce/reply matching, malformed signed payloads and fixed-label rendering.

## Remaining gates

Root must wire the organizer UI, decide refresh timing, and run combined integration checks. This report observes local filesystem evidence; it cannot prove provider delivery, live online state, game import completion, helper version or Discord application receipts. No new protocol was authorized or introduced to fill those unknowns.

Live WoW, native cloud-provider, packaged GUI and actual Discord checks: **NOT RUN**. No private live config was read, no real provider/Discord operations were exercised, and no merge, deployment, release or installed-addon update occurred. E09 remains partial; this contract is not a complete live helper-fleet workflow.

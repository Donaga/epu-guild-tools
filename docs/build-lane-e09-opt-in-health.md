# E09 optional connection-scoped helper observations

Date: 2026-12-10. Separate source candidate, default-off consent and synthetic validation only.

- Branch: `feat/helper-opt-in-health`; worktree `roadmap-multi-helper-tests-health`.
- Root integration composed through `bf27d4e48644313e18de5d8f8ec9e4d6c5ca97e1`, preserving E02 timeline hooks, root D10 scope/route eligibility, latest native ZIP guards and the actual E09 CLI.
- Core implementation: `00c8507`; current tested source head: `b3733e7e061a71b71a2f2fc7dbeaff09494c5009`.
- Full suite at `42e81fcd55dc8a7bf69b9045c3d5cf86703de6c9`: **5,604 checks PASS in 131 seconds**. Final paused-consent-revocation fix then passed its actual GUI test; all **47 focused report/GUI/CLI checks PASS** again at b3733e7. Exact final-head CI supplies the subsequent full combined check; do not relabel the earlier full-run SHA.

## Delivered path

The helper imports a new `helper_health.py` module statically. GUI consent is explicit, default off, saved separately from update preferences and bound to connection identity/key/character scope. The ordinary helper sync path and --once consumer use that persisted consent. New key/scope requires fresh consent. No shared-folder read/write is performed by the report publisher when consent is off. A paused helper can revoke its previously saved consent without starting sync.

The optional version-1 signed sidecar contains a normalized running helper version and bounded recorded feed/upload/game-save timestamps, with opaque scope binding. Existing bridge-envelope identity/signature is retained; no shared upload payload or shared_bridge implementation was changed. The read-only organizer CLI labels values HELPER_REPORTED, WITHDRAWN or UNKNOWN. Online state, successful game import, Discord application and provider lag are not inferred. Unknown version remains unknown even when recorded source times are available.

Opt-out stops future reports and attempts a signed withdrawal. Newest valid sequence across provider folders suppresses delayed old reports; a failed/undelivered withdrawal leaves observations usable for at most 30 minutes after signed issue time. Raw provider history is not claimed deleted. Reports are at most 4 KiB and normally five minutes apart. Cross-connection, rotated/revoked, tampered, malformed, future and expired evidence is ignored. See `docs/helper-health-observations.md` for exact scope and privacy boundaries.

## Tests and integration

- 31 signed pipeline/independence/privacy/expiry tests; 11 actual Tk callbacks through inert widgets; 5 real organizer CLI subprocess checks, all isolated temporary fixtures.
- Existing fleet/CLI50 and pilot-consent7 checks pass; consent settings do not overwrite updater preferences.
- Latest source-package suite38 passes with explicit BOT and HELPER_SHARED allowlist entries. Static helper import ensures the existing epu-discord PyInstaller search path sees the module; no new frozen executable was built or run here.
- Root's SyncTimeline.lua/UI and GatheringRouteEligibility.lua inventory entries plus refined D10 requirements are preserved. The only additional profile source path is epu-discord/helper_health.py; root retains final matrix/ledger snapshot-hash review.
- E02 shared_bridge.py, epu_core.py and import_evidence.py match the root integration; no lane-owned edits. Native updater release-flag work in app_update.py is also untouched. The expected packaging merge overlap was resolved by retaining the owner's latest source/checks and applying only the health-module allowlist additions.

E11 handoff remains separate: profile PR189 head9fb255e CI48589145231 success; packaging consumer PR191 final4d9d4db CI48589534006 success. Clean workflow wiring commit9aa5eb4 can be applied after root's newer packaging prerequisites without replacing their guards.

**Live E06, real consent/private configuration/provider data, native UI layout, actual cloud roundtrip, packaged execution, Discord sends, workflow dispatch, publishing, promotion and deployment remain NOT RUN.** This completes a reviewable optional report source pipeline, not a live fleet-health workflow.

Draft PR: https://github.com/Donaga/epu-guild-tools/pull/197. Initial publication head: 2b2f41d0c77f12a6eaa6ecbc697e06b84a09094a. Subsequent publication-record commits are documentation only.


## Final malformed-input hardening

Source head 2e691b335cab6bbf52225aeddfef1453ca75de8b adds deep-JSON and oversized-timestamp rejection/isolation. All 50 focused checks PASS (34 signed-report tests, 11 actual GUI callbacks, 5 real CLI cases). The full 5,604-check result above remains tied to its original source; exact-head CI checks the final composition. Root's independent craft-material quantity/projection review remains outside this lane; no epu_core material sections or request authority were edited.


## Equal-sequence provider-order repair

Independent native review found active/withdrawn reports at the same maximum sequence could depend on folder order. Source dae0df00c008e0a1edef6b2a53297912d1a29404 fixes the consumer: withdrawal dominates an equal-sequence active copy; divergent active copies remain unknown; identical copies remain usable; strictly newer observations can resolve a fork. Five actual signed two-folder regressions cover both provider orders. All 55 focused checks PASS (39 report, 11 GUI, 5 CLI). Prior publication950fcad passed CI48593614292 before this additional fix; final CI must be checked at the new head.


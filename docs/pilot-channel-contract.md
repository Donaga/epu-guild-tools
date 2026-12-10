# E11 opt-in pilot channel: verified contract, runtime deferred

This document records the initial design and local verification contract. The subsequent [workflow implementation](pilot-release-workflow.md) adds guarded build and metadata-only promotion source; the runtime opt-in lives in a separate candidate. No workflow has been deployed or dispatched. It does not enable a pilot updater, change stable selection, publish a release, promote assets or execute downloaded binaries. E06 live evidence remains a promotion gate.

## Observed source constraints

At foundation `ebe06b9e28863b3e058a6b855b07ff331b51bd8c`:

- `sync-helper/app_update.py` selects `/releases/latest`, rejects drafts and prereleases in `release_asset`, and requires numeric `major.minor.patch` versions. It verifies the official asset URL, SHA-256 and size; checks package contents/version; performs a health check; and retains startup rollback/failed-version handling. No pilot opt-in preference or user control exists.
- `.github/workflows/release.yml` runs on `release: published`, builds helper/addon/companion/updater artifacts, and has no prerelease condition around its CurseForge step. `tools/curseforge_upload.py` explicitly uses `releaseType: release`. A pilot must not be published through this unchanged path when publisher credentials are configured.
- That workflow builds artifacts for publication. It has no reviewed promote-existing-artifacts job that proves previously tested bytes were retained. Rebuilding, even from the same source and version, does not prove binary identity.
- Addon updater and bot release paths use the existing latest-release flow. A helper-only switch would not establish a coordinated fleet pilot or safe publisher behavior.

These are source observations, not results of publishing a test release. No release endpoint, credential, binary or live provider was exercised.

## Required future implementation

1. **Explicit opt-in:** stable is the default for missing/invalid preferences. A local user action and clear confirmation must enable pilot selection for that installation. Organizer config, a guild message or a provider file must not silently enable it. Returning to stable stops future pilot selection; it must not auto-downgrade an already installed newer pilot. Existing failure rollback is preserved independently.
2. **Release separation:** create a reviewed staging/pilot path that does not trigger stable/CurseForge distribution. A future pilot selector may consume only explicitly designated official prereleases after opt-in, with the same URL/digest/size/package/health checks. Drafts are never installable. Validate supported version/tag rules before introducing suffixes; the current helper parser rejects `-rc` tags.
3. **Build once:** retain immutable, reviewed assets identified by source commit, release/tag identity, asset IDs, names, sizes and SHA-256. A new binary is a new candidate requiring renewed checks. Version numbers or source commits alone do not establish identical artifacts.
4. **Verify and pilot:** record automated package/updater checks, a small consented pilot, E06 live-client results, migration/private-backup recovery and rollback results against those exact artifacts. Access-denied health checks fail the candidate; do not disable protection or run a blocked binary through another route.
5. **Promote the same bytes:** a separately reviewed promotion action must use retained assets, re-download/read them, compare identity, and verify post-publication asset IDs/digests without rebuilding or overwriting a version under the same claim. Prevent the current build-on-publication workflow from rebuilding on promotion first. Stable/CurseForge publication is an explicit release action after all gates, never a consequence of this tool succeeding.
6. **Audit:** record opt-in scope, exact artifact identity, promotion approval and live evidence privately as appropriate. Keep credentials, account paths and personal data out of public bundles. Rollback copies and existing settings remain outside versioned app directories.

## Read-only artifact identity check

The candidate adds a local comparison tool, independent of the updater and publisher:

```powershell
python tools/check_pilot_promotion.py --pilot-dir C:/Artifacts/pilot --candidate-dir C:/Artifacts/candidate --version 0.44.0
```

Use two distinct, explicitly selected local snapshots. Each must contain exactly five files for the same numeric version: `EPUGuild-<version>.zip`, `epu-discord-<version>.zip`, `EPU-Updater-<version>.zip`, `EPU-Sync-Helper-<version>.zip`, and `release.json`. No extra config, nested directory, missing asset, linked path or empty/oversized asset is accepted. Keep generated reports outside those directories.

The command reads bounded streams and compares the entire inventory, sizes and SHA-256 hashes, including metadata bytes. Output uses known asset names and hashes, without local paths or content. Mismatch returns nonzero with a fixed error. It does not extract archives, execute a helper, write files, download, authenticate provenance or approve/publish a release. A successful result explicitly says `live_acceptance: NOT_ESTABLISHED` and `publication: NOT_PERFORMED`.

A byte-identical malicious or untested pair can still pass identity; authenticity, package validation, E06 and operational acceptance are independent requirements. Freeze artifact snapshots during comparison and verify the actual release objects again at any later promotion; this local check is not an immutable remote receipt or a race-proof publishing transaction.

## Evidence and remaining gates

Fixture tests exercise actual comparison CLI success/failure, same-size changed bytes, missing/extra assets, changed metadata, version mismatches and read-only behavior. Additional tests call the existing updater to prove stable exclusion of prereleases/drafts and rejection before download/health execution, with network and executable behavior replaced by inert fixtures. Existing updater rollback checks are retained and run separately.

A runtime pilot-channel selector, persisted opt-in UI, guarded publishing/promotion workflow and live validation are **NOT IMPLEMENTED/NOT RUN** here. They are deferred because the current release pipeline cannot safely support the requested promotion contract without coordinated release-owner changes. This draft provides reviewable prerequisites and a byte-identity verifier, not a completed pilot channel.

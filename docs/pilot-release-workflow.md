# E11 pilot build and byte-preserving promotion candidate

This source implementation supersedes the workflow deferral in the initial [pilot contract](pilot-channel-contract.md). It has not been deployed or dispatched. No release or stable-promotion evidence has been created during development.

## GitHub behavior verified from primary docs

GitHub's [Actions release event documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#release) says `published` covers stable and prerelease publication, including prereleases published from drafts; `prereleased` alone misses that draft path. The build workflow therefore subscribes to `published` and explicitly requires `prerelease == true` and `draft == false` before any build job.

The [release REST API](https://docs.github.com/en/rest/releases/releases#update-a-release) supports changing `prerelease` and `make_latest` on an existing release. Prereleases cannot be latest. The implementation does not assume that changing a prerelease to stable emits another build event: promotion has its own explicit workflow and changes only metadata of the retained release. Even if a stable publication event is delivered, the build guard skips it.

## Pilot build path

A future authorized release owner first merges/reviews source and uses a plain tag `vX.Y.Z` whose numeric version exactly matches `EPUGuild/EPUGuild.toc`. This retains the existing helper version parser and health metadata. Publishing that tag as a **prerelease** triggers the guarded build. Publishing directly as stable no longer builds or attaches assets through this workflow.

Preflight requires the release flag, tag/source version and checked-out source commit to match. Updater checks, Windows helper packaging/startup checks, the full suite and addon packaging validation run before attachment. The helper, addon, companion, updater and release.json are built once from that tag. The attach helper rechecks the actual GitHub release and source tag, refuses any existing assets, uploads without clobbering, verifies official digest/size/asset IDs against local bytes, then attaches `pilot-manifest.json` binding those five payload assets to the source commit and release ID. The runtime pilot selector must require this verified manifest; an incomplete publication is not an installable pilot.

The pilot workflow has **no CurseForge credentials or upload step**, and never marks a release latest. It cannot silently replace a failed/incomplete candidate by rebuilding the same release: reruns with existing assets stop for explicit release-owner review. Use a new reviewed candidate/version when bytes change; do not present a rebuild as the same tested binary.

## Stable promotion gate

`.github/workflows/promote-pilot.yml` is explicitly dispatched on `main` with the existing tag and confirmation `PROMOTE`. It declares environment `stable-release`; administrators must configure required reviewers and protect main/tags before deployment. Those repository settings were not inspected or changed here. Code independently requires a reviewed evidence file at `docs/release-evidence/vX.Y.Z.json` from the checked-out main branch; there is no bypass for missing/NOT RUN/FAIL evidence.

The human-reviewed JSON must have:

- `schema: 1`, `simulation: false`, exact `tag`, `source_commit`, `release_id` and `assets` copied from the retained pilot manifest.
- `manifest_sha256` equal to the official pilot-manifest asset digest.
- Exact `excluded_scopes` and `review_checks` as described below; live checks, documentary review and unsupported scope are distinct.
- Nonempty `reviewed_by` and `evidence_reference`, and an ISO timestamp `recorded_at` with timezone that is not in the future.
- `gate_profile` exactly copied from the manifest, including the registered profile ID, canonical profile SHA-256, source-inventory SHA-256 and required-check list. Missing, unknown or altered bindings fail closed.
- `live_checks` with **PASS** for every check in that bound profile. The 0.44 candidate uses [roadmap-0.44-v1](release-gates/roadmap-0.44-v1.json): 58 supported roadmap live gates plus rollback, exact-version adapters, mixed-client protocol, large-font UI, native calendar, unsent mail, provider roundtrip and packaged helper startup. The eight foundation checks alone cannot authorize promotion. The [foundation live checklist](live-client-smoke-tests.md), [full candidate ledger](roadmap-status-2026-12.md) and profile definitions specify observations and remaining blockers; simulations, unsupported capabilities and NOT RUN do not become PASS.

No valid evidence file is supplied in this candidate. Reviewers must record actual results for the exact pilot artifacts and merge that record through normal protected-main review. This is a human evidence gate, not a claim that software can independently prove a test happened; account holders who can bypass branch protection or manually edit GitHub releases remain outside this workflow's enforcement.

Promotion downloads the existing manifest and every retained payload into fresh local directories, verifies digest/size/IDs/source against reviewed evidence, then rechecks the release immediately before mutation. It calls only the existing release's metadata PATCH (`prerelease=false`, `make_latest=true`); it does not build, retag, rename, replace or upload an asset. It verifies the same IDs/hashes/source after mutation and writes an audit receipt. A failure after mutation stops subsequent distribution and requires release-owner review; it does not claim an atomic cross-service rollback.

The promotion job uses a shared `stable-promotion` concurrency group across tags, with cancellation of running jobs disabled; per-tag workflow concurrency also excludes a simultaneous pilot build. This follows [GitHub job concurrency semantics](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency). Manual/API changes outside these workflows are not serialized. Promotion must advance the current stable numeric version and rechecks latest before mutation. CurseForge notes are fetched from the exact pilot source commit. Only the promotion workflow has a CurseForge step. It rechecks stable state and retained local bytes, runs addon package validation, and passes the same downloaded addon ZIP to the uploader. The uploader requires a stable promotion receipt matching the ZIP hash/size; it never rebuilds the ZIP. Missing CurseForge credentials skip that external service as before. This task has not accessed credentials or exercised either publisher.

## Remaining operational gates and integration

- Integrate the separate runtime/UI pilot opt-in candidate to let consenting helpers receive manifest-bound pilots; stable users remain on the existing latest-release endpoint.
- Configure `stable-release` reviewers and branch/tag protections, ensure the workflow token has the required repository Contents permission, and review GitHub release mutability policy. An API denial fails closed; it is not bypassed.
- E06 live results, consented pilot observations and any additional version-specific checks must be recorded before stable promotion. They remain **NOT RUN** here.
- Source-level workflow YAML parsing and fixture API tests cannot prove a deployed GitHub environment. Actual workflow dispatch, packaged live execution, publication, promotion and CurseForge upload remain **NOT RUN**.

The shared-folder game protocol and private helper connection settings are unchanged. This candidate modifies release automation and its guard code only; the runtime selection/UI changes are in a separate PR.

## Versioned scope review and partial attachment

The registered profile is selected by exact numeric candidate tag; there is no fallback for unknown versions. Preflight and attachment compare the profile's reviewed source-module inventory with the candidate checkout before upload. Added or removed addon, companion, helper, updater, tooling or workflow modules block the old scope. The profile snapshots the full ledger's requirements and provenance hash; its canonical JSON digest binds every definition to the release manifest and evidence. Review a new immutable profile ID and update the registry when candidate version/scope changes; do not automatically regenerate scope in CI. Changes within existing modules still require exact-source review and fresh evidence for the bound candidate commit.

Promotion validates the registered archived profile and its exact binding; it does not compare a newer main branch's module inventory against an older pilot. All required live gates must pass on the actual scoped candidate. The profile separately requires E12 documentary review as `review_checks: {"E12": "REVIEWED"}`. `excluded_scopes` must exactly preserve the profile reasons for the unsupported C09 runtime adapter and D10 third-party Routes adapter; D10 implemented EPU route behavior still requires live evidence. No excluded capability may be added to `live_checks` as a fabricated PASS. See the [expanded matrix](live-client-roadmap-matrix.md). Required supported capabilities without execution evidence remain promotion blockers; this candidate deliberately supplies neither a bypass nor a fabricated live report. A future narrower release requires an explicit reviewed profile/code policy change, never a hand-edited manifest or omitted evidence key. Existing stable updater selection is unchanged.

An interrupted asset upload can leave a partial prerelease. Keep it prerelease and stop distribution. Preserve the failed run's build artifact and local hashes, source/tag SHA, release ID and the uploaded asset IDs/names/sizes/digests in a private operator audit. Compare retained bytes without executing packages. The current attach tool deliberately refuses every nonempty release, even if the existing bytes appear correct; it provides no automatic resume, overwrite, deletion, clobber or rebuild repair. An incomplete manifest is not an installable pilot and cannot promote. Release owners must review the failed candidate and use a new version/tag/profile for a replacement; do not relabel rebuilt bytes as the tested artifact. No partial-attachment repair or audit was performed against GitHub here.

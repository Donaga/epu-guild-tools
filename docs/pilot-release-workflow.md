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
- Nonempty `reviewed_by` and `evidence_reference`, and an ISO timestamp `recorded_at` with timezone that is not in the future.
- `live_checks` with **PASS** for each foundation E06 group: `A01`, `A02`, `A03`, `B01`, `B03`, `C01`, `E01`, and `rollback`. The referenced [live-client checklist](live-client-smoke-tests.md) defines the actual observations; simulations cannot be recorded as live passes. Additional feature coverage remains required by release review.

No valid evidence file is supplied in this candidate. Reviewers must record actual results for the exact pilot artifacts and merge that record through normal protected-main review. This is a human evidence gate, not a claim that software can independently prove a test happened; account holders who can bypass branch protection or manually edit GitHub releases remain outside this workflow's enforcement.

Promotion downloads the existing manifest and every retained payload into fresh local directories, verifies digest/size/IDs/source against reviewed evidence, then rechecks the release immediately before mutation. It calls only the existing release's metadata PATCH (`prerelease=false`, `make_latest=true`); it does not build, retag, rename, replace or upload an asset. It verifies the same IDs/hashes/source after mutation and writes an audit receipt. A failure after mutation stops subsequent distribution and requires release-owner review; it does not claim an atomic cross-service rollback.

The promotion job uses a shared `stable-promotion` concurrency group across tags, with cancellation of running jobs disabled; per-tag workflow concurrency also excludes a simultaneous pilot build. This follows [GitHub job concurrency semantics](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency). Manual/API changes outside these workflows are not serialized. Promotion must advance the current stable numeric version and rechecks latest before mutation. CurseForge notes are fetched from the exact pilot source commit. Only the promotion workflow has a CurseForge step. It rechecks stable state and retained local bytes, runs addon package validation, and passes the same downloaded addon ZIP to the uploader. The uploader requires a stable promotion receipt matching the ZIP hash/size; it never rebuilds the ZIP. Missing CurseForge credentials skip that external service as before. This task has not accessed credentials or exercised either publisher.

## Remaining operational gates and integration

- Integrate the separate runtime/UI pilot opt-in candidate to let consenting helpers receive manifest-bound pilots; stable users remain on the existing latest-release endpoint.
- Configure `stable-release` reviewers and branch/tag protections, ensure the workflow token has the required repository Contents permission, and review GitHub release mutability policy. An API denial fails closed; it is not bypassed.
- E06 live results, consented pilot observations and any additional version-specific checks must be recorded before stable promotion. They remain **NOT RUN** here.
- Source-level workflow YAML parsing and fixture API tests cannot prove a deployed GitHub environment. Actual workflow dispatch, packaged live execution, publication, promotion and CurseForge upload remain **NOT RUN**.

The shared-folder game protocol and private helper connection settings are unchanged. This candidate modifies release automation and its guard code only; the runtime selection/UI changes are in a separate PR.

# E11 versioned live-gate profile lane

Date: 2026-12-10. Source gate implementation only; no release operations.

- Branch: `fix/pilot-live-gate-profile`, isolated `roadmap-multi-helper-tests-gates` worktree.
- Reviewed integration base: `597957f71d90de06914d2e5b05a0d3ba711f13e0`.
- Exact tested head: `a422a4e4495db69d09aa0a652c3464d29b5822b7`.
- Full suite: **5,230 checks PASS in 102 seconds**. The first run on older base525f61e had known fulfillment/readability failures; this branch was rebased onto root's fixes, then the entire suite passed.
- Focused profile/workflow/composed tests: **74 checks PASS** (13 profile, 53 workflow, 8 publisher/runtime). New profile tests cover missing/unknown/reduced bindings, module inventory drift, changed definitions, insufficient foundation evidence, hidden exclusions and separate documentary review. Partial attachment never gains overwrite/rebuild retry.

## Scope and binding

`tools/pilot_gate_profiles.py` registers exact tag v0.44.0 to `docs/release-gates/roadmap-0.44-v1.json`. The profile snapshots root's expanded live matrix and ledger with hashes, contains 66 required live gates, E12 documentary review separately, and explicit excluded C09 runtime/third-party Routes reasons. Supported D10 EPU route behavior remains a live gate. No excluded/unsupported capability may be fabricated as PASS. Required evidence is exact, not an eight-foundation-check fallback.

Preflight/attachment compare reviewed module paths across addon, companion, helper, updater, tools and workflows. Added/removed source modules require renewed profile review before upload. The manifest binds canonical profile hash, profile ID, source-inventory hash, live checks, documentary review IDs and exclusions; promotion requires evidence to match that exact binding. Existing stable selection, checksum, health and rollback are unchanged. The profile is a draft until reviewed pilot publication; after publication do not mutate its meaning under the same ID.

The all-60 matrix is root-owned `docs/live-client-roadmap-matrix.md`; it was included in base597957f. Requirements are copied into the versioned profile so later progress-ledger editing does not silently alter an already-bound candidate. Existing source content changes still require review and new exact-commit/artifact evidence; module-path matching alone is not code attestation.

## Integration and operational gates

This includes PR179's eight composed artifact checks with the newly required profile evidence fields; do not reintroduce the older fixture without those fields. Root owns optional source integration, E02 shared_bridge and actual UI. No shared bridge changes were made. Later modules, including the independent packaging builder and E09 optional report, must be deliberately included in the draft profile inventory with their scope reviewed; a stale inventory fails closed.

Partial attachment audit/recovery is documented in `docs/pilot-release-workflow.md`: preserve retained run/source/asset identity evidence, keep the incomplete release prerelease, do not overwrite/rebuild/delete assets as a retry, and use a new reviewed version/profile for replacement. No actual partial release was inspected or repaired.

E09 remains separate: PR134 remote head `9571e2fd093c051be3d1dff1a1fb2a20eb10e047` and exact-head CI run48572595315 were reverified successful. Its CLI implementation is `e830fd9e8e0797707dc1d05055b1a06649169678`; the existing 50 signed-fixture checks pass. No duplicate CLI or real private-config read.

**All E06/live, actual pilot, provider/Discord, packaged execution, workflow dispatch, stable promotion, publication and deployment gates remain NOT RUN.** No genuine live evidence file is supplied. A fixture record exercises rejection/success paths but is not live acceptance.

Draft PR: https://github.com/Donaga/epu-guild-tools/pull/189. Initial publication head: ef828c132d24e6dc2b473e20cb555fa853e34c95. Follow-up commits recording publication do not change tested source.


## Explicit draft scope refresh

PR CI run48588447719 correctly rejected new source modules in its merge candidate. Reviewed root integration3a97830 adds KitBuilder/KitBuilderUI, RestockTargets/RestockTargetsUI and ReviewedRequests; their B10/B12 live requirements already exist in the bound profile. This commit explicitly includes those five module paths without waiving any gate. The v1 profile is still an unpublished draft; no existing pilot manifest is relabeled. No automatic inventory refresh is installed in CI.

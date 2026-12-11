# Verified craft-material consumer tests and narrow B12 clarification

Draft PR: https://github.com/Donaga/epu-guild-tools/pull/205, stacked on producer PR #203 (`fix/verified-craft-materials`). Branch: `test/craft-material-consumers`; isolated worktree: `roadmap-restock-craft-contract/epu-guild-tools`.

## Exact committed evidence

- Latest clean producer tested: `c2ca5202b9f4e468afc70621f741b25361f6cf72`, including the final crafter metadata and oversized-number guards.
- Exact corrected B12/test source: `e6fa1d19a4428bcea5ca9901d6f34171de66c25e`. Validation used an isolated `git archive` of the producer's committed EPUGuild/tests/epu-discord trees, overlaid with exact committed RestockTargets.lua, RestockTargetsUI.lua and test_craft_material_consumers.py blobs from this candidate. No working producer files were used or modified.
- The published candidate remains based on `dbb8cd2963eca0af6ca7d94e4e703f6fdd70f45b`; no published history was rewritten. The committed-tree composition above verifies compatibility with the newer producer.
- Focused original two-file correction: `7a240793401aa5094e0ff4dc723fa50a6098e9ed` (same patch as earlier `be938faf`; do not apply both). Focused reason-guidance follow-up: `e6fa1d19a4428bcea5ca9901d6f34171de66c25e`.
- `python tests/run_all.py craft_material`: **276 checks passed** (160 independent consumer, 39 context, 5 performance, 72 producer material checks).
- `python tests/run_all.py restock`: **64 checks passed** (20 kit consumer, 44 restock checks).
- Guide catalog and `git diff --check` passed on this lane. These are bounded lane checks, not the producer's full-suite count.

The following documentation-only commit changes no runtime/test source. Earlier exploratory and dbb8cd2 checkpoint results are superseded by the exact committed composition above. Final corrected-head CI is pending publication.

## Independent consumer contract

The new `tests/test_craft_material_consumers.py` loads the real addon modules and uses synthetic public data only. Known fixtures call `ObserveCraftOutput` and `AddPublishedOutputEvidence`; the client context comes through a controlled GetBuildInfo API installed before addon initialization. The exported source context, proof context and current API observation must agree.

Five requested output items with observed fixed yield four require two fresh crafts, six units of the paired three-unit reagent and four units of the paired two-unit reagent. Global mats and market mq are deliberately contradictory and do not influence this calculation. Partial output delivery changes the ceiling from the remaining output quantity. Existing output, supplied materials and actual consumption are not inferred.

Real B06 ledgers combine craft-material and direct-request deductions once. Real B10 material kits subtract recipient carried/outstanding quantities once. B12 adds only the selected kit's additional missing demand to its existing ledger/history formula. Craft output never becomes material-consumption history, and changed partial output invalidates a captured proposal.

Legacy/omitted/variable/optional/ambiguous/incomplete proof, wrong guild/character/profession binding, stale scan timestamp, unconfirmed source, absent/failing GetBuildInfo, mismatched build/interface/project and conflicting same-output profession evidence remain unknown through every consumer. Bank stock exposes uncertainty, kits allocate zero and restock Apply refuses. Agreeing paired evidence across professions can remain exact without treating market aggregates as proof.

Canonical guild/private/outbound/inventory snapshots verify read-only previews and refused actions. The new fixture performs no successful policy Apply, request Commit, inventory move or Send. Actual UI handlers verify uncertainty warnings, labels and refusal behavior; these are simulated UI tests, not live-client validation.

## Authorized narrow B12 correction

Root separately authorized changes only in RestockTargets.lua and RestockTargetsUI.lua after the independent fixture exposed a presentation issue. Numeric suggestions previously reflected known demand even when unresolved craft demand made the full target unknown.

A report now marks the baseline partial when ledger.availabilityKnown is false or unknownMaterials is nonempty. Its numeric baseline and formula remain unchanged. The summary explicitly says **Partial known-demand baseline** and **Full target UNKNOWN**. Confidence gives the unresolved craft reason priority over retained delivery history. Apply preserves the precise reason. Missing/outdated/unshared scan or client proof receives rescan/refresh guidance. Other reasons, including variable output, optional ingredients, ambiguous or conflicting recipes, receive manual exact-requirements review with the crafter; these messages do not promise that rescanning resolves the uncertainty. Both edited quantity fields remain intact after refused actions. Known-case wording, formulas and existing policy behavior are preserved. There is no new approval flow or speculative material quantity.

Only four files differ from the producer: these two authorized B12 runtime files, the new independent test file and this lane document. No Data, Bank, BankLedger, bridge, bot, shared UI/navigation or producer-owned files were edited.

## Root composition and remaining gates

Compose on the committed producer above and retain the new consumer fixture in normal discovery (`tests/run_all.py` already discovers it). No new TOC, schema, protocol or launcher hook is required. This PR remains draft. No merge/release/deployment was performed.

Live-client layout, real source scans, remote policy sync, live inventory/mail and private data checks remain **NOT RUN**. The fixtures demonstrate offline contract behavior; they do not complete a live workflow.

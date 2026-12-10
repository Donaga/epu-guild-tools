# Verified craft-material consumer tests and narrow B12 clarification

Draft PR: https://github.com/Donaga/epu-guild-tools/pull/205, stacked on producer PR #203 (`fix/verified-craft-materials`). Branch: `test/craft-material-consumers`; isolated worktree: `roadmap-restock-craft-contract/epu-guild-tools`.

## Exact committed evidence

- Final producer: `dbb8cd2963eca0af6ca7d94e4e703f6fdd70f45b`, observed clean in the producer checkout. This includes the material implementation, root integration and final malformed-source guards.
- Exact tested candidate: `f99d8bb8832d5e4256f7b75dd1814ddb9c5dd202`, based directly on that committed producer. The following documentation-only commit changes no runtime/test source.
- Focused two-file B12 commit: `7a240793401aa5094e0ff4dc723fa50a6098e9ed`. This is the same patch as the earlier local handoff `be938faf60ea298c1ee3efff5fa981b2fe84e558`, rebased onto the final producer. Do not apply both.
- `python tests/run_all.py craft_material`: **254 checks passed** (148 independent consumer, 29 context, 5 performance, 72 producer material checks).
- `python tests/run_all.py restock`: **64 checks passed** (20 kit consumer, 44 restock checks).
- `python tools/build_guide_catalog.py --check`: passed. `git diff --check`: passed.

These are the bounded checks actually run by this lane on the exact final producer, not an attribution of the producer's previous full-suite count. Earlier exploratory copies/results are superseded by this committed-source rerun. CI is pending publication of the final documentation head.

## Independent consumer contract

The new `tests/test_craft_material_consumers.py` loads the real addon modules and uses synthetic public data only. Known fixtures call `ObserveCraftOutput` and `AddPublishedOutputEvidence`; the client context comes through a controlled GetBuildInfo API installed before addon initialization. The exported source context, proof context and current API observation must agree.

Five requested output items with observed fixed yield four require two fresh crafts, six units of the paired three-unit reagent and four units of the paired two-unit reagent. Global mats and market mq are deliberately contradictory and do not influence this calculation. Partial output delivery changes the ceiling from the remaining output quantity. Existing output, supplied materials and actual consumption are not inferred.

Real B06 ledgers combine craft-material and direct-request deductions once. Real B10 material kits subtract recipient carried/outstanding quantities once. B12 adds only the selected kit's additional missing demand to its existing ledger/history formula. Craft output never becomes material-consumption history, and changed partial output invalidates a captured proposal.

Legacy/omitted/variable/incomplete proof, wrong guild/character/profession binding, stale scan timestamp, unconfirmed source, absent/failing GetBuildInfo, mismatched build/interface/project and conflicting same-output profession evidence remain unknown through every consumer. Bank stock exposes uncertainty, kits allocate zero and restock Apply refuses. Agreeing paired evidence across professions can remain exact without treating market aggregates as proof.

Canonical guild/private/outbound/inventory snapshots verify read-only previews and refused actions. The new fixture performs no successful policy Apply, request Commit, inventory move or Send. Actual UI handlers verify uncertainty warnings, labels and refusal behavior; these are simulated UI tests, not live-client validation.

## Authorized narrow B12 correction

Root separately authorized changes only in RestockTargets.lua and RestockTargetsUI.lua after the independent fixture exposed a presentation issue. Numeric suggestions previously reflected known demand even when unresolved craft demand made the full target unknown.

A report now marks the baseline partial when ledger.availabilityKnown is false or unknownMaterials is nonempty. Its numeric baseline and formula remain unchanged. The summary explicitly says **Partial known-demand baseline** and **Full target UNKNOWN**. Confidence gives the unresolved craft reason priority over retained delivery history. Apply returns that reason with concrete request-review/rescan/refresh guidance. Both edited quantity fields remain intact after refused actions. Known-case wording, formulas and existing policy behavior are preserved. There is no new approval flow or speculative material quantity.

Only four files differ from the producer: these two authorized B12 runtime files, the new independent test file and this lane document. No Data, Bank, BankLedger, bridge, bot, shared UI/navigation or producer-owned files were edited.

## Root composition and remaining gates

Compose on the committed producer above and retain the new consumer fixture in normal discovery (`tests/run_all.py` already discovers it). No new TOC, schema, protocol or launcher hook is required. This PR remains draft. No merge/release/deployment was performed.

Live-client layout, real source scans, remote policy sync, live inventory/mail and private data checks remain **NOT RUN**. The fixtures demonstrate offline contract behavior; they do not complete a live workflow.

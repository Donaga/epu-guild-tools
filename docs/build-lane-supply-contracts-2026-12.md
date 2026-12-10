# D12 supply-contract candidate — 2026-12-10

- Draft PR: https://github.com/Donaga/epu-guild-tools/pull/196
- Branch/worktree: `feat/supply-contracts`, `C:/Users/Owner/.codex/worktrees/roadmap-guide-coverage-supply-contracts/epu-guild-tools`.
- Implementation commit: `0e6de3a0d9d070d4d14048fa1b07dda473a5142c`.
- Reviewed composition/code-test head: `1f2c8a922d63a34c18ba3af46cfa36a2a2f5b908`.
- Focused PR base: `feat/supply-contracts-reviewed-base` = root `bf27d4e48644313e18de5d8f8ec9e4d6c5ca97e1`.
- Original dependency composition `f6a1a5b0b449a1ca946a279d27ebdf2ed7730ab8`: root525f61e + B12 352bdc3434408bda2d123e8e9ed8e7c2250ddf3d + B10 59efbc9c36c8ed117108fd3ce3da18a4b2642459. Existing guarded `ns.Send` from8772045 is included.

## Implemented and tested

Independent `/epu supplies` window: actual B12 proposal review; explicit officer contract creation; own-character quantity promises/withdrawal; receipt/proof selection; explicit verification/revocation/completion/cancellation; private C07 reminder preferences; explicit paged refresh and eligible-record reshare. No stock mutation/reservation/payment, automatic request/kit commit, or delivery inference from preparation, handled status or stock differences.

Exact protocol/authority/limits are in [guild-supply-contracts.md](guild-supply-contracts.md). No new kind: versioned `D.supply` c/p/v/q delegates prior `MergePlanning`, leaving actual `ns.comm.D` owner **Sync.lua**. Registry tests verify this. Members alone author/repair their own pledges; current officers may relay c/v as current attestations, never historical signatures. Unknown offline authors/old clients, partial pages and missing/pruned receipt coverage remain unknown. Reliable queue guards protect broadcasts, queries and replies. Terminal records prevent cancellation/revocation resurrection; identity/revision conflicts are quarantined. No CASUAL_FIELDS/snapshot/digest/helper-export schema addition.

## Evidence

- `tests/run_all.py supply`: **96 checks PASS** (39 transport/repair +57 model/actual UI callbacks), rerun after composing rootbf27d4e.
- `tests/run_all.py protocol`: **45 checks PASS** (18 boundaries +27 registry).
- Actual B10/B12 dependency tests passed in full runs; no kit stub is used by D12 creation tests.
- Final CI code-head job149313571633: **5,580 checks PASS in71s**, with exactly three failing suites: `test_pilot_artifact_contract.py`, `test_pilot_gate_profiles.py`, `test_pilot_release_workflow.py`. Every failure is `ValueError: Candidate modules changed; review a new live-gate profile`. Workflow logs were read through the dedicated GitHub job-log tool, not inferred from badge state.
- Local reviewed composition run:5,560 PASS/112s plus the same three gate failures and one isolated-runtime import failure in `test_helper_fleet_cli.py`. The embedded runtime lacked the CLI sibling import path (`ModuleNotFoundError: shared_bridge`); fixing only its local `_pth` made **all21 CLI checks pass**. CI CLI passes with its normal runtime; no helper source change made.
- Old composition full run:5,336 PASS/92s plus two pre-existing failing suites (`test_fulfillment_queue.py`: two obsolete unbound-claim assertions; `test_readability.py`: old font-visit count). Both reproduced on untouched f6a1a5b extracted into a disposable directory, and both pass after rootbf27d4e. They are not current blockers.
- Live client, real guild transport, layout acceptance, actual officer delivery workflow and full guild coverage: **NOT RUN / NOT ESTABLISHED**. Simulated tests do not satisfy those gates.

## Exact remaining root integration hooks

1. **Source scope approved by root and applied:** exactly **EPUGuild/SupplyContracts.lua** and **EPUGuild/SupplyContractsUI.lua** were added to `docs/release-gates/roadmap-0.44-v1.json`; D12 acceptance now explicitly covers own pledges, officer-verified retained donation evidence and repair. Existing SyncTimeline.lua/SyncTimelineUI.lua/GatheringRouteEligibility.lua entries are preserved. No inventory regeneration, manual PASS, waiver, check removal or pipeline change. After this approval, all128 pilot-filter checks pass; the prior three gate failures above are historical evidence of the enforced review boundary.
2. Optional shared launcher entry: `ns.OpenSupplyContracts()` (standalone `/epu supplies` already works). Root owns WorkflowTools/UI/CommunityUI and static launcher documentation.
3. Compose the focused delta, run the updated complete suite/CI, then perform authorized live acceptance separately. No merge, release, install, reload, Discord/calendar/send or live data exercise occurred here.

C08/C09/C11/B11 branches and activity review PR183 remain preserved. C09 historical adapters remain explicitly blocked by absent verified API/Forever mapping, unrelated to this implemented D12 contract.

## Follow-up scope and conflict review

Root-approved source-scope head `19da9b6e3af40e767c487d57a18003ac3faab19a`: full synthetic suite **5,654 PASS/114s**, all suites pass. A subsequent concrete review found local receipt allocation needed to reject a contract that became conflicted after review (credit was already excluded). The backend and actual UI now reject that allocation; two regression checks cover stale reviewed evidence and the disabled action. Updated focused total: **98 checks**. No protocol/schema change.

## Final runtime verification

Runtime head `e414e530443164af37f3fe3e133c18fb971f4bce`: **5,656 checks PASS locally/125s and CI/57s; all six exact-head CI checks PASS**. Dedicated GitHub job149320685928 confirms all suites passed, including39 transport and59 model/UI D12 checks. The following documentation-only commit records these observed results. Required live gates remain NOT RUN; no receipt of live acceptance or publication is implied.

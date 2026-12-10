# B08 item identity and recipe output evidence

## Audit and focused contract (2026-12-10)

B07 final head `48ca7d663e7056c1b1ef56967c5712363c52e562`: all six GitHub jobs PASS. This separate B08 branch is based on B05 `f9e0252521ecac82e305aa9f6a322967fcb7a5e4` (`feat/recipe-exclusion-review`, PR #137), not a modification to the B07 checkout.

Concrete source-level losses to reproduce in disposable tests:

- Core.ItemID extracts only the numeric item ID from a full link. Bank bag scans, bank snapshots, mail attachments and request accounting use that ID. Two random-suffix links for the same item therefore combine into a base-item total, not an exact-variant total.
- Data.RecipeIndex uses `item:ID` or `spell:name`. Publishing discards original output links and recipe IDs. Identical service names from different professions share one entry; the per-crafter profession is retained, but the top-level profession is not a unique service identity.
- Shared profession `m/mq/nm` records describe fixed market outputs or exclusions; `nm` does not preserve whether the reason was variable yield, reagent options or missing data. Missing `mq` means one only when the enclosing fixed-output marker and item membership are present and not excluded. Different crafters can report different yields for the same ID.

Contract v1 is an additive, read-only evidence layer. It does not introduce a saved schema or wire-protocol change. Item evidence retains the supplied item payload as opaque evidence, labels base-ID counts and reports modified/full-link identity as unsupported or unverified. It must never claim canonical variant equivalence from a numeric ID or a link with all-zero fields. Recipe evidence reports service-name scope, explicit shared fixed-yield observations, conflicting reports, and unknown/excluded outputs; it must not invent variable-yield ranges or convert service counts to items. Every result explicitly declines an exact-item promise.

Implemented hooks: attach output evidence to B05 RecipeExclusionReview entries for the shared UI owner; show a variant warning in the existing native mail review for modifier-bearing attachments and expose draft identity evidence. No shared UI/navigation or Data.lua scanner edits. Preserve all existing quantity totals as base-item totals.

Full variant-aware fulfillment requires a separately versioned migration of inventory/request/material keys, validators, synchronization, mail/trade receipts and mixed-client compatibility. It is outside this candidate. All live-client checks remain NOT RUN.

Item-link format reference: [Warcraft Wiki ItemLink](https://warcraft.wiki.gg/wiki/ItemLink). The linking character level (payload field 9) alone does not trigger a modifier warning. Other nonzero numeric fields conservatively trigger unsupported-identity warnings; this is not a suffix-only detector. Unsupported payload formats remain unknown and warn rather than passing as an exact variant. Link text/color is not used as an identity key. Modern bonus arrays and classic suffixes are retained as opaque payload evidence, not normalized or compared as canonical items.

## Integration API

- Load `ItemEvidence.lua` immediately before `RecipeReview.lua` (the TOC change does this).
- `ItemIdentityEvidence(value)` returns v1 evidence: `item`, optional opaque `payload`, `scope`, `exact=false`, `variantSupported=false`, and user-facing `message`. Scope is `base_item`, `unverified_link`, `unsupported_variant`, or `unknown`. Neither payload equality nor an all-zero payload proves exact equivalence.
- `RecipeOutputEvidence(entry, selectedCrafter)` reads existing shared records and returns `kind`, `identityScope`, `quantityStatus`, optional `quantity`, and source `observations`. Quantities are per craft, not requested item totals. `reported_fixed` requires agreement across all included reports; `conflicting` and `unknown` never supply a guessed quantity. Unknown observations remain unknown. Named services are `not_applicable`, never one physical item.
- B05 `RecipeExclusionReview(...).entries[i].output` contains this evidence scoped to the selected crafter. Shared UI owner should display `.message` and, on demand, source observation status/quantity/time. No filtering, visibility, crafter selection or request quantity semantics change. Recipe UI integration remains REQUIRED.
- `ReadBankMailDraft()` adds `identityScope="base_item"`, `exactVariants=false`, per-slot `identityEvidence`, and optional `variantWarning`. Existing quantities remain numeric-ID totals. Native bank-mail review displays this warning alongside existing blockers and wraps the warning area. No send, detach, delivery accounting or permission action is introduced.

## Validation and status

- 49 B08 checks PASS, including real mocked scanner -> publisher -> directory evidence and native mail-review callbacks.
- 32 B05 review checks PASS; 81 mail checks PASS.
- Full suite: **3,287 checks PASS in 75 seconds** with `C:/Users/Owner/AppData/Local/Temp/epu-foundation-tests/Scripts/python.exe tests/run_all.py`, `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`.
- Existing mail regression caught a warning on display-level-only links; corrected and verified by both new and existing tests.
- Live WoW, real random-suffix inventory, native warning wrapping, modern link variants, profession outputs and service delivery: **NOT RUN**.

This is partial B08: audit, evidence API, recipe-review integration data and native mail warnings. Exact variant fulfillment and recipe UI are not complete. No saved schema/protocol migration, Data.lua scanner changes, shared UI/navigation edits, live actions, merge or release.

Because prerequisite PR #137 is not yet in foundation, this candidate is stacked on `feat/recipe-exclusion-review` to keep unrelated inherited UI changes out of its review. Root must integrate the prerequisite first, then retarget/apply this candidate onto foundation and rerun combined checks. Preserve `ItemEvidence.lua` load order and the single B05 `.output` annotation when integrating the UI lane.

## Publication evidence

Implementation/test head: `081db7aa80abe83e74f946e07c8394fc387f9a13`.
Draft PR: [#148](https://github.com/Donaga/epu-guild-tools/pull/148), stacked on `feat/recipe-exclusion-review` / PR #137. The following documentation-only commit records this evidence without changing the tested source. Guide registry/catalog check PASS. Query the current PR head and checks before integration.

Worktree: `C:/Users/Owner/.codex/worktrees/roadmap-item-variants/epu-guild-tools`; branch `feat/item-variant-evidence`. B07 and all other checkouts remain preserved. No merge, release, deployment or live-client actions.

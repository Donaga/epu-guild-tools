# Verified craft material quantities

Requested quantity and recorded deliveries count **output items** (or named service applications). Ingredients count **fresh craft operations**. With 11 outputs remaining and an observed API base yield of 5, the fresh plan is 3 crafts, 15 base outputs, 4 surplus outputs. Two reagents per craft means 6 ingredients, not 22. Single-output recipes retain their existing arithmetic when they have matching evidence.

## Evidence and compatibility

`CraftMaterials.lua` adds `VerifiedRecipeOutput(key, crafter)` and `CraftMaterialPlan(request)`. It preserves the existing `ItemEvidence.RecipeOutputEvidence(entry, selectedCrafter)` variant/report API. Classic trade, legacy Craft and modern recipe scans observe output and ingredients together. Proof is scoped to exact guild, named current crafter, profession, recipe key and scan timestamp; it includes actual observed GetBuildInfo version/build/interface/project where available. The consumer compares this with actual current game-client context. Missing APIs, legacy missing proof, mismatched client, incomplete ingredients, variable output, optional choices, duplicate recipe identities and conflicting same-output sources remain unknown. Global reagent tables and market output aggregates cannot substitute for paired evidence.

This is **observed API base yield**, not a promise about specialization procs, optional extras, item variants, the crafter's inventory, work already performed or materials previously supplied. Reopen/rescan for missing or outdated observations; review variable/optional/ambiguous recipes with the crafter and arrange inputs manually. No new recipe-choice interface is implied.

Profession sharing keeps legacy item/spell fields. Optional proof has an 8 KiB **incremental actual serialized payload** ceiling and the complete D publication remains at or below 262144 bytes. Pending/approved active requests for the local crafter are prioritized. Omitted proof is unknown. Large combined recipe/material publications can use the existing separate material transport. A legacy publication that itself exceeds transport capacity stays local and is explicitly reported rather than silently truncated. Unchanged observation timestamps do not independently force repeated sends.

Representative synthetic publication (201 recipe IDs): legacy 2416 bytes, total 5300 bytes, optional increment 2884 bytes. The current transport uses 230-byte chunks and paced token refill of 1.1 seconds. These figures are traffic measurements, **not an import/sync deadline**; queueing, other publications and peers affect completion. The bounded transport-priority follow-up is documented separately; rate limits remain unchanged.

## Shared bank and planning behavior

`BankRequestStock` keeps its first three numeric results and adds an uncertainty list. Known direct requests plus verified approved bank-funded ingredient demand are deducted once. If approved ingredient demand is unknown, the compatible numeric free result is conservatively zero; actual views label **available UNKNOWN**, not exact zero. The ledger exposes `knownReconciled` separately from complete `reconciled`, and keeps `unknownMaterials`. Restock returns nil plus reason where exact missing quantity cannot be established. Shopping/project exports refuse to pretend a partial known ingredient list is complete. Kit preview uses known arithmetic and then exposes material uncertainty.

`BankRequestReader()` is an explicitly scoped, read-only presentation snapshot for one synchronous many-item refresh. It is never retained as action preflight. Direct stock decisions recompute current requests and recipe evidence. A synthetic real bank refresh with 600 items, 40 active craft requests and a 600-recipe source measured 42.80 ms using the old raw-material reader versus 26.29 ms with verified scoped calculation (80 plan calls, rather than one full proof evaluation per item/request). Timings vary by machine and are not live-game performance guarantees. Tests also change quantity and yield after rendering and verify fresh decisions.

## Material mail safeguards

The material action checks the current active request and current funder: the requesting character can supply their own materials, or a current bank manager can prepare bank-funded materials. Existing pending/approved policy is preserved. The real UI captures a short-lived, one-use review bound to current recipient/crafter, key, item/service, quantity, delivery/status, funder, actor, guild and complete material-plan evidence. Stale/cancelled/changed callbacks do not touch bags or drafts. New review is required after a change.

Ingredient mail is marked privately as a material draft and successful sending never credits the requested output, including when an ingredient shares the output item ID. Preparing mail never sends it. Failed mail remains available for manual retry. There is no materials-receipt or payment ledger: repeated supply shipments still require manual review with the crafter. This change does not infer collection or automatically deduplicate earlier input shipments.

## Discord and helper transport

Python `GuildData.craft_output_evidence` / `craft_material_plan` implement the same scoped evidence and ceil calculation. Real inert bot callback tests cover craft details, bank display, request response and the 100-character autocomplete label. Unknown supply remains visible before long item names are truncated.

Public snapshots forward only allowlisted nonsecret `gameClientContext`. Signed helper reconstruction stores `recipeClientContexts` per winning recipe courier. A winner without valid context clears that crafter's previous confidence. Equal recipe revisions with contradictory observed source contexts fail closed regardless of helper order. This is reported **source-client/export context**, not independent proof of the current server build. Existing role, signature, receipt, timeline and schema authority remain unchanged. Private configuration and unrelated snapshot data are not read by tests.

## Validation and live limits

`test_craft_materials.py` exercises actual scans, two-client sharing, output/material arithmetic, stock/ledger/project/shopping, real draft preparation, sent-input accounting and retained UI callbacks. `test_craft_material_context.py` uses signed synthetic folders and inert bot callbacks. `test_craft_material_performance.py` measures real synthetic bank rendering and fresh decision recalculation. Existing single-output tests now provide explicit synthetic paired evidence rather than treating a raw reagent cache as proof.

Live WoW API behavior, actual mail/server success, protected-action behavior, real Discord/cloud availability and mixed-version guild traffic remain **NOT RUN**. The new TOC file requires a full WoW restart after eventual installation. The unpublished candidate profile explicitly includes the reviewed CraftMaterials.lua module and expanded B06/B10/B12 acceptance. No profile waiver, live PASS or release is generated by this source change.

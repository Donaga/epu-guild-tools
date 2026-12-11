
# B12 suggested restock targets — isolated candidate

Base: `620dcbc9309dea2b50db1bade5ddf6915f19406e` (`feat/roadmap-integration`). Branch: `feat/restock-target-proposals`. Worktree: `roadmap-restock-targets/epu-guild-tools`.

## Evidence contract and concrete limitations

The stored request ledger has delivery events, not a consumption ledger. Each request retains at most 50 events, completed requests may be pruned, manual Filled does not supply delivery detail, and reopening resets delivered without clearing old events. Event rows have no stable event ID or transport provenance. Craft output is not material withdrawal; donations are not consumption. Consequently **actual consumption and complete history remain unavailable**. This candidate never labels a calculated target as verified consumption or a forecast with complete coverage.

`PreviewRestockTarget(item, optionalKitOptions)` returns a session-private v1 report. It reads B06 physical stock, current request deductions (including pending direct requests and approved known craft materials), unknown material lists and stock-source evidence. Its 28-day history proxy includes only valid, confirmed direct-item request records with valid past delivery rows from currently bank-trusted actors. It excludes reopened records, malformed/future/ambiguous duplicate events and event totals exceeding recorded delivered. Retained detail below the delivered total is explicitly incomplete. Current trust is not proof of historic authority. No recorded events means unknown coverage, never proof of no consumption.

Transparent advisory formula:

- Minimum = max(current ledger request deductions, ceil(retained 28-day delivery units × 7 / 28)).
- Target = max(minimum, current ledger deductions + selected upcoming kit missing units + ceil(retained 28-day units × 14 / 28)).

These fixed 7/14-day buffers are review heuristics, not learned demand rates. Stock is shown separately; it is not subtracted twice from a desired stock level. Values remain editable. Item-ID totals do not promise a random suffix or exact variant. Unknown material lists, missing history and unselected kits remain visible unknowns.

## Actual controls and mutation boundary

`/epu restock` opens one reusable window. Item/need details also add **Review restock target** through `AddPersonalActions`. Enter an item; optionally choose a B10 template, full recipient and explicitly known carried count for another toon; Review/refresh; edit minimum or target; Apply minimum / Apply goal / Reject proposal. Source edits invalidate the review. No proposals are saved or shared; closing/reopening requires another review. UI objects are reused, without growing row/frame pools.

There is only **one existing needs policy per item**. Apply minimum calls `SetNeed(item, editedQuantity, 'restock')`; Apply goal calls `SetNeed(item, editedQuantity, 'goal')`. The UI explains that either replaces the existing policy; this is not a new simultaneous min/max schema. One-time goals retain existing auto-close behavior. Zero does not clear policy here; use existing needs controls.

`ApplyRestockTarget(report, quantity, kind)` rechecks current bank-officer trust, character/guild context, 180-second expiry, unchanged original report, current policy, history, ledger and selected kit. Forged, edited, rejected, replayed or stale reports cannot apply. Only explicit Apply invokes the authorized existing shared policy action. No purchase, request, reservation, inventory movement, mail action or delivery accounting is triggered by this module.

## B10 integration hook

No B10/Data/shared UI file edits. The optional consumer calls the real `PreviewKitBuilder(options)` and consumes the matching bank row's `missing`, `recordedCredit`, `goalCovered`, `source`, `reason`, `have`, `outstanding`, and stock evidence. Options are the existing `{template, recipient, counts, mats='me', wait=true}` preview contract. It never calls `CommitKitBuilder` or `CommitReviewedRequests`. For current toon B10 scans bags; for another toon unknown counts block. Crafted kit output contributes no inferred material units and is labelled unknown.

One explicitly selected kit/recipient is included. Already-created active kit requests are subtracted by B10, so their demand appears only in the current ledger. Its exact tracked cycle supplies recorded fulfillment credit for partial mail; B12 requires explicit nonnegative integer `recordedCredit` and `goalCovered` for every known bank row. Old previews without that coverage contract fail closed. Unknown tracked children or recipient counts remain blocking, with the native reason preserved. Credit is not carried stock, verified collection or consumption. No notes or unrelated private plans are inspected by B12. Other upcoming kits are unknown, not silently aggregated. Missing B10 blocks only a selected-kit preview; history/ledger review still works with Clear kit. Root should load B10 ReviewedRequests/KitBuilder plus this candidate; runtime lookup avoids ordering dependence after addon initialization. The original B10 handoff is insufficient for partial-mail forecasting; root must include the coverage-aware follow-up from `roadmap-kit-consumer-audit` and rerun the actual consumer fixture.

## Partial-mail correction and validation

The root audit exposed a concrete failure: after two units of a five-unit kit child were recorded mailed, remaining requests dropped by two while unchanged recipient bags caused the old kit preview to forecast those two units again. The expanded fixture first reproduced that failure. B10 now distinguishes tracked goal credit from inventory, and B12 requires that explicit contract before using kit demand. Later collection is not credited twice. Missing/changed exact children block; another template cannot borrow a private cycle's credit; new partial deliveries invalidate a captured proposal. The UI gives additional space to this explanation.

Exact tested B12 source: `f880a0936a9765c86f635d237f4a754786917514`. Draft PR: https://github.com/Donaga/epu-guild-tools/pull/185, base `feat/roadmap-integration`. This documentation-only follow-up changes no runtime source.

- Full standalone suite: **4,507 checks passed in 98 seconds**, including **44 B12 checks**. Guide catalog `--check` and `git diff --check` passed.
- Actual B10 consumer: **19 checks passed**, including real `CommitKitBuilder` / `AutoFillFor` partial accounting, actual B12 UI, unknown counts, unrelated cycles, collection overlap and stale evidence.
- Native `test_kit_delivery_cycle.py`, loaded with this B12 module into its two disposable Lua clients: **22 checks passed**. It exercises actual queue review, mocked Send/success accounting, partial delivery, transport, later collection, exact remaining delivery, explicit new-cycle acknowledgement, topups and unknown-child refusal. No live mail or game action occurred.
- B10 was tested from modified owner files in `roadmap-kit-consumer-audit` based at `8959047fe27588196aa9defd44965718c472a780`; its committed handoff is pending. SHA256: KitBuilder.lua `D144DD2F7ED33D713B5F4E432626E87D00B92E95302143CD1085BA2B56972CCD`; ReviewedRequests.lua `799C3888CF9D6735783FCDDBB806948F1EAFF8EC9623C2F1D9C01F1815A61160`; native cycle fixture `5B15AE0ABA3E0CAC790CA1B84386DFD5473ADDDA8C72F7072B3D354172BAF09C`. The passing combined results are not proof of a committed production integration.
- The optional actual-kit fixture runs automatically when B10 is integrated. On this standalone base it explicitly skips without `EPU_KIT_SOURCE`; absence is not counted as a pass. The standalone full-suite total excludes those 19 checks and the native 22-check cycle.

Commands: `python tests/run_all.py`; `python tools/build_guide_catalog.py --check`; `EPU_KIT_SOURCE=<coverage-aware B10 checkout>/EPUGuild python tests/run_all.py restock_kits`. The native cycle was run from its owner's checkout after wrapping the disposable Client constructor to load this candidate's RestockTargets.lua; no owner files were edited. Root should run both actual-kit suites after composing the committed fixes.

## Remaining root hooks and gates

Keep both new TOC entries immediately after BankLedger.lua. No shared UI patch is required. Optional launcher entry: `{"Restock targets","Review private stock proposals from retained history and one upcoming kit","restock"}`. The draft is focused on six files; no Data.lua, MailSafety, shared navigation or B10-owned source changes.

Root must include B10's coverage-aware committed follow-up and retain the expanded 19-check B12 consumer fixture if its native audit also touches that test. Corrected source head `f880a0936a9765c86f635d237f4a754786917514` passed push CI (run `48590376385`). The following final documentation-only head does not change runtime source.

Live UI/layout, real officer policy sync, actual bank/inventory, multi-client and live kit flows: **NOT RUN**. No merge, release or deployment performed. A future authenticated consumption-history contract is required before claiming actual-consumption-based recommendations.

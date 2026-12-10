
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

No B10/Data/shared UI file edits. The optional consumer calls the real `PreviewKitBuilder(options)` and consumes the matching bank row's `missing`, `source`, `reason`, `have`, `outstanding`, and stock evidence. Options are the existing `{template, recipient, counts, mats='me', wait=true}` preview contract. It never calls `CommitKitBuilder` or `CommitReviewedRequests`. For current toon B10 scans bags; for another toon unknown counts block. Crafted kit output contributes no inferred material units and is labelled unknown.

One explicitly selected kit/recipient is included. Already-created active kit requests are subtracted by B10, so their demand appears only in the current ledger. Other upcoming kits are unknown, not silently aggregated. Missing B10 blocks only a selected-kit preview; history/ledger review still works with Clear kit. Root should load B10 ReviewedRequests/KitBuilder plus this candidate; runtime lookup avoids ordering dependence after addon initialization. Actual consumer checked against clean B10 handoff `59efbc9c36c8ed117108fd3ce3da18a4b2642459`; re-run after root composition.

## Validation and remaining gates

- New standalone fixtures: 42 checks, including actual slash/window handlers, edits, Apply/Reject, stale/conflict/replay, malformed/duplicate/reopened/future history, expiry, trust/character changes, unavailable kit hook and bounded controls.
- Actual B10 consumer fixture: 12 checks against the current `roadmap-kit-builder` module files using `EPU_KIT_SOURCE`. It exercises real preview, disposable pending-batch creation, launched-kit deduplication, unknown remote inventory, changed bags/template and actual B12 UI. The final consumer check passed against clean B10 commit `59efbc9c36c8ed117108fd3ce3da18a4b2642459`; no success is claimed for live or unmerged production integration.
- `tests/test_restock_kits.py` runs automatically once B10 is integrated. On this base it explicitly skips without `EPU_KIT_SOURCE`; absence is not counted as a pass.
- Full standalone suite: **4,505 checks passed in 91 seconds**. Guide catalog `--check` passed. `git diff --check` passed. Actual B10 integration: **12 checks passed** separately (not counted in 4,505).
- Live UI/layout, real officer policy sync, actual bank/inventory, multi-client and live kit flows: **NOT RUN**. No release/deployment approval implied. A future authenticated consumption-history contract is required before claiming actual-consumption-based recommendations.

Root launcher hook: {"Restock targets","Review private stock proposals from retained history and one upcoming kit","restock"}. No shared navigation source was edited.


## Published handoff

Draft PR: https://github.com/Donaga/epu-guild-tools/pull/185 (base `feat/roadmap-integration`). Exact final tested source/load-order commit: `b8450e9471c3f7aa4ffdcb54f008c3a250e9cae1`. The following documentation-only commit records this handoff; no source/test changes after validation. B10 source dependency used for actual consumer tests: `59efbc9c36c8ed117108fd3ce3da18a4b2642459`, clean checkout.

Commands: `python tests/run_all.py`; `python tools/build_guide_catalog.py --check`; and `EPU_KIT_SOURCE=<B10 checkout>/EPUGuild python tests/run_all.py restock_kits`. The environment override only loads the public addon source into disposable Lua fixtures. Root integration should retain both TOC entries and run the actual B10 fixture without that override. The two B12 TOC entries load immediately after BankLedger.lua, avoiding the moving shared append point. A read-only merge-tree check against current integration shows no conflict markers; no shared UI patch is required.

Initial published documentation head `352bdc3434408bda2d123e8e9ed8e7c2250ddf3d` passed push CI (run 48586689111). Final load-order head passed the full local suite; final push/PR CI is pending publication. No merge/release/deployment performed. Live gates remain **NOT RUN**.


## Partial-mail follow-up — integration dependency pending

The root audit identified a real gap after the original passing checks: a kit child with five requested units and two recorded mailed leaves three active remaining, while unchanged recipient carried counts cause the old B10 preview to report those two mailed units missing again. The new `test_restock_kits.py` fixture reproduces this using actual `CommitKitBuilder` and `AutoFillFor` APIs. It expects zero additional upcoming-kit units, five total current ledger units in that fixture, and a separately labelled one-unit delivery-history buffer. Unknown remote carried counts must still block. The native owner also has a real two-client mail-cycle fixture.

**Do not treat the original 12 passing consumer checks or published CI as covering this case.** Against the pre-fix B10 module the expanded fixture currently has 12 passes and 3 failures, including the actual UI consumer. The selected-kit consumer needs B10's explicit exact-child mailed-coverage result before this draft is ready for root composition. Do not infer it from notes or unrelated private plans. B10 KitBuilder/ReviewedRequests remain owned by the native builder. The standalone suite intentionally skips this integration fixture when B10 is absent; that skip is not success.

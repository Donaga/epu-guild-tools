# D09 connected personal-sale review candidate

Branch: `feat/personal-sale-comparison-ui`. Base: `feat/personal-sale-evidence` at `fd4bf1adf160e1061b6757e4007bb3e2adbf1eb0` (draft #159).

Market details now exposes Personal sales at BOTTOMLEFT x128/y28. Profit scenario remains x0/y28. The only GatheringMarket change is the isolated four-line button creation; filters, Refresh and shared UI are untouched.

Integration API: `ns.ShowPersonalSaleEvidence(itemID, marketRow)` opens without provider queries. The optional matching selected row is rendered immediately into an immutable public market text snapshot, including D02 metric provenance; explicit Read snapshot queries only personal evidence against that frozen row. Without a row, the existing explicit read also requests the current ItemMarketValue source. Editing item ID or hiding discards both contexts. Opening again captures a new row. No timers, automatic refresh reads, persistence, sharing or network posts.

Personal units/sample/window/expiration and variant-scope limitations from #159 remain visible. Unknown unmatched, unresolved and partial postings remain unknown. Different scope/window values cannot establish market-wide sell-through or forecasts. The verified adapter remains partial D09; dated correlation unavailable through its public aggregate API. D10 Routes interoperability remains blocked as documented previously.

Validation: 33 personal-sale checks pass (10 new actual-control synthetic checks plus 23 adapter checks). Full suite and exact source head recorded below after completion. Live rendering, localization, Journalator/private history queries, client actions and E06 gates: NOT RUN. Tests are simulated UI controls, not proof of a live workflow.

Integration: stack after #159, or cherry-pick this focused change after its adapter. No additional shared UI hooks required. Root can relocate the isolated Personal sales button while preserving scenario placement and local preference ownership.

## Validation record

Tested source head: `60988dee69566f68706b7cb79dd0ad672746c0fe`.
Full repository suite: PASS, 4,121 checks in 98 seconds, including 33 personal-sale checks.
All six source-head CI checks passed (test/helper/updater, push and PR runs 48577351071 and 48577368695).
Draft PR: https://github.com/Donaga/epu-guild-tools/pull/163, stacked on #159.
An initial Windows-encoded dash failed UTF-8 source scans; it was corrected before the passing full rerun and CI above. This record commit changes documentation only.

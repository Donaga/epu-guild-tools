# D12 craft-demand consumer audit

Test-only lane `test/supply-demand-uncertainty`, based on root `efa9a09690870972c7e2116c7cf7c74e247c6ff6`. No runtime, producer, scanner, shared UI or pipeline edits.

`tests/test_supply_demand_uncertainty.py` uses actual B06/B12/D12 APIs and actual `/epu supplies` callbacks. Synthetic input: 10 physical linen, a retained direct delivery of 28 linen units, and one approved bank-funded craft whose selected crafter has no paired recipe evidence. No output proof or aggregate material table is supplied; missing evidence stays missing.

## Concrete consumer reproduction before clean producer handoff

Actual ledger: physical10, known requested0, one `unknownMaterials` row for the approved craft. Preview: target14, suggested gap4. Actual UI text:

> B12 target 14; physical 10; suggested gap 4. Limited: retained delivery proxy, not consumption. History retention/start coverage and actual consumption are unknown. Craft completions and donations are not consumption. Item-ID totals do not promise exact variants.

The specific unknown approved craft-material demand is not surfaced with the numerical suggestion or in the review controls. Two checks fail: suggestion lacks explicit material-demand uncertainty; actual review lacks that warning. A historical-consumption caveat is not the same as missing approved material demand.

Thirteen checks pass: exact recorded physical stock, unknown-material ledger row, no invented ingredient quantity, retained history does not erase unknown coverage, read-only preview, preserved explicit seven-unit choice before and after Create, manual contract quantity, no stock/request mutation, no completion from a promise, actual verified receipt credit, explicit officer completion and no Lua errors.

Producer branch `fix/verified-craft-materials` was still at committed `6c977c2d4b8a5cd8faff461324713104d0c92438` with the new CraftMaterials/BankRequestStock/BankLedger changes uncommitted at inspection. Those files were inspected read-only and not borrowed/reloaded piecemeal. This is an initial consumer reproduction, **not** the final clean-producer integration result. Completion requires composing the producer's actual clean head and rerunning the real consumer, including its fourth BankRequestStock return and ledger unknown-material evidence.

Reported concrete findings to coordinator before any runtime change. Await producer/root handling of the display contract. Existing manual choice and verified-donation completion semantics should be preserved. All live tests remain NOT RUN.

The fixture accepts either an explicit material-demand refusal or a disclosed manual quantity. If uncertainty prevents new creation, it creates a known-demand control first and restores the unknown request before testing pledge/receipt/completion. This keeps the delivery check independent of the new proposal policy.

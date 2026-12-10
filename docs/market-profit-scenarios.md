# Profit sensitivity backend (partial D05)

This candidate exposes `ns.MarketProfitScenario(row, crafts, plan, assumptions)` and `ns.MarketProfitScenarioLines(scenario)` for explicit scenario controls. It does not automatically purchase, craft, edit batch inputs, alter rankings or replace the existing budget calculations. Root UI integration is separate; no new controls are claimed in this backend slice.

## Input contract

Use a selected market row, a whole positive craft count and its `CraftingMaterialPlan` for the same batch. `row.cost` values all materials per craft, including already-owned items; `plan.buyCost` quotes only missing direct ingredients. The scenario never silently substitutes the alternative base-material plan.

`assumptions.feePct` is required to calculate payout/profit/break-even and must be from 0 through 99.99. It is explicitly a **user assumption, not source-verified market fee data**. `salePriceCopper` can override the row's whole-copper unit sale quote. Unknown sale prices stay unknown. `depositCopper` is the assumed deposit for the whole batch; a missing deposit is not silently zero. `failedListings` is a whole number from 0 through 1000, defaulting to the explicitly reported assumption of zero failures.

`vendorDiscountPct` is a hypothetical additional discount, default zero. It applies only to ingredient quotes identified as the EPU vendor-reference table, not to auction-house materials. Each discounted vendor unit is rounded down to copper before multiplication. The scenario separately adjusts full material valuation and missing-ingredient cash. A missing quote/proof prevents the discount model from producing made-up profit. This does not confirm a vendor currently stocks the item, or a character's actual reputation/discount eligibility.

## Results and assumptions

- `materialCost`: quoted value of all ingredients for the batch, including owned materials, after the hypothetical vendor-only adjustment.
- `cashMaterials`: cash quote for missing direct ingredients only, after that adjustment.
- `economicProfit`: payout minus all-material value and assumed failed-listing losses.
- `cashSurplus`: payout minus missing-material cash and failed-listing losses. **This is not economic profit**, because it excludes owned-material value.
- `initialCash`: missing-material cash plus the first batch deposit. `cashBeforeSale` reserves deposits for every assumed failure plus the successful final listing.
- `breakEvenUnitPrice` and `cashBreakEvenUnitPrice`: minimum whole-copper unit prices under the model's fee-rounding rule, based on material valuation or missing-material cash respectively.

The model assumes **all output sells after the specified number of failed whole-batch listings**, each failure loses one whole batch deposit, and the final sale refunds its deposit. Fees are rounded down per output item, matching the existing adapter's arithmetic; that is a stated calculation policy, **not verification of the actual client's fee rounding or neutral/faction house rules**. Partial sales, price drift, opportunity cost of time, consumables, market saturation and future deposits are not predicted. Source freshness/scope remains the separate D02 evidence view.

Missing fees, prices, deposits needed for relist losses or material quotes stay unavailable. Zero fees/costs/prices/deposits are valid; zero-cost ROI stays unavailable instead of infinity. Non-finite inputs and unsafe integer magnitudes never become profit. Inputs are not mutated.

Automated tests cover fee rounding/minimal break-even thresholds, owned-material valuation versus cash, unknown and zero inputs, explicit loss cases, vendor-only discounts, duplicate ingredient cash adjustments and real recipe/material-plan wiring. Live fee validation and user-facing controls remain NOT RUN/unimplemented. This is **partial D05**, not a completed market-fee integration.

## Explicit player controls (candidate)

A separate `Profit scenario` window is now reachable from a selected craft's market detail. It snapshots the current craft/ingredient plan, accepts explicit fee %, whole-batch deposit in copper, failed whole-batch listing count, unit sale-price assumption and additional vendor-reference discount. Fee/deposit start blank; changing selected snapshot clears previous assumptions. Fields are session-only. Calculate never purchases/crafts, changes rankings, changes the main batch or saves spending settings.

The result scrolls and distinguishes all-material economic profit, missing-material cash surplus, break-even unit prices and relist cash requirements. Non-numeric and non-whole assumptions cannot become a profit claim. Quotes remain snapshot evidence, fee/deposit mechanics remain explicit unverified assumptions, and no sales forecast is claimed. Fourteen actual-control/snapshot-isolation tests pass. Live fee/source and layout validation remain NOT RUN.

Final local validation for the integrated controls: full suite **3,075 checks passed in 100 seconds** on the market-only candidate stack. This branch is based on D01/D02/D05, not the separate foundation/UI candidate stack. Fourteen control tests and the existing 182 market tests passed. Host/client visual and fee verification remain NOT RUN.

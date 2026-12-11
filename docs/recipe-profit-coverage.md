# Recipe profitability coverage (D06 candidate)

Hover **Open to scan** on the personal Craft / Buy & Craft page for saved coverage of the currently selected professions. Click it to choose a currently detected profession to open. The request uses the existing game API, validates the live detected profession and defers in combat; on clients without that API it explains how to open the profession from the spellbook. An accepted request is **not proof a scan completed**. A later profession scan event refreshes the saved data.

## What the counts mean

The scanner counts learned **recipe rows exposed by the profession API**, not all recipes that exist, not an assurance of a complete unfiltered spellbook, and not a count of not-learned recipes. Existing local `stats.priced` is labelled **fixed-output/fixed-reagent candidates**: it does not prove price data or tradability. Multiple learned recipes can produce the same output, so scanner-row totals differ from unique output items. The market can retain up to six variants for one output; coverage does not invent variants beyond that retained list.

The new local coverage metadata (`coverageVersion = 2`) keeps mutually exclusive primary counts that reconcile with scanned rows:

- Fixed output and fixed reagent candidates, preserving the existing market eligibility rules.
- **Proven variable output** only when the API supplies valid, different minimum and maximum yields. A missing yield API is now unknown, not claimed variable.
- **Reagent choices/incomplete data**, with a separately observed subset of rows containing more than one explicit reagent choice. The subset is not an additional excluded total. Optional, unsupported and incomplete reagent shapes remain combined where evidence cannot distinguish them.
- **No item output (services/unresolved)**. An absent output item ID does not establish a definite tradable item; a missing modern schematic is unknown.
- **Unknown/unsupported API or yield data**. Classic scans lacking the reagent API now count observed rows here instead of incorrectly reporting zero scanned rows.

The legacy Craft window stores service/recipe lookup data without fixed market quotes. It now records known no-item rows and unsupported item-output rows as local coverage metadata; it does not manufacture market recipes.

BoP and unconfirmed binding are checked separately on **unique stored fixed-output items**. They are not mixed into per-definition scanner counts. A zero list of profitable items can additionally reflect missing prices, no demand or active market filters; coverage is not a promise that each tradable candidate will appear in Buy & Craft. D02 remains the source/freshness explanation for market metrics.

## API and compatibility

`ns.MarketRecipeCoverage(professions)` accepts the current detected/selected name-to-rank map used by Market. It reads local saved scans and item binding only, never a price provider or shared guild scan. `professions` omitted means unknown scope; an empty selection never means no learned recipes. It excludes obsolete scans for unselected professions. `completeMetadata` is true only when at least one selected profession has a scan and all selected scans have valid version-2 counts. Aggregate definition counts cover only verified version-2 scans; `unscanned` and `unknownMetadata` flag incomplete scope.

`ns.MarketRecipeCoverageLines(report)` supplies presentation text; `ns.RequestMarketProfessionScan(id)` is the explicit game-window request hook used by the existing menu. Neither the coverage read nor hover changes the search, filters, recipe records or SavedVariables. Actual scan events keep saving local recipes as before. New metadata is optional/local and is **not added to the guild or Discord recipe protocol**. Legacy scans remain usable but their coverage completeness stays unconfirmed until refreshed.

This branch combines B05/A02/A04 from `feat/recipe-exclusion-review` with D01/D02 from `feat/market-metric-evidence` in a dependency-only merge, then adds D06 separately. The D06 source commit can be cherry-picked after those prerequisites. No shared UI.lua, Refresh, RenderDetail or preference block is edited.

Automated tests exercise actual modern, Classic and Craft scanner paths, alternatives versus incomplete inputs, unknown yields/APIs, fixed variants sharing outputs, BoP/unknown binding, legacy/inconsistent counts, provider non-use, state preservation, exact existing hover/menu callbacks and local-only protocol behavior. Live profession-window, localized-client and tooltip-height checks remain NOT RUN. The source candidate needs a full game restart after installation because RecipeCoverage.lua is new.

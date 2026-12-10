# Recipe exclusion review backend (partial B05)

`ns.RecipeExclusionReview(state, query)` is an explicit-call, read-only explanation of the current Recipes filters. Call after addon/UI loading, using the same `UI.state.recipes` and current search text. It never changes filters, query, current page, recipe/crafter records or SavedVariables. The existing `RecipeIndex` may populate its normal in-memory cache, just as rendering the recipe page does. No automatic report generation or new toolbar placeholder is added by this backend slice.

## Counts

- `catalog`: all entries in the current shared guild recipe index, including BoP outputs. It is not every recipe that exists in the game or every recipe learned by an unscanned character.
- `shareable`: catalog excluding positively identified BoP outputs, matching the existing UI denominator. Unknown binding does not become a claimed BoP exclusion.
- `visible`: all entries matching the active filters, before the existing 250-row rendering cap. `hidden` is `catalog - visible`.
- `primaryCounts`: one deterministic first reason for every hidden entry; the sum equals `hidden`. Reason precedence is BoP, profession, category, level, selected crafter, offline, designated, skill-up, search, known unusable, unknown usability.
- `reasonCounts`: overlapping flags, not additive accounting. One entry can fail several filters, and an unusable/unknown entry revealed by Show excluded can still have a usability flag. Do not sum these counts as the hidden total.
- `unknownUse`, `useEligible`, `useExcluded`: match the live Recipes view's usability counters. Unknown is separate from known not met.

Each entry includes its key/name/profession/category/required-level knowledge, binding status, visibility, primary reason, all filter failure flags, independent `matchesSearch`, and `useStatus`/`useReason`. A matching-search excluded preview can filter `report.entries` by `not visible and matchesSearch` without clearing the user's query.

## Exact parity limits

The report mirrors current filtering, including strict `roster.online == true`; `diff ~= nil` for a skill-up marker; and independent any-crafter checks for Online, Guild crafters and Skill-ups. The selected crafter must know the recipe, but the other flags can be satisfied by another crafter, as in the existing UI. It does not silently redefine those filters.

Use requirements are checked only with Usable now enabled and after every other active filter/search passes, matching actual rendering. Other entries say `useStatus = not_checked`, not usable or unconfirmed. Show excluded bypasses only the final usability decision; it never bypasses BoP, profession/category/level, crafter, online/designated/skill-up or search. Unknown item level under an active level filter remains a level exclusion with `levelKnown = false`.

This is **partial B05** until the shared UI owner adds the explanatory detail view and live validates it. No profession scanner coverage claims, BoP override or unknown-usability permission are added. Tests compare this API against actual `Views.recipes` output/counters under individual and overlapping filters, unknowns, services, BoP, empty catalogs, literal search and row-cap behavior. Live WoW checks remain NOT RUN.

## Player-facing review controls (candidate)

The Recipes toolbar now opens **Why hidden?**. The pane shows reconciled primary counts and a bounded preview of hidden entries that still match the current search. Each visible filter action changes only its named scope. Requirement reveal preserves every other filter/search and never makes BoP outputs shareable. Inspect opens the normal recipe detail; positively bound outputs do not offer the bank-request shortcut. Eleven actual toolbar/detail/action checks pass. Live-client readability/tooltip validation remains NOT RUN.

Final integrated UI validation: **3,249 checks passed in 136 seconds** across the full candidate stack. Eleven real toolbar/panel/action tests cover preserved search, scoped filter changes, requirements reveal, excluded inspection and BoP request-shortcut suppression. This is a B05 implementation candidate; live client validation remains NOT RUN.

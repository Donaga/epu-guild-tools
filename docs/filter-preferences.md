# A04 filter preferences: backend and integration contract

Candidate, not released. `FilterPreferences.lua` is loaded after Core.lua and
only reads/writes the current character's `ns.cdb.pageFilters`. It never writes
to shared guild data or private guide bookmarks. The existing Bank page's
`bankView` format remains separate and unchanged.

## API

- `ns.SavePageFilters(page, state)` copies validated allowlisted scalar choices.
- `ns.LoadPageFilters(page, state)` restores only allowlisted fields, leaving
  unrelated state untouched. Returns false if nothing can be loaded.
- `ns.ClearPageFilters(page, state)` resets this page's allowlisted fields to
  defaults and removes only this saved page. Other pages/characters are intact.

All return false for unsupported pages. Unknown future save versions are not
loaded, overwritten or cleared. Caller-owned tables are never stored by reference.

Supported pages:

- `recipes`: profession, output category, required-level choice, Usable now,
  Show excluded, Online, Guild crafters and Skill-ups. A selected person's name
  and free-text search are deliberately session-only.
- `activities`: board kind, Mine and Near my level. A specific date and pending
  event form are deliberately session-only, preventing an old date hiding new events.
- `market`: source, Gather/Craft state, Buy & Craft sort, crafting sort, skill,
  personal/guild scope, profession and zone/route-order choices. No money cap,
  selected item, personal yield records, quantity, search text or action is saved.

## Shared UI owner integration (required before A04 is complete)

The module does not install hooks. The integration owner must wire these calls;
this backend alone does **not** change what players see after reload.

1. In `UI.lua`, load `recipes` and `activities` once in PLAYER_LOGIN, after
   SavedVariables and the complete UI state are ready. Set a readiness flag only
   after loading so an early Refresh cannot overwrite saved filters with defaults.
2. At Refresh (when ready), save the current `UI.state.recipes` or
   `UI.state.activities` after the normal mutations. Also save both at logout
   to retain changes made by explicit navigation helpers. Do not load on every
   SetView: that would undo explicit shortcut choices like opening event boards.
3. Remove the sidebar's forced `UI.state.activities.kind="all"` reset. Keep
   explicit destinations that intentionally choose a board.
4. Existing recipe Clear filters should call ClearPageFilters for recipes,
   retain its session-only crafter reset, clear search through the existing
   handler, then Refresh. Clear does not affect any other page.
5. In `GatheringMarket.lua`, capture/apply its local state via a small mapping:
   `activeSource.key` maps to `source`; all other backend market names match the
   current local names. Restore once after Create (which sets skillOnly=true)
   and before auto-selecting an available source. If the saved source is
   unavailable, keep existing available-source fallback. Save after Refresh has
   normalized learned profession and gathering selections. Do not save partial
   locals before first restore.
6. Market Clear filters must remove only its page's saved choices, apply reset
   values consistently, and retain the existing selected-mode behavior if that
   is the chosen user-facing contract. Add UI regression tests proving the
   exact reset behavior before counting A04 complete.

Use live checks for actual reload persistence, two different characters,
profession changes/unlearning, unavailable price-source addons, and Clear filters.
Do not overwrite real account data or publish solely because backend tests pass.

## Validation

`tests/test_filter_preferences.py`: 21 checks passed. Existing recipe-filter
suite: 16 checks passed. Existing community suite: 63 checks passed. These are
Lua simulation checks, not live WoW validation.

## Integrated player controls (2026-12-10 candidate)

The shared UI owner has now wired recipe/activity login and logout persistence, refresh saves, recipe Clear filters, ordinary activity sidebar navigation, and lazy market restore/save after profession normalization. Market Clear filters keeps the selected mode and its existing reset behavior, then persists the reset filter values. This is an A04 implementation candidate, pending live reload/two-character validation; the earlier backend-only limitation is superseded by this integration.

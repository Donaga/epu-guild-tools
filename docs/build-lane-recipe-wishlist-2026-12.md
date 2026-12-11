# B11 recipe wishlist lane — 2026-12-10

- Draft [PR #170](https://github.com/Donaga/epu-guild-tools/pull/170), branch `feat/recipe-wishlist`.
- Worktree: `C:/Users/Owner/.codex/worktrees/roadmap-guide-coverage-wishlist/epu-guild-tools` (attached to builder chat).
- Exact implementation/tested head: `ad72cede41481bfe2ebf5412cc0ab6780f0e531c`; subsequent lane-record commit is documentation only.
- Base: `feat/recipe-wishlist-base`, pinned to committed integration baseline `d4c20f447bc5ef711aae850af8d6a6135374bb47`. The remote integration branch was behind this local baseline when the PR opened. A separate base pointer to already-pushed ancestry keeps the draft focused; root's integration branch/worktree and uncommitted protocol inventory were not modified. Root can cherry-pick the implementation and record commits, or retarget after publishing its matching/newer baseline.

## Candidate delivered

Independent `/epu wishlist` controls save/remove current-character private wishes and notes, suggest eligible guild outputs without auto-saving, review local scan evidence separately from shared crafter evidence, and explicitly capture native source text for an exact matching recipe ID/output. Scrollable review shows source API/contract, observed time/age, client build/date/interface/project/locale and explicit uncertainty. No output absence is called a missing spell. No exact variant, service rank, crafter recipe-spell ownership or complete catalog claim.

Native calls/signatures were reviewed in the pinned Forever Blizzard UI-source mirror at `733304ddcbc8d5253be566457fd2e95f59985d76`, build 1.60.1 (71346). [API evidence and complete contract](recipe-wishlist.md) links exact source files. Read only, capability-checked calls; no third-party code or loot tables copied. Unknown sources stay unknown. Learned recipes never borrow next-rank source descriptions. C09 historical Questie/Attune completion remains blocked and separate.

## Validation

- `tests/run_all.py`: **4,265 checks passed in 94s**, all suites passed, including **66 new wishlist checks**.
- Fixtures cover character privacy, no implicit send/save/source query, no wishlist data in shared recipe serialization, current-profession relevance, stale/future/member/profession crafter exclusions, local output absence vs exact native learned status, exact ID mapping, source version/build/locale/age invalidation, linked/guild/NPC/closed contexts, unavailable APIs, services/yield uncertainty, detached views, 100-entry cap and actual UI callbacks.
- `tools/build_guide_catalog.py --check` and `git diff --check`: pass. No catalog/date changes.
- Synthetic runtime: isolated temporary Python 3.12 and existing Lua 5.1 lupa; full run permitted temporary Git repositories required by updater fixtures. No installed addon/helper/runtime modification.
- Previous C11 protocol-inventory head `35e61b8f6ad8832cd56c145c4b2a1d43aa00d9b2`: all six exact-head CI checks were separately confirmed successful during this lane. Its branch and C08/C09 candidates remain preserved.

## Integration hooks and limits

1. Preserve `RecipeWishlist.lua` then `RecipeWishlistUI.lua` TOC entries after guide, recipe evidence and UI modules. No shared UI.lua, CommunityUI.lua, Data.lua scanner or recipe-sharing schema edits. Root may add its own launcher entry for `/epu wishlist`.
2. Private field only: `EPUGuildCharDB.recipeWishlist` schema 1. **No Comm kind, no shared field, no helper scope. M is unused.** Existing published recipes are read for output matches only; no source/notes/wishes are exported.
3. Source capture requires exact item mapping and the observed own native profession context. Manual recipe IDs must be supplied by the player. Unsupported clients/legacy scanners/services cannot provide exact source evidence through this candidate. Seven-day freshness is a local evidence policy, not a guarantee of game availability. Inactive-profession wishes remain retained and hidden.
4. Live Forever native source coverage, protected values, layout/scroll, multi-client eligibility, quest completion and actual trainer/vendor/drop availability: **NOT RUN**. Private helper data, Discord/calendar/game actions: **NOT RUN**. No requests, whispers, buys, installs, merge, release or deployment.
5. This delivers useful wishlist controls with bounded native source coverage; it does not complete the C09 historical completion dependency or prove the full live B11 workflow.

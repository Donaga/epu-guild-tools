# A06 bank catalog refresh-cost lane — 2026-12-10

Status: measured backend optimization candidate. This is a narrow A06 slice, not completion of all refresh profiling or changed-section rendering. Live client gates remain NOT RUN.

- Base: `b132b616691b890ae67d24890b7ec833a81036f5` / `feat/roadmap-usability`.
- Branch/worktree: `feat/bank-catalog-refresh-cost`, `C:/Users/Owner/.codex/worktrees/roadmap-refresh-profile/epu-guild-tools`.
- Final implementation head: `acfcbe488f06e982269c693ddfd05c9e5a298a72`.
- Draft PR: [#142](https://github.com/Donaga/epu-guild-tools/pull/142), target `feat/roadmap-usability` to keep the patch focused.

## Demonstrated work and change

The actual bank page calls `BankCatalog()` for its category counts and item rows. Before this change, each catalog call asked `BankHistory` to rescan all donations for each bank holder, scanned donations again for historical guild-bank records, and called `BankCount` (another holder scan) for each catalog item.

The optimized call builds physical totals once and asks `BankHistory` only for each snapshot's stored/current history. The existing donation fold runs once. Item classification and stock/history semantics remain the same. Retired holders retain historical catalog membership but contribute no physical quantity. Void/duplicate donations still establish historical item existence, as before; they never create stock quantities.

**Invalidation:** there is no persistent cache. Every call rebuilds its temporary `held` table and returns a new catalog, so snapshot changes, retirement/reactivation, donation changes, late item metadata, replacement tables and guild switches are immediately visible even without `Changed()` or a version bump. Temporary memory is proportional to input item IDs and is collectible after return. No widgets, timers, saved fields or protocol messages were added. `BankCount` itself is unchanged.

The first full suite caught unrelated malformed stock values that the old catalog never visited. The aggregate now accepts numeric values/numeric strings and skips nonnumeric values; regressions cover valid stock alongside malformed entries. All validated numeric stock retains original totals.

## Reproducible fixture timings

Run `python tools/profile_bank_catalog.py` with the repository's Lua 5.1 test dependencies. The script uses `tests/bank_catalog_fixture.py`, which retains the pre-A06 implementation as a reference. Each measurement uses one warmup of 100 calls followed by seven samples of 100 calls. Values below are median milliseconds per backend call (sample range), measured using Python `perf_counter` around Lua batches on the shared Windows host with isolated Python 3.12.8/Lua 5.1. No production or private guild records were read.

| Fixture | Before changing product code: current | Final run: frozen reference | Final run: optimized |
|---|---:|---:|---:|
| Small: 3 holders, 60 IDs, 50 donations | 0.083 (0.077–0.110) | 0.080 (0.078–0.101) | 0.038 (0.034–0.065) |
| Large: 24 holders, 600 IDs, 500 donations | 2.362 (1.915–2.562) | 1.826 (1.768–2.026) | 0.422 (0.406–0.436) |

The final paired large fixture uses about 77% less catalog computation time. Host load/GC/timing vary; the initial and final reference differences illustrate that variation. This is not a live frame-rate claim, an entire-page refresh measurement, or a universal speedup. Timing is deliberately not a brittle CI assertion.

Deterministic work checks are stronger: the large fixture goes from **25 donation-table passes to 1**, and **600 per-item BankCount holder scans to 0**. Actual bank-page rendering after warmup allocated **zero additional frames/font strings/textures over 25 refreshes**.

## Validation and remaining gates

- New parity/freshness/work-bound/actual bank-refresh suite: **26 checks PASS**; compares exact catalog membership through 80 deterministic stock/retirement/donation/metadata transitions.
- Existing widget-pool/window-memory suite: **14 PASS**. Existing sync-performance suite: **9 PASS**, including digest equivalence and sliced work.
- Existing autosync suite: **44 PASS** after correcting malformed-entry handling.
- Guide registry check: **PASS**.
- Final full suite: **3,232 checks PASS in 55 seconds** on implementation head `acfcbe488f06e982269c693ddfd05c9e5a298a72`, with isolated Python 3.12.8/Lua 5.1 and UTF-8. The earlier malformed-entry regression is fixed; this is a complete fresh final-source suite. GitHub checks should be queried on the current draft head.
- No shared UI.lua, CommunityUI.lua, GuildVault, guide, GatheringRoute, navigation, or other-lane module changed. Only BankCatalog.lua plus profiling/test/documentation files changed.
- Integration needs no rendering hook or TOC change: existing BankCatalog consumers receive the same fresh result. Root should integrate the two implementation commits (or the focused draft), retaining other lanes' unrelated BankCatalog edits if any.
- Live bank page timings, live frame counts, secret/protected API behavior, enlarged/narrow UI and pilot: **NOT RUN**. Changed-section rendering and broader recipe/tooltip profiling remain outside this measured slice.

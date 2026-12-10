# C08 guide coverage lane — 2026-12-10

Candidate only; no release, merge, deployment or live-client validation.

- Branch: `feat/guide-coverage`.
- Worktree: `C:/Users/Owner/.codex/worktrees/roadmap-guide-coverage/epu-guild-tools`.
- Base: foundation `8f1ab9a` on `feat/roadmap-foundation`.
- Exact implementation head: `5055f2696c209b59ede2cfdc5ee625ed92f0bfa3`. Subsequent lane-documentation commits do not change implementation.
- Draft PR: [#130](https://github.com/Donaga/epu-guild-tools/pull/130), targeting `feat/roadmap-foundation`.

## Behavior

GuideCoverage reports gaps for this character's class, chosen playstyle, level and learned profession skill. Generic class references do not establish specialization coverage. Missing character data and no detected professions explain uncertainty; unavailable/needs-review sources stay hidden. Coverage ignores search and Saved, while the ordinary empty-state row separately explains those filters. A Why? details panel exposes the complete explanation and links to Options or the existing guild-helper page.

Recommended-guide and source panels distinguish reviewed live advice at the editorial review date from beta/pre-launch uncertainty. Unknown status/date remains unknown. Review-due is explicitly age, not proof of incorrect advice; editorial review does not mean live-client validation. Source details also show catalog level/focus limits alongside existing skill limits, publisher dates and notices.

No catalog facts, hashes or review dates changed, so no new factual source review is claimed. No new persistence schema or pruning: bookmarks and notes survive source removal/restoration, remain character-private and cannot bypass relevance.

## Validation

- Existing isolated Python/Lua 5.1 environment: `C:/Users/Owner/AppData/Local/Temp/epu-foundation-tests/Scripts/python.exe`; `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`.
- `tests/run_all.py`: PASS, 3,099 checks in 138 seconds, before the final readable gap-details addition.
- Final `tests/run_all.py guide`: PASS, 121 checks (34 new coverage checks and 87 existing). Includes real guide-board and details rendering, search/Saved distinctions, catalog churn, privacy, source metadata and no runtime errors.
- `python tools/build_guide_catalog.py --check`: PASS; registry/generated catalog unchanged.
- `git diff --check`: PASS.
- Hosted CI must be checked against the current PR head; local simulation is not live validation.
- Live WoW, narrow/wide layout, enlarged fonts, actual specialization/profession changes and private reload persistence: **NOT RUN**.

## Integration hooks and remaining gates

Root owns integration with A04 and shared navigation. This candidate changes only `Guides.lua`, `GuidesUI.lua`, guide tests and this record; no `UI.lua` or `CommunityUI.lua` edits. Existing guide hooks install the coverage rows and `guidecoverage` details kind without a new TOC module. Root must retain these wrappers when integrating A04 and rerun combined guide/navigation tests.

Use the existing character/page filters; do not duplicate remembered-filter storage. The coverage API accepts an optional profile and profession-only scope and returns transient explanations only. The generic guide details refresh path recalculates gaps; resolved gaps explain that coverage changed.

C08 automated candidate acceptance is satisfied; live layout and reload checks remain external gates. Confirm gap text at narrow widths/large fonts via Why?, switch character/focus/profession/level, and verify old notes/bookmarks remain private across an actual catalog update/reload. Do not interpret a source's reviewed state as confirmation of exact current game mechanics. No private bot/helper config, volunteer folder or installed addon was accessed for this work.

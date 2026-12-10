# D08 gathering session evidence slice — 2026-12-10

Branch: `feat/gathering-session-evidence`, stacked on D07 `feat/gathering-controls` (`46a435899c639347afeffa81ee3c4065f2206230`, draft PR #128).
Worktree: `C:/Users/Owner/.codex/worktrees/roadmap-gathering-session/epu-guild-tools`.

## Scope and limits

Opt-in route HUD tracks elapsed time, manually reported units and manually selected travel/gathering/bags-full/contested/other phases. All elapsed time counts, including interruptions and detours. Explicit route termination or replacement ends measurement. No movement, terrain, harvest, bag-full or contesting inference. Sessions and the latest ended report are memory-only, not persisted. They do not overwrite existing yield settings.

Observed units/hour uses reports divided by all elapsed time. Observed gold/hour is unavailable without linked sales. An explicitly chosen market provider supplies a captured price for estimated gross gold/hour; metadata and capture age are reported, unavailable sources clear prior values. No automatic repricing, provider blending or source fetch. Zero elapsed is unavailable, zero units after elapsed time is zero, short samples are labeled; every session disclaims guaranteed future rates. Ten minutes is a display threshold, not statistical confidence.

This is a useful **partial D08 candidate**, not automatic yield measurement, a completed cross-source market workflow or a live-verified feature.

## Validation

`tests/run_all.py gathering`: PASS, 116 checks (24 new D08, 22 D07, 70 existing).
`tests/run_all.py`: PASS, 3,114 checks in 109 seconds on the final code/tests.
E06 live client, actual gathering, scaled HUD/rendering, combat, restricted positions and external provider behavior: **NOT RUN**.
No merge, release, deployment, private data exercise, Discord messages, installed-addon changes or forced reloads.

## Integration hooks

- New `GatheringSession.lua` loads immediately before `GatheringRoute.lua`; retain this TOC order.
- Root must integrate D07 before this slice. Shared `UI.lua`/`CommunityUI.lua`, market source implementation, external GatherMate block and OptionalAddons contract files are untouched.
- Uses existing `GatheringMarketRows` row fields (`price`, `basis`, `updated`, `market`, `snapshot`) from an explicitly chosen source. Reconcile with D02 PR #121 and E05 PR #123 and run combined tests before considering D08 integrated. No cherry-pick of those unmerged candidates was done in this branch.
- Broader D08 remains: actual live workflow validation and any desired verified automatic inventory/loot evidence, durable session history or saved-yield promotion. These are not claimed complete by a manual report fixture.
- Root may add shared navigation/help discovery; existing route HUD and slash commands are usable without it.

## Publication

Tested source head: `2dde514757ed5311cd221e669618fd4614653ff9`.
Draft PR: https://github.com/Donaga/epu-guild-tools/pull/136, targeting `feat/gathering-controls` (PR #128).
This publication-record commit changes documentation only; query `git rev-parse HEAD` for the current branch head.

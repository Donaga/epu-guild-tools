# D07 gathering controls candidate — 2026-12-10

Branch: `feat/gathering-controls`, based on foundation `8f1ab9a`.
Worktree: `C:/Users/Owner/.codex/worktrees/roadmap-gathering-controls/epu-guild-tools`.

## Candidate scope

The existing route HUD and `/epu route` now expose Skip, Avoid 100 yd, Rejoin, Clear avoids and Stop. `next` remains a skip alias. Avoids are 100-yard map-scaled circles centered on the current target; they filter recorded destinations, not travel paths. They last for this route pass only. All-avoided routes remain open for explicit recovery. Rejoin chooses the nearest remaining eligible point without marking the old target visited. Skips remain consumed after clearing avoids. New passes reset all controls.

After 30 seconds without getting at least five yards closer to the best observed target distance, the HUD suggests checking terrain and using explicit controls. Missing position or facing resets this observation. This is lack-of-progress advice, not detection of terrain, live nodes, or actual harvests. There is no movement automation and no guarantee of safe or optimal routes.

## Validation

- `tests/run_all.py gathering`: PASS, 92 checks (22 new D07, 70 existing gathering market).
- Full repository suite: PASS, 3,090 checks in 140 seconds on the final code and tests.
- E06 live-client checklist, actual inaccessible terrain, scaled HUD rendering, combat/secret-position client behavior: **NOT RUN**.
- No release, merge, deployment, installed-addon change, Discord message, private live-data exercise or game reload.

## Integration hooks and gates

- Self-contained route HUD; no shared navigation hook required. `UI.lua` and `CommunityUI.lua` are untouched.
- External GatherMate adapter block and OptionalAddons contracts are untouched. E05 adapter integration must retain the `Points` output coordinate contract; combined tests remain the integration owner's responsibility.
- No SavedVariables schema, saved avoid regions, guild-sharing payload or new TOC module.
- Root may advertise the existing slash actions in shared help/navigation; that optional discovery work is not included here.
- D07 is a testable implementation candidate, not a verified live workflow. E06 remains an external live-validation gate.

## Publication

Tested source head: `8da201a3bc241be65bb5381e179be8f4afc02a04`.
Draft PR: https://github.com/Donaga/epu-guild-tools/pull/128 targeting `feat/roadmap-foundation`.
This publication-record commit changes documentation only; use `git rev-parse HEAD` for the current branch head.

# D10 gathering source evidence candidate — 2026-12-10

Branch `feat/gathering-source-evidence`; worktree `C:/Users/Owner/.codex/worktrees/roadmap-gathering-controls-sources/epu-guild-tools`.
Base: E05 `feat/optional-market-contracts` at `95a9f3a2268ac57cc4bc34b940c96ca3a2bee895` (PR #123). This is an explicit dependent use of the E05 GatherMate adapter block, not a replacement for its contract registry.

## Scope

Source tags survive deduplication; source counts, UiMapID, client interface, addon version and unknown map/data revisions are exposed on preview and in route source reports. Reports distinguish historical coordinates from live nodes. Deferred provider errors roll back all external provenance and retain standalone routes.

See [research and exact limitations](gathering-interoperability-2026-12.md). Only installed public source/TOCs were read. No private SavedVariables/data, third-party data bundles, installations or live actions. Routes exchange is blocked on an unverified supported contract, map/avoid semantics and data provenance, not falsely marked complete.

## Integration hooks

- Integrate E05 PR #123 first; do not overwrite its OptionalAddons.lua or contract docs.
- D07 PR #128 remains the controls dependency. This metadata patch is based on E05, not D07/D08: root must preserve D07/D08 route command branches and route fields when combining `sourceEvidence` and the `sources` action.
- `GatheringRoutePreview` adds a fourth return; existing consumers retain their existing three returns. Source tags and evidence are detached from saved coordinate catalogues.
- Root may surface fourth-return metadata beside the Market preview. No shared UI file is changed. Route start/source slash reporting is usable now.
- Full D10 and E06 remain incomplete: no Routes exchange, live provider test, installed-addon replacement, movement, release, merge or deployment.

## Validation and publication

Focused gathering tests: 83 checks passed (13 new source checks, 70 existing gathering checks).
E05 optional contract/consumer/market tests: 60 checks passed.
Full repository suite: PASS, 3,097 checks in 72 seconds.
Tested source head: `515d38dd69f11c6bbea809e894cf0383b60e7c45`.
Draft PR: https://github.com/Donaga/epu-guild-tools/pull/145 targeting `feat/optional-market-contracts`.
This publication-record commit changes documentation only; query the current branch head for CI checks.

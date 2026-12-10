# D10 EPU route review exchange candidate

Branch: feat/epu-route-exchange. Worktree: C:/Users/Owner/.codex/worktrees/roadmap-gathering-controls-exchange/epu-guild-tools.
Base: feat/roadmap-integration at 620dcbc (exact base recorded below). Separate modules and TOC entries only; no GatheringRoute external adapter, shared UI, private configuration or installed-addon edits.

Candidate: explicit export of bounded EPU personal recordings; versioned coordinate/context import into a transient review window with no start/apply/save or sharing. Read [format, primary-source research, license observations and limitations](epu-route-exchange.md). Routes remains blocked on a verified supported interface/metadata/avoid contract; do not label this an adapter or full live exchange workflow.

Integration hook: ns.ShowEpuRouteExchange(itemID), or /epu routexchange [itemID]. TOC load order and slash chaining are included. No other root UI hook required. Do not turn review snapshots into active routes implicitly. Existing skip/avoid/rejoin/session modules are unchanged.

Focused validation: 40 synthetic checks pass, including actual window buttons, boundary/malformed/secret/context rejections, provider isolation, stale review clearing and active-route/session noninterference. All live/E06 gates NOT RUN. Full-suite/source head/PR recorded after validation.

## Validation and publication

Exact base: 620dcbc9309dea2b50db1bade5ddf6915f19406e.
Tested source head: dccaa7e2aff3481b835538f4a4bc4a48aa385eb8.
Full local repository suite: PASS, 4,503 checks in 77 seconds, including 40 new route-exchange checks.
Draft PR: https://github.com/Donaga/epu-guild-tools/pull/180, targeting feat/roadmap-integration.
Source-head CI runs: 48585185931 and 48585222393 (pending at this publication record; check exact final head before integration).
This publication record changes documentation only. All live/E06 gates remain NOT RUN.

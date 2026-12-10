# D10 EPU route review exchange candidate

Branch: feat/epu-route-exchange. Worktree: C:/Users/Owner/.codex/worktrees/roadmap-gathering-controls-exchange/epu-guild-tools.
Base: feat/roadmap-integration at 620dcbc (exact base recorded below). Separate modules and TOC entries only; no GatheringRoute external adapter, shared UI, private configuration or installed-addon edits.

Candidate: explicit export of bounded EPU personal recordings; versioned coordinate/context import into a transient review window with no start/apply/save or sharing. Read [format, primary-source research, license observations and limitations](epu-route-exchange.md). Routes remains blocked on a verified supported interface/metadata/avoid contract; do not label this an adapter or full live exchange workflow.

Integration hook: ns.ShowEpuRouteExchange(itemID), or /epu routexchange [itemID]. TOC load order and slash chaining are included. No other root UI hook required. Do not turn review snapshots into active routes implicitly. Existing skip/avoid/rejoin/session modules are unchanged.

Focused validation: 40 synthetic checks pass, including actual window buttons, boundary/malformed/secret/context rejections, provider isolation, stale review clearing and active-route/session noninterference. All live/E06 gates NOT RUN. Full-suite/source head/PR recorded after validation.

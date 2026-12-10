# D10 explicit imported route navigation

Branch: feat/epu-imported-route-start. Base: feat/epu-route-import-apply (#186) at 473f783ed2808b7bf523ecbf772c81dbf857bf5f.
Worktree: C:/Users/Owner/.codex/worktrees/roadmap-gathering-controls-start/epu-guild-tools.

Adds Start reviewed route to the independent exchange window. Saved private text is required; no automatic start on opening, importing, confirming save, browsing or refreshing. Review shows replacement/session scope, retained same-map avoids and current rank/requirement. One-use start token expires after 60 seconds or text/route-state changes. Fresh click validates saved record, item/profession/skill, client/map context and finite zone dimensions before mutation. Failed starts leave route/session untouched.

GatheringRoute now has one common start helper for normal and imported points. Imported starts preserve active same-map avoids and reuse existing skip/rejoin/clear/stop/progress/fallback/zone-exit behavior. Stops previous measurement without auto-starting a new one. Points are copied into route memory, never merged into shared/personal/provider catalogues. Unknown capture age/revisions and unauthenticated sender provenance stay disclosed. Routes adapter and payload avoid exchange remain unsupported.

Eligibility is provider-free and mirrors existing EPU standard thresholds in GatheringRouteEligibility.lua, tested against GatheringMarket catalog to catch drift. Unknown requirements and unavailable live skill IDs/ranks refuse imported start. Root may later centralize the shared threshold accessor; no GatheringMarket ownership changes were needed here.

Integration: stack after #186/#180. Existing ShowEpuRouteExchange/slash opens the flow. New PreparePrivateRouteStart/StartPrivateReviewedRoute APIs own the reviewed explicit action; StartImportedGatheringRoute and GatheringRouteStartContext are controller hooks, not refresh actions. TOC includes the eligibility module. No shared UI or optional adapter block edits.

Focused validation: 84 checks pass (24 new navigation checks plus 60 exchange/import). Full suite/source head/PR recorded below. Live-client/rendering/clipboard/E06 gates NOT RUN. Simulated navigation validates controls and state, not safe terrain, live nodes or a complete live workflow.

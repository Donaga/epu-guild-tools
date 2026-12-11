# D10 confirmed private route import follow-up

Branch: feat/epu-route-import-apply. Base: feat/epu-route-exchange (#180) at 8bbec1be6a4dd911b03bd3f3d9dd76a7b650557f.
Worktree: C:/Users/Owner/.codex/worktrees/roadmap-gathering-controls-import/epu-guild-tools.

Adds exact-scope preview plus explicit one-use confirmation to save one route into a bounded character-private collection, separate from shared herbSpots. Fresh current map/project/interface, payload, provenance/age/avoid fields and collection capacity are validated again. Atomic additive write only, stable canonical identity, duplicate no-op, collision/unsupported/corrupt store refusal, no overwrite, autostart or publication. Browse saved routes supports retrieval/re-export after closing/reload. Map/data revisions and capture age remain unknown; savedAt is not capture time. See [format and workflow](epu-route-exchange.md).

Integration: stack after #180. Existing independent ShowEpuRouteExchange API/slash remain. PrepareEpuRouteImport, ApplyEpuRouteImport, PrivateEpuRouteIDs and PrivateEpuRouteText expose the safe private workflow. No shared UI, protocol, active-route or measured-session edits. Imported routes are stored for explicit review/re-export, not silently merged into navigation or guild recordings. Routes adapter and avoid-region exchange remain unsupported; such inputs are rejected.

Focused tests: 60 pass (40 prior exchange plus 20 confirmation/persistence/UI checks). Full suite/head/PR recorded below after validation. All live/E06/client clipboard/rendering/localization checks NOT RUN; synthetic controls are not a full live workflow.


## Validation and publication

Tested source head: b60e1895806cf1042a031cb0e72a819e9ba30772.
Full local suite: PASS, 4,523 checks in 87 seconds. All six source-head CI checks passed (runs 48587356763 and 48587383351).
Draft PR: https://github.com/Donaga/epu-guild-tools/pull/186, stacked on #180.
This validation record commit changes documentation only; final branch head CI is checked separately before handoff. Live/E06 remains NOT RUN.

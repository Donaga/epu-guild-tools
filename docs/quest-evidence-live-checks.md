# Quest progress — released evidence viewer and remaining checks

The read-only viewer and duplicate-step Attune fix are released in stable 0.47.2 and installed on the owner's PC. Native/Questie turn-in rows and current-character Attune percentages/counts were observed. These are partial observations, not a completed C09 acceptance run. See the [current ledger](roadmap-status-2026-12.md) and [checkoff sessions](remaining-live-checks-0472.md).

## How to open

Use `/epu questprogress` (alias `/epu readiness`), Member tools → Quest progress, or Find a tool → Quest progress. Dungeon event preparation also offers Review quest evidence beside its existing manual readiness action.

Enter a numeric quest ID and choose Check quest ID to query the game. Completed means a readable true native completion flag or a turn-in observed this login. Not flagged complete is the API's readable false, not a statement about access, quest availability, the whole chain, or readiness. Unknown includes unavailable APIs, unreadable values and invalid context.

Questie's supported callbacks report turn-ins observed this login. They do not provide historical completion lookup. The source remains labeled Questie-reported when native completion is not confirmed. Duplicate objective callbacks do not duplicate quest observations. At most 128 observations are retained in memory; they reset at reload/logout.

Click Read Attune progress to snapshot the installed compatible provider's current-character runtime records. This does not scan guild members, inspect other toons, write provider data or import readiness. Attune is optional. The internal read adapter accepts only the inspected Forever version 16001-51 and validated data shape; future versions require review. Its percentage and stored step marks are provider reports, which can include inference or manual marks. The read time is when EPU inspected the table; the underlying record's age is unknown. Read again after provider changes.

No chain is matched to an EPU dungeon by name, and no source updates manual dungeon readiness, event signup, guild chat, Discord or saved XP. Missing progress never marks someone ready. The existing manual readiness page remains the place to record that decision.

## Source inspection

Inspected installed Questie 12.19.1 `Public/README.md`, `RegisterOnReady.lua`, `RegisterForQuestUpdates.lua`, and `Enums.lua`. Questie documents its public API as stable and safe once ready. The adapter uses readiness and named turn-in enum callbacks, without reading Questie's private completion database. Upstream: [Questie](https://github.com/Questie/Questie).

Inspected installed Attune 16001-51 `Attune.lua`, `AttuneData.lua` schema and TOC. Forever identity uses the player's first and last name. Progress uses exact current-character `Attune_DB.toons[key]` records and `Attune_Data` descriptors. Quest acceptance marks differ from completion marks; provider percentages can reach 100 through mechanisms other than a native completion flag. No provider code or dataset is bundled. This internal schema is not advertised as a supported Attune API.

## Remaining acceptance checklist — partial observations recorded

- [ ] Fully quit/restart WoW when upgrading from a version without the quest-evidence files; the owner already completed the initial restart. Record a new tester's actual version separately.
- [ ] Open the view from slash command, Member tools, tool search and event preparation.
- [ ] With neither provider loaded: native checks still work, optional sources explain absence, no Lua errors.
- [ ] Check a known completed quest ID and a known incomplete ID; verify native states against the game.
- [ ] Turn in a quest with Questie 12.19.1 loaded: a single row records source evidence despite multiple objective callbacks.
- [ ] Open before Questie becomes ready; verify observation begins when ready without repeated subscriptions.
- [ ] Read Attune 16001-51: exact current character only; compare displayed percentage and stored marks with its UI. No other toon or guild survey is read.
- [ ] Change provider progress: old snapshot stays labeled; explicit reread refreshes it.
- [ ] Unsupported version / malformed or absent provider records: show unknown, preserving manual readiness and source data.
- [ ] Reload and switch characters: no session evidence or Attune snapshot leaks between characters.
- [ ] Confirm no event signup, manual readiness, provider database, guild/Discord message or XP total changes from opening/refreshing the view.
- [ ] Large UI scale and font: labels wrap; scroll and previous/next controls remain usable.

Record exact client/provider versions, package/source identity and per-subcase results. Automated mocks verify behavior and boundaries; they do not constitute these live checks. Automatic dungeon attunement mapping remains excluded.

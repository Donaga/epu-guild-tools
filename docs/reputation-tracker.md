# Reputation tracker — 0.47.0 candidate

Unreleased source candidate. The installed 0.46.0 quest-progress pilot is unchanged until a separate deployment. New files require a complete WoW restart when installed.

## Open and browse

Use `/epu rep` (`/epu reputation` or `/epu reps`), Member tools → Reputation, Find a tool → Reputation, or the shortcut in Personal trackers → Rep/PvP.

- Search factions and personal notes. Filter by native/custom category, standing, tracked factions, or factions changed this login.
- Sort by category, name, standing, closest goal, or session gains.
- Open Details for progress toward the next standing, your chosen rank goal, observed gains/losses/net rate and an estimated time to that goal.
- Track favorites and optionally assign your own category, such as Profession unlocks or Dungeon factions. Blank custom category restores the native category.
- Save personal notes about a reward, vendor, turn-in or next action. Notes are user-entered; the addon does not claim those rewards are currently available.

Categories follow the native Reputation list, including nested headers and headers that themselves have reputation. The addon does not expand, collapse, change watched factions, toggle war or move any native settings. Expand headers in the game's Reputation pane to discover factions hidden by collapse; absent rows are not assumed to have zero reputation. Readable reputation data remains visible if private history storage is unavailable, with an explanation.

## What the numbers mean

Native cumulative standing changes are the amount source. A first observation is a baseline, not earned reputation. Repeated updates do not duplicate gains; unreadable, missing and changed-character contexts break the baseline so a later observation cannot fabricate a gain across the gap. Positive and negative deltas are separate, and net reputation per hour uses this login's observed net change. The system does not parse English chat messages or attribute reputation to a particular quest or mob.

Standard standing goals use verified native standard thresholds; special/friendship/paragon/renown or unrecognized bars have no guessed target distance or ETA. Reaching Exalted is distinct from a further reward cycle. A nonpositive observed rate provides no ETA. Actual future rate, bonuses and eligible turn-ins can change.

History stores daily gained/lost summaries for this character and verified region/realm. Today and the last 7/30 local calendar dates include today. Daily summaries have **no automatic expiry**. If a saved day overlaps a requested period boundary after a timezone change, the exact period total is unavailable rather than splitting a daily amount. Future-dated saved days remain preserved and are excluded from current totals with a clock warning. They start when this tracker observes changes; previous or offline gains cannot be recovered. Reloads keep daily summaries and private preferences but start a new session baseline. Future or malformed saved formats are preserved read-only. Progress, notes, favorites and goals are private and are not synced to the guild, Discord or the helper.

## API sources

The native data fields and update event were checked against [Blizzard's generated ReputationInfo documentation for Forever](https://github.com/Gethe/wow-ui-source/blob/forever/Interface/AddOns/Blizzard_APIDocumentationGenerated/ReputationInfoDocumentation.lua), [FactionData by index](https://warcraft.wiki.gg/wiki/API_C_Reputation.GetFactionDataByIndex), [legacy GetFactionInfo](https://warcraft.wiki.gg/wiki/API_GetFactionInfo), and [UPDATE_FACTION](https://warcraft.wiki.gg/wiki/Event_UPDATE_FACTION). The legacy lookup uses faction ID return 14 rather than row index or localized name as identity. API documentation is source evidence, not live client acceptance.

## Live acceptance — NOT RUN

- [ ] Fully restart after installing and open `/epu rep`; compare several standings/progress bars with the native Reputation pane.
- [ ] Expand a collapsed native group, refresh and verify new factions/categories appear; collapse it again and verify the coverage warning, without EPU changing native settings.
- [ ] Confirm a header with its own reputation is shown and nested categories are correct.
- [ ] Exercise search, standing/category filters, tracked/changed filters, every sort, clear filters and page navigation.
- [ ] Track a faction, set a standard rank goal, save a note and custom category. Reopen/reload and confirm those preferences remain private and remembered.
- [ ] Gain a small amount of reputation. Compare exact native increase to this login, today and 7/30-day figures. Duplicate updates must not add it again.
- [ ] If convenient, observe a normal reputation loss; do not deliberately harm a useful reputation just to test. Confirm separate loss and net figures.
- [ ] Naturally cross a standing boundary and verify the cumulative amount remains correct. Initial login/newly discovered faction must add zero earned reputation.
- [ ] Reload: daily summaries persist, session totals restart, and no offline gap is counted as earnings.
- [ ] Switch to another toon/region: no history, goals or notes leak between identities. Unsupported private formats remain preserved without writes.
- [ ] Verify special or unknown reputation models do not display a guessed standing goal/ETA. Zero or negative session rates show no ETA.
- [ ] Check large fonts/UI scale, long localized names, empty results, long category lists, scrolling after shorter results and stale menu clicks after a character change.
- [ ] Confirm no guild/Discord messages, provider queries, mail actions or changes to native watched/war/header settings occur.

Record exact client/candidate versions and real observations in `reputation.native` evidence. Automated fixtures do not mark this checklist PASS.

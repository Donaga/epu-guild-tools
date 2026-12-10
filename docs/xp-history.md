# Private XP history

The XP history window sits alongside personal gold history. It records observed player XP, grouped as quests, creature kills, exploration and other/unclassified. Source totals sum to observed XP; source notifications never create XP by themselves. No XP history is sent to guild chat, addon sync, Discord or helper snapshots. Existing farming sessions and the rate bar are separate and unchanged.

## Region and realm scope

Forever can legitimately return an empty `GetRealmName()` because character names are regional. `ns.GetXPHistoryScope()` returns `(key, label, known)`. When `ns.RegionalNames()` is true, a readable successful public `GetCurrentRegion()` integer from 1 through 5 gives a typed key such as `@region:1` and the display label **Region 1**. Numeric labels avoid assuming a geographic mapping. This is the client API's reported region, not independent proof of server geography. No portal CVar, locale or invented default is used. Missing region APIs may retain an existing nonempty actual-realm identity for compatibility. Wrong-type, out-of-range, secret or failed regional API results stay unknown.

Ordinary realm-based clients always retain their actual nonempty realm identity; an available region API cannot collapse their different realms. Completely unavailable scope returns `"", "Unknown scope", false`, ensuring the heading is never blank. Scope changes invalidate pending attribution and reset the session baseline before new gains are recorded.

Previously recorded `realm=""` history remains **unscoped**. It is never silently assigned to the currently reported region. `ns.GetXPUnscopedSummary(since, untilTime, thisChar=true)` uses the same raw/hour/day/source and character filters but selects only that empty legacy scope. Known-scope totals exclude it. The UI may show the all-time unscoped amount separately so older gains remain visible without implying that they belong to Region 1 or any other scope. Raw, hourly and daily legacy records are not rekeyed by these queries.

The [GetCurrentRegion API reference](https://warcraft.wiki.gg/wiki/API:GetCurrentRegion) documents numeric IDs and notes portal/region mismatch caveats. No primary geographic ID mapping was established for this Forever build, so the display deliberately uses the returned ID instead of claiming US/EU/etc. Actual Forever runtime behavior remains a live-check item.

## Amounts and source evidence

`UnitXP("player")`, `UnitXPMax("player")` and `UnitLevel("player")` establish a fresh baseline for each login and character/realm context. A same-level increase supplies the authoritative gain. One exact level increase uses the preceding maximum minus preceding XP plus current XP. A reset arriving before the level API settles gets a short deferred recheck. Multiple levels, unexplained negative/reset readings, changed maxima and unreadable/secret readings reset the baseline and retain a visible **unobserved interval count**. That count is not an invented amount of missing XP. Previously saved/offline XP is never subtracted from a new login baseline.

Sources annotate those exact gains using a bounded three-second window, with one reconciliation timer and up to 128 recent gains, observations and dedup identities. Attribution requires a unique equal-amount gain and consistent source category. Sources may arrive before or after the XP update. Duplicate quest event/chat notifications do not add XP. Equal award ties, conflicting sources, expired evidence, coalesced multiple-source amounts and capacity overflow remain other/unclassified. Numeric `QUEST_TURNED_IN` rewards require an actual quest ID. Quest IDs are briefly deduplicated; no completed-quest names or chat text are stored.

Kill parsing uses only the supported named-creature `COMBATLOG_XPGAIN_FIRSTPERSON*` and `COMBATLOG_XPGAIN_EXHAUSTION1/2/4/5*` native runtime formats, taking their main awarded-XP argument. Quest chat uses `ERR_QUEST_REWARD_EXP_I`; exploration uses `ERR_ZONE_EXPLORED_XP`. Missing, unsupported or nonmatching formats leave the gain unclassified. Localized positional `%1$s` / `%2$d` arguments are supported. Generic unnamed XP messages do not prove a kill. There is no English text fallback, combat proximity heuristic, profession/gathering guess or unsupported source category.

Rested and other bonuses are already inside the observed bar delta. The parser does **not** add bonus amounts again. Native format modifications or client differences can reduce attribution; they cannot increase total observed XP.

## Retention and time precision

`EPUGuildDB.xpHistory` schema 1 is private account data, with realm and full-character keys on every contribution:

- `entries`: newest 2,000 observed gains (`t`, `realm`, `who`, `xp`, `source`). An interim `pending` field is cleared on finalization/login/context invalidation; it never licenses later attribution after a reload.
- `hourly`: older contributions grouped into local-hour intervals with recorded day boundaries and realm/character/source totals. Kept for 90 elapsed days.
- `daily`: expired hourly totals become permanent local-calendar-day summaries. Daily summaries have **no automatic expiry**.
- `gaps`: permanent daily counts/reasons for unobserved intervals. Counts describe coverage rather than missing XP amounts.

Moving a contribution between tiers removes it from the earlier tier; it is not counted twice. The newest raw rows can be older than 90 days when little XP is earned. This preserves their exact timestamps until they exceed the raw count limit.

Calendar periods use local midnight/calendar-day/month changes, not a fixed 86,400-second assumption. DST days can have 23 or 25 hours; half-hour offsets retain local-hour boundaries. Stored day boundaries are kept when aggregating, with coarse coverage where a requested range cuts an archived interval. Changing the computer's timezone cannot restore old per-award timestamps.

A summary that overlaps only part of an hour/day includes its **whole retained aggregate** and marks `coarse`; this is an overlapping-period estimate, not an exact arbitrary-range total. Adjacent partial-range queries can therefore include the same coarse aggregate and must not be added together. For a daily archive, hourly chart columns are explicitly unavailable (`available=false`, `total=nil`): the addon never spreads a daily total across made-up hours. Whole-day/week/month buckets retain the recorded daily totals. History navigation is scoped to the selected realm/character set and clamped to its earliest recorded period before converting dates.

## UI contract

- `ns.XPHistoryCategories`: ordered `{id,label,rgb}` records, including zero-valued legend categories.
- `ns.GetXPSummary(since, untilTime, thisChar=true)` (current reported region/actual realm): `{total, bySource, coarse, unobserved, coverage}`, plus `partialDaily`/`pending` where relevant. End time is exclusive. `thisChar=false` includes this realm's other recorded characters.
- `ns.GetXPTrend(period, page=0, thisChar=true)`: day/week/month buckets with `start`, `finish`, `label`, `total`, `bySource`, `coarse`, `available`; result includes range, clamped page, older/newer availability and coverage. Day shows actual hourly intervals; week/month show local days.
- `ns.GetXPSession()`: `{xp, seconds, rate, remaining?, eta?, coverage, warning?}` for this login/current character only. Rate is observed XP per elapsed login hour; ETA extrapolates that observed pace and is not a promise. Missing/max-level bars have no ETA. Logout stops elapsed time; all-alt history never creates an all-alt ETA.
- `ns.XPHistoryLimits`: retention/evidence bounds; `dailyExpiry=false`.
- Optional `ns.RefreshXPHistory()` is called after captures/finalized attribution. Summary reads do not repeatedly refresh the UI.

An unknown future schema or malformed top-level storage shape is preserved **read-only**. Summary/trend calls return a coverage explanation and safe empty data/ranges. This version does not delete history, invent a migration, publish it, or provide an export/recovery interface.

## Source review and limits

Reviewed on 2026-12-10:

- [Blizzard-generated QuestLog documentation, live UI source mirror](https://raw.githubusercontent.com/Gethe/wow-ui-source/live/Interface/AddOns/Blizzard_APIDocumentationGenerated/QuestLogDocumentation.lua): `QuestTurnedIn` carries numeric quest ID, XP reward and money reward.
- [Warcraft Wiki QUEST_TURNED_IN](https://warcraft.wiki.gg/wiki/Event:QUEST_TURNED_IN) and [CHAT_MSG_COMBAT_XP_GAIN](https://warcraft.wiki.gg/wiki/Event:CHAT_MSG_COMBAT_XP_GAIN): corroborating event contracts. The latter may also carry non-kill XP, which is why event name alone cannot classify a kill.
- [KillLog native-template registrations](https://github.com/Aneurin/KillLog/blob/master/KillLogFrame.lua) and [documented exploration message identifier](https://wowpedia.fandom.com/wiki/UI_INFO_MESSAGE): corroborate legacy format argument positions. These are community evidence, not proof of a particular Forever build. No primary localized global-string dump was retrieved; every parser is gated by the actual available runtime format. The UnitXP wiki page was inaccessible through the browsing tool. No source text or third-party addon implementation was copied.

Synthetic tests exercise real event dispatch, source order/duplicates/conflicts, localized positional messages, secret numeric values, rollovers, retention, realm/character isolation, future schemas, DST/half-hour calendar periods, coarse archives and bounded reconciliation. Native Forever formatting, actual server XP ordering, secret-value behavior in the real client and real long-session performance remain **NOT RUN**. This is a source candidate until the separate release/profile workflow is completed.

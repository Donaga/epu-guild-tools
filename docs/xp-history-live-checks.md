# XP history live acceptance — 0.45 candidate

Every check is **NOT RUN**. The 0.44 pilot does not contain XP history. This is a separate module-scope review/profile, not a change to its published bytes, tag, archived profile or manifest. Keep all existing roadmap/manual gates. Version 0.45 remains unpublished.

| Case | Result | Observe |
|---|---|---|
| Discoverability | NOT RUN | Open from Member tools, tool search, Gold Tracker and `/epu xp`; no game action or outbound message is triggered. |
| Award/source order | NOT RUN | Compare quest turn-in, named creature and discovery gains to the native XP bar; test native message/event duplication and missing localized formats. Unknown source stays other. |
| Rested/bonuses | NOT RUN | Compare an actual rested/bonus award; total must include the native XP change once. Source percentages must sum to recorded totals. |
| Rollover and gaps | NOT RUN | Observe one level-up and missing/secret XP readings; multi-level or unrecoverable intervals must be disclosed, not invented. |
| Charts and history | NOT RUN | Daily/weekly/monthly hover/click values and previous/current navigation, zeros, pending evidence, partial periods, local calendar/DST labels and archived daily precision. |
| Privacy/scope | NOT RUN | Two characters and realms; all alts means locally recorded current-realm characters. Login/reload starts a new rate session without recounting old XP; history survives. Nothing is sent via guild or helper exports. |
| Compatibility/layout | NOT RUN | Farming rate bar/rested tracker and Gold Tracker still work; smaller displays/large text, tooltips and close/reopen remain usable. |
| Recovery | NOT RUN | Preserve private backup and last working package; no automatic history purge or unsupported future-format overwrite. Do not conduct a live restore. |

Record exact source/package hashes, client/build/locale, observer and redacted evidence. Stop a failing path and retain the error. The new unpublished profile explicitly lists only XPHistory.lua and XPHistoryUI.lua as additional modules and expands A10/E06 acceptance; it supplies no live PASS. Publisher/selector fixtures target the new version while archived 0.44 manifest validation remains supported.

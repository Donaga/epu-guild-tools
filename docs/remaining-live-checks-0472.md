# Remaining live checks — 0.47.2

Prepared December 12, 2026. The owner chose **prepare the steps, not test now**. These sessions are a practical queue, not evidence that a scenario passed. One session may need several attempts or more than one sitting. Tick a step only after observing it; mark each technical case separately if coverage differs.

Current released packages are 0.47.2 at source `3ca94a4a119710029687b0bbc4d222e4c880b4fc`. Post-release source changes in the roadmap follow-up are not installed and must be identified separately. See the [current ledger](roadmap-status-2026-12.md), [full case definitions](live-client-roadmap-matrix.md) and [release-specific record](release-evidence/v0.47.2.json).

## Before any session

- [ ] Record addon/helper/bot versions, client build, optional-addon versions, roles, locale and relevant timezone. Confirm which exact package is running.
- [ ] Use a quiet safe location and a private record. Save/reload only when convenient; no automatic reloads.
- [ ] Keep the existing verified backup. Use disposable records or an offline copy for destructive/restore cases.
- [ ] Agree who is participating and which temporary request/event/profile is approved. Do not send mail, invite players, change ranks or post to Discord just to obtain a test result.

**Stop on:** Lua/protected-action errors, wrong recipient/quantity, unexpected stock/gold change, loss of saved history, a false success label or any security-software block. Keep the version and redacted observation; do not force a green result. Never publish tokens, connection files, private paths, character history or unredacted chat screenshots.

## T01 — personal UI, recipes and quest evidence

**People:** owner only. **First pass:** about 15–25 minutes; other locales/characters are separate runs. **Coverage:** A02–A04, A07–A12, B05, C08, C09, C12.

- [ ] Open Recipes. Search an item you know exists, combine profession/category/level/usability filters, and compare the displayed count with visible results. Clear filters and confirm the complete list returns.
- [ ] Change a page filter and a personal favorite. Reload when convenient, verify persistence, then check another character does not inherit private choices unexpectedly.
- [ ] Open Today, favorites, tool search and walkthroughs. Each control should open its named destination without creating requests or modifying game state.
- [ ] Resize affected pages, open details, and increase text/UI scale. Check long names, glyphs, wrapping, clipping and mouse targets. Restore preferred settings afterwards.
- [ ] Open `/epu questprogress`. Check one known completed and one known incomplete numeric quest ID against the game. An unflagged quest must not say the whole dungeon is unavailable or ready.
- [ ] With the supported Questie version, turn in an ordinary quest during normal play. Confirm one attributed observation; objective callbacks must not multiply it.
- [ ] Read Attune progress for the current character, compare a displayed chain to Attune, change provider progress through normal play, then explicitly reread. Opening the viewer must not alter readiness/signups/provider data.
- [ ] Repeat the supported no-provider and character-change cases when convenient. A missing/unsupported provider must remain optional and unknown. Automatic dungeon readiness remains excluded.

**Already observed:** Attune rows now display; normal-scale gold chart and XP navigation work. These do not replace the other steps above.

## T02 — stock, crafting and market evidence

**People:** owner / bank manager. **First pass:** about 15–25 minutes. **Coverage:** B03, B06, B09, B11, B12, D01, D02, D05, D06, D11, E05.

- [ ] Compare one known item's on-site bank count with its recorded bank-alt snapshot. Old/unknown ages must stay visible.
- [ ] Compare available, reserved and delivered quantities for that item. Use an approved disposable request only if arithmetic needs a controlled case.
- [ ] Open each actual profession and rescan recipes. Check that recipe coverage, output units, missing prices and unknown material demand are explained.
- [ ] For a multi-output recipe, compare requested output units with fresh craft operations and ingredient quantities. Missing/mismatched crafter evidence must not produce invented exact materials.
- [ ] Review a profit scenario without buying anything. Costs, auction cut, demand basis and freshness must be visible; market units/day must not become personal sell-through.
- [ ] Check optional inventory/sales/training providers only if installed in a supported version. An absent source is UNKNOWN, not zero or a test failure to work around.

## T03 — exact mail quantities and recovery

**People:** bank manager. **First pass:** about 15–25 minutes at a mailbox. **Coverage:** B01, B04, B08, B10 and mail.unsent-drafts.

- [ ] Approve a disposable multi-item request for a specific test alt with quantities smaller than full stacks. Record the requested and remaining quantities first.
- [ ] Prepare the combined draft. Compare every attached item/count with remaining quantities and confirm the full recipient name is the requested alt, not the main.
- [ ] Compare displayed postage with the native mail UI. Inspect any variant/random-stat warning; do not attach an unsuitable item.
- [ ] **Do not Send.** Return the attachments to bags, close and reopen the mailbox, and verify the queue can recover without duplicate credits or lost items.
- [ ] For a kit/partial-delivery scenario, keep the original request/output credits distinct from new crafts. Inspect stale request/recipient behavior using only disposable records.

## T04 — two-person guild workflows

**People:** two consenting upgraded officers/members. **First pass:** about 20–30 minutes. **Coverage:** B02, C05, C10, C11, D12 and protocol.mixed-clients.

- [ ] On an approved disposable request, have both officers review or claim it. A competing/expired claim must remain advisory; no double delivery or implied exclusivity.
- [ ] On an approved test activity, change role/going/tentative/waitlist state and compare both clients' list/detail views. No participant should count twice.
- [ ] Opt into and withdraw two disposable mentor/learner profiles. Matching must respect context/consent and must not automatically contact anybody.
- [ ] Try an approved availability poll. Availability is distinct from signup; finalization should create only one canonical event when explicitly chosen.
- [ ] Exercise one disposable supply proposal with unknown demand and one with verified evidence. Do not accept real obligations or send supplies for the test.
- [ ] Record mixed-version behavior separately. If an older client drops proof, label the workflow unsupported rather than treating stale data as agreement.

## T05 — events, calendars and timezones

**People:** consenting organizer and viewer in another timezone, with native calendar access. **First pass:** about 20–30 minutes. **Coverage:** A05, C01–C07 and calendar.native.

- [ ] Choose one approved disposable event and a future instant. Compare local/server/organizer displays on both PCs; write down each zone and the same UTC instant.
- [ ] Preview a known DST boundary separately. Do not edit either PC's clock or timezone to fake the test.
- [ ] Review the native calendar copy. A prepared draft must not be labeled published; use the native creation confirmation only for an explicitly approved test event.
- [ ] Explicitly refresh attendees and compare EPU/Discord/native response sources. An expired or conflicting snapshot must stay labeled.
- [ ] Change title/time/cancellation in the approved test record and review differences. Review must not silently overwrite the native copy.
- [ ] Test a relevant reminder, quiet hours, mute and event snooze. One revision should not generate repeated alerts. No unsolicited public announcements for testing.

## T06 — volunteer helper and cloud roundtrip (highest next priority)

**People:** organizer and one consenting assigned helper. **First pass:** about 15–30 minutes plus cloud delays. **Coverage:** E01, E02, E04, E07, E09–E11 and helper/provider boundaries.

- [ ] Confirm the current installed helper version and permanent launcher. Keep its assigned private folder; never copy another person's connection or the central bot token.
- [ ] In OneDrive use **Always keep on this device**; in Google Drive use **Available offline** or mirrored files. Confirm both PCs are connected to the same assigned connection. Do not point two cloud clients at one local directory.
- [ ] Open **Check setup**. Record each result as READY, WAIT or the actual error; a locally writable folder is not cloud proof.
- [ ] With the organizer bot and both cloud clients running, choose **Test cloud round trip** once. Recheck setup until the matching signed bot reply appears, or record WAIT/failure with timestamps. A stale reply does not pass a new probe.
- [ ] Use an approved incoming test record or a known already-authorized record. After staging, log into an approved character or reload when safe. Confirm the game imported that specific record.
- [ ] Reload/log out when convenient to save the game export. Leave the helper running, then confirm the matching bot receipt. A receipt alone does not prove an individual Discord edit or invitation.
- [ ] Record current helper observations in the organizer fleet report. Reported versions are attributed; online/game-import fields may correctly remain UNKNOWN.
- [ ] Later, use a second assigned helper and disposable records for delay/duplicate/replay/recovery cases. Do not interrupt the production connection or manufacture stale real data.
- [ ] Test automatic update/rollback only in an isolated consenting setup. Preserve configuration and the retained working version; never disable security or bypass checksum/startup checks.

**Current organizer observation:** three enabled connections had fresh signed outbound feeds on December 12; no verified upload/probe reply was visible to the read-only report. This proves bot output only, not a helper failure, online presence or successful cloud roundtrip.

## T07 — private persistence, export and recovery

**People:** owner. **First pass:** about 15–25 minutes using private/offline copies. **Coverage:** A01, D03, D04, E03, E08 and rollback.

- [ ] Navigate daily/weekly/monthly archive boundaries, hover/click known values, then export a small known gold-summary range and compare scope, amounts and precision. Daily summaries should remain saved beyond raw transaction retention.
- [ ] Set a reputation goal/note/tracked state, reload, and compare another character's private choices. Gain/reload persistence has already been reported working; preferences/isolation are separate cases.
- [ ] Use **Backup**, **Verify backup**, then **Rehearse recovery** into a new offline folder. Compare source hashes before/after. Never restore over active WoW to satisfy this test.
- [ ] Exercise history-clear cancel/confirm/stale cases only against disposable copied data. Preserve every retained tier and budget, then rehearse its recovery.
- [ ] Have a consenting volunteer follow the current support guide from a clean disposable installation. Record unclear wording or stale labels instead of guessing.

**Already observed:** snapshot/verify/rehearsal succeeded on six offline save copies; no live save was restored.

## T08 — ordinary professions, safe gathering and performance

**People:** owner during normal safe play. **First pass:** about 15–30 minutes, with other providers/locales separate. **Coverage:** A06, B07, D07–D10 and adapters.exact-versions.

- [ ] Observe native bank permission/tab changes and refreshed evidence. Do not change guild ranks or permissions as a test shortcut.
- [ ] Opt into a short known safe EPU gathering route. Exercise skip/avoid/rejoin/stop; stop on inaccessible terrain or wrong maps. No automatic movement is expected.
- [ ] Compare recorded yield/travel/pauses/loot with the actual opt-in session. Forecasts must stay distinct from observations.
- [ ] Review/export/import only an EPU-owned disposable route. Third-party Routes automatic import/avoid exchange remains unsupported; use its own UI separately.
- [ ] Record real client profiler measurements during a representative refresh and bounded widget behavior. Fixture timing cannot pass the actual frame-time case.

## Result note to return

```text
Session and subcase:
Exact installed version/source/package:
Client/provider/helper versions and roles:
Observed result: PASS / FAIL / NOT RUN / REPORTED ONLY
Expected versus actual:
Private evidence reference (redact before sharing):
Any mutation, cleanup or recovery needed:
```

Send one session at a time. A reported pass applies only to its described observation; it does not automatically complete every linked roadmap row or the archived 68-case release matrix.

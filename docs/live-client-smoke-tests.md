# Live-client smoke tests: roadmap foundation

This is a reproducible **manual validation plan**, not a test execution report. Every result starts **NOT RUN**. CI simulations, a mock Tk surface and source inspection do not establish a live WoW pass. Record the exact candidate commit/package under test; do not infer behavior from a newer checkout or label unfinished roadmap items complete.

## Evidence and environment record

Copy this block into a private test report and fill it in before testing. Share only the redacted evidence needed to reproduce a failure.

```text
Run date/time and local time zone:
Tester / character role (member, bank manager, officer, inviter, helper):
Candidate version and exact Git commit:
Installed addon version / companion version / helper version:
WoW client flavor, version, build and interface number:
OS version / display resolution / UI scale / locale:
Character level/class and relevant profession or weapon proficiency:
Local time zone / server time / event organizer time zone:
Optional addons and exact versions (especially bag, tooltip, auction, calendar):
Cloud provider and helper test mode (isolated or normal):
Saved-data backup location (private; redact user paths in shared reports):
Baseline Lua errors and interface-actions-failed count:
Test IDs run:
Result for each: PASS / FAIL / NOT RUN
Observed behavior and screenshot/log reference:
Expected versus actual:
Blocker, limitation or reason NOT RUN:
Rollback performed and verification:
```

Use **PASS** only when the stated behavior was observed on the named client. Use **FAIL** when observed behavior contradicts the expected result. Use **NOT RUN** for missing fixtures, missing permissions, unavailable platforms/APIs or unimplemented controls. A limitation can be recorded separately; it is not evidence of a passed feature. Record partial coverage instead of marking a whole area passed.

## Safe preparation and role matrix

- Quit WoW before copying SavedVariables or restoring a backup. Preserve the complete pre-test saved data outside the addon installation; do not include account paths or connection secrets in a public report.
- Perform destructive-history confirmation only in a disposable test profile or copied test installation with deliberately seeded, disposable gold history. **Never confirm against the player's real permanent history.** If no disposable environment exists, run the cancel test and mark confirmation/restore **NOT RUN**.
- Use cheap test items and a consenting officer's disposable/test requests. Preparing a mail is allowed; **do not press Send** in these smoke tests. Remove attachments and return them to bags afterwards. Do not pay COD, change guild permissions or take another member's stock for a test.
- Do not disable antivirus, bypass checksum/startup validation, override allowlisted download sources, or run a quarantined executable. A natural security block is evidence to inspect, not a reason to evade protection.
- Never force a reload in combat. Reload/log out only when safe and chosen by the tester. Do not send chat, invites, approvals or Discord announcements merely to exercise a control.
- Preserve unrelated addon and bot/helper configuration. Test with the guild's normal optional addons first, then reduce conflicts only in an isolated profile if needed; record the exact addon set for each result.

| Role | Required safe observations | Permission boundary |
|---|---|---|
| Ordinary guild member | Recipe filtering/explanations, responsive UI, request item stock evidence | Cannot approve or prepare officer-only deliveries |
| Bank manager / authorized officer | Recipient and quantity preflight, stale stock evidence, draft review | No auto-send; permission comes from existing game/addon policy |
| Inviter | Invite list visibility and explicit chat preparation if touched | Helper approval never grants `/ginvite` rights; no invitation is sent in this checklist |
| Approved helper without officer rank | Helper health/update report, own permitted relay state | No new approval/announcement rights |
| Officer helper | Same update/report behavior and existing officer-scope label | Connection folder does not create in-game officer privileges |
| Organizer and non-organizer | Native calendar evidence and own-source response display | Preparing/opening a draft is not publication; no automatic Create |

## A01: protect permanent gold history

### A01-1: preview and cancel

1. Open **Gold & Budget Tracker** and record the visible totals, selected character scope, budgets and graph preference.
2. Select **Clear History** without confirming. Verify the preview explicitly names transaction count, hourly totals and permanent daily summaries. It must state **all characters and all realms**, regardless of the viewing filters, and warn that the action cannot be undone inside the addon.
3. Confirm that merely opening the preview has not changed any total or budget. Choose **Cancel**; verify all data and preferences remain.
4. Open the preview again, close the tracker, then reopen it. A stale confirmation must not silently remain actionable.

Expected: preview and cancel are non-destructive; no shared Blizzard popup or protected-action error occurs.

### A01-2: confirmation and stale-preview handling, disposable profile only

1. Seed the disposable profile with known raw transactions, hourly history and daily archive totals for more than one character/realm. Keep a backup and record expected totals.
2. Open the clear preview, then create a harmless recorded gold change in that disposable profile or otherwise use the prepared isolated fixture to change its history. The old preview must require a fresh review instead of deleting newly changed data.
3. Open a new preview and explicitly choose **Confirm clear**. Verify all three history tiers are empty and totals are zero; budgets and non-history preferences must be preserved.
4. Repeat or reopen the old confirmation if the UI allows it: no second action or stale handler should affect newer data.
5. Quit the test game, restore the disposable backup and restart it. Verify restored totals and settings. Do not test restore while WoW is running.

Expected: only current explicit confirmation clears the disclosed scope. If this fixture was not available, mark these steps NOT RUN rather than using real history.

## A02: recipe requirements and explanations

Use item IDs whose requirements and tooltip effects have been manually verified on this exact Forever build. Do not invent example loot or rely on another flavor's tooltip database. Record class, level, relevant trained skills and tooltip screenshots privately.

| Test | Steps | Expected |
|---|---|---|
| A02-1 genuine requirement | Compare one level-appropriate usable item with another blocked by level, class, trained weapon/armor proficiency or profession. Enable **Usable now**. | Actual requirements exclude the blocked item; matching item remains. No call to a protected equip/use operation is needed. |
| A02-2 red effect | Find an item whose red effect or negative attribute is not a use requirement; compare its tooltip with the game/client's actual requirement state. | Known effect text does not become a false class/skill rejection. Ambiguous red text remains explicitly unknown rather than being assumed usable. |
| A02-2b red activation ambiguity | If available, inspect red Use/Equip/Chance-on-hit text with an embedded requirement or unavailable activation. Record the actual tooltip and character state. | A trigger prefix alone must not prove usability. A reliable requirement can reject; ambiguous red activation stays unknown, even without a separate red requirement line. |
| A02-3 show excluded | Enable **Show excluded** while Usable now is on. Combine search, category, level and crafter filters. | Excluded/unknown rows show a reason; counts reflect remaining filters. This is a personal eligibility filter, not an upgrade rating. |
| A02-4 missing data | Observe a naturally uncached/incomplete item if available; wait for normal item metadata loading. | Unknown is labelled and can resolve on refresh; no guessed eligibility and no Lua/secret-value error. |
| A02-5 locale | Repeat with another available client locale and record relevant localized requirement formats. | Genuine localized requirements are recognized or conservatively unknown; no English-only false claim. Missing locale coverage is NOT RUN. |
| A02-6 reset | Clear filters, disable Usable now, then reopen Recipes. | Materials/services are browsable again; no hidden exclusion state makes the list appear mysteriously empty. |

## A03: toolbar wrapping and list layout

1. Visit Bank, Requests, Recipes, Crafters, Guild activities, Sync and any other page touched by the candidate. Record narrowest supported window width and increased UI scale.
2. Open the details panel while displaying long character/profession/category names. Enable the additional recipe controls and Show excluded.
3. Verify buttons wrap onto as many rows as needed; toolbar height includes every row, the first list row is below it, and pinned right-side controls do not overlap left controls.
4. Resize wide, narrow and back again. Search from a long scrolled list to a few results. Verify results remain visible and click/hover targets match displayed labels.
5. On Sync, combine the top chips with its separate status/sort controls. Change scope so those controls appear/disappear and check reserved height both ways.
6. Repeat open/close/resize/refresh ten times. Observe errors, lost controls, increasing interface-action failures or severe stutter. Measurements must state tool/build if claimed; visual observation alone is not a CPU benchmark.

Expected: no overlap, inaccessible controls, stale scroll position or increasing frame/error behavior. If long-name or locale fixtures were unavailable, record that gap.

## B01: delivery preview and draft revalidation

Use an authorized bank manager, an open mailbox and a consenting test request/recipient. Keep sufficient bag room for returning every attachment. Never click the game's Send button here.

1. Choose an approved request or a combined set for one full first-and-last recipient name. Record request revisions, remaining quantities and known carried stacks.
2. Open the candidate's delivery preview. Check recipient, each item, requested/available/planned quantities, combined attachment slots, shortages and blockers. Opening the preview must not move items or change delivery status.
3. **Before preparing:** alter the disposable request's recipient or approved quantity, or split/move/remove the cheap test stack in bags. Try the old preview action. It must revalidate, refresh or reject stale state rather than silently attach the old plan.
4. Reopen a fresh preview and choose the explicit preparation action. Compare the actual WoW draft's full recipient and attachment quantities with the plan, including partial stacks and multiple requested items. It must not send mail or mark those requests delivered merely because a draft was prepared.
5. Check postage displayed by the **game's current draft** after attachments are ready. Compare EPU's known postage with that displayed value. Before a draft exists, or if the API cannot supply postage, EPU must say unknown/available after preparation, not invent a price.
6. Change the actual draft recipient to another complete test name, alter/remove one attachment, or add money/COD without sending. Use the explicit draft-review action. Check that mismatches and unconfirmed fields are identified. Restore/clear the disposable draft afterwards.
7. If the approved request changes or is fulfilled elsewhere while the draft is open, review again. It must explain that the request snapshot changed and require manual checking.
8. Close/reopen the mailbox, test a full/locked bag fixture if available, and inspect an ordinary member's UI. Preparation must fail safely when unavailable; member UI must not acquire officer actions.
9. Remove all attachments, clear the draft and verify cheap items returned to bags and requests remain undelivered.

Expected: snapshot-bound preflight is advisory and current; there is no SendMail hook or replacement of Blizzard's Send button. The final game send remains the player's explicit responsibility. A missing candidate UI action is NOT RUN or a release blocker to investigate, not a simulated pass.

## B03: stock freshness where decisions are made

1. Open an item/request with recorded bank-alt stock while away from the guild bank. Inspect **Stock check** near Request/Approve/Fill details. It must name holder, record age, physical count and available-after-requests meaning.
2. Open the actual guild bank and a loaded tab containing the same item. Compare the game's physical count and EPU evidence. Only checked matching live guild-bank stock should claim a live check; bank-alt snapshots must remain recorded even while the guild bank is open.
3. Try a waiting/restock item and an item with unknown timestamp. Unknown age or absent stock must not look fresh or live.
4. Refresh/reopen details after a normal stock update. Evidence should refresh once, without duplicate Stock check/confidence sections. Inspect both member and bank-manager views.

Expected: stock is labelled by evidence source and age; displayed reservations remain estimates rather than a guaranteed cross-client lock.

## E01: packaged helper failures and report privacy

Use a disposable helper app home and copied test connection owned by the tester, or use existing natural failures with the organiser's review. Do not edit live connection secrets or weaken downloader validation to cause an error. If a failure cannot safely be produced, mark that case NOT RUN; source-level injected tests are separate CI evidence.

1. Record the exact packaged helper version, Windows build, app-home isolation, security provider and normal helper status. Confirm the stable shortcut starts the intended app and preserves pause/startup preferences.
2. Select **Check for updates**. A normal current-version check should leave the helper working; no shared-folder or game state should change merely from checking app updates.
3. For an existing safe failure, check that the displayed stage distinguishes release lookup, download, checksum/package validation, Windows startup check or restart preparation. Record the numeric WinError/errno/HTTP code if available; do not infer antivirus as the cause solely from WinError 5.
4. Open **Update details**. It must offer the appropriate next step and `%LOCALAPPDATA%\EPUGuildSync\updates.log` location. Access-denied guidance should suggest reviewing security notifications and file permissions without disabling protection.
5. Select **Copy update report** and paste into a private plain-text editor. Review before sharing. Check for failed stage, safe code and remedy, and verify that it contains no connection keys, tokens, personal folder paths, signed download URLs or raw exception text. Do not post a real secret as a test fixture.
6. Where a safe isolated restart-preparation failure exists, confirm the running app stays open; automatic minimized retries should back off instead of repeating every second. Explicit **Restart to update** may retry after the tester resolves the blocker.
7. For checksum/startup rejection, verify the candidate was not manually substituted or activated. Existing verified versions/rollback behavior must remain. Do not launch a file blocked or quarantined by security software to obtain a test result.
8. Record whether the details/report describe a previous failure after a later successful check. The report is a last-failure report, not proof the current version is broken.

Expected: useful diagnostics without credential disclosure or security bypass. A Windows package smoke pass in CI is not proof this exact volunteer's security software will permit the download.

## C01: calendar evidence and known limits

Record this area's observed status even when C01 presentation work is not part of the candidate. **Do not mark C01 implemented merely because this checklist exists.** Do not publish a test event to guild members without explicit organizer consent.

- Open an EPU activity without a native copy. Opening WoW's calendar alone must not imply it is published.
- On an organizer's disposable event, preparing a native draft must remain separate from the game's Create action. On a non-organizer, inspect instructions/permission boundaries without trying to publish on the organizer's behalf.
- If the candidate includes Not published / Draft prepared / Linked / Needs review states, record a screenshot and the actual evidence supporting each observed state. Unsupported/unavailable cases remain labelled; unimplemented controls are NOT RUN.
- For an existing consenting linked event, open the native event and refresh attendees. Record snapshot source/age; after three minutes, verify the display does not present the expired session-local snapshot as current data.
- Do not change real event dates/cancellations to test matching. If a disposable fixture is approved, record local, server and Discord timestamps and any copy differences. Separate edits/cancellations remain manual unless the tested candidate explicitly adds and validates a supported action.

## Rollback and stop conditions

Stop when a new Lua/secret-value error, protected-action dialog, unexpected item/gold movement, incorrect recipient/quantity, false success/delivery state, secret in a shareable report, or unconsented guild/calendar action appears. Record the last safe step and mark the affected item FAIL; do not keep clicking to make the symptom disappear.

- Cancel the EPU confirmation or close the test window. Remove unsent mail attachments back to bags; never send a mismatched draft. Do not pay COD or change rank/permissions as a workaround.
- Quit WoW before restoring an addon package or saved-data backup. Preserve the failing test copy/logs privately, restore the known-good package and matching saved-data backup, restart and check version and totals. A downgrade may not understand a newer schema: use the paired backup, not blind copying.
- For the helper, stop only the isolated test instance, retain redacted evidence, and use the existing stable launcher's verified fallback when available. Do not overwrite live config/connection files or delete the working version to force rollback. Seek organizer review for security detections.
- If rollback cannot be completed safely, keep the affected feature/test disabled and record the limitation. Do not claim a release-ready pass.

## Result ledger

Copy one row per test/environment. Every row below is intentionally NOT RUN until a tester records actual execution.

| Area | Initial status | Required evidence | Release meaning |
|---|---|---|---|
| A01 preview/cancel | NOT RUN | Counts, scope text, unchanged totals/settings | Required before claiming safe clear UX |
| A01 confirm/stale/restore | NOT RUN | Disposable fixture and restored totals | Never substitute real permanent history |
| A02 requirements/effects/excluded | NOT RUN | Item IDs, actual tooltip/character state, filter result | Record each locale/skill case separately |
| A03 responsive layout | NOT RUN | Width/scale/locale, details open and wrapped controls | No hidden third-row overlap |
| B01 preview/draft changes/postage | NOT RUN | Request snapshot, full recipient, quantities and game postage | No auto-send or premature delivered status |
| B03 live versus recorded stock | NOT RUN | Holder, age and matching game count | No false live/snapshot claim |
| E01 packaged details/report | NOT RUN | Exact helper build and privately reviewed copied report | No security bypass or secret disclosure |
| C01 calendar evidence | NOT RUN | Organizer status, native copy evidence and snapshot age | Existing limitations stay explicit |

The release/integration owner records outstanding NOT RUN cases, known limitations and the pilot decision in the build-progress report. This document alone satisfies only the checklist-documentation portion of roadmap E06.

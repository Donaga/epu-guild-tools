# 0.45.0 pilot: a small step-by-step checkoff

This is the **0.45.0 opt-in pilot**, including the new private **XP history** window. **0.43.3 remains the stable release.** Start with the first three steps on your own character. You do **not** need to install the Discord bot or sync helper to test the addon.

Every live check starts **NOT RUN**. Tick a box only after trying it; record **PASS**, **FAIL**, or **NOT RUN** in the small form at the end. A published pilot and successful automated tests do not mean these game checks have passed.

<details>
<summary>Your verified copy — organiser-filled details</summary>


These identities were checked after publication. You do not need to calculate hashes yourself.

| Item | Your copy |
|---|---|
| Verified pilot release | [0.45.0 verified pilot](https://github.com/Donaga/epu-guild-tools/releases/tag/v0.45.0) |
| Addon download | `EPUGuild-0.45.0.zip` from that release |
| Exact source commit | `a3a496de0b5de99f8597bf250d513b2db5a01a21` |
| Addon ZIP SHA-256 | `82b7a943635a37be092a1e608a8c80568cd9e096ef7af58fa9e7ec449265f7ea` |
| Installed addon folder | The Forever client’s `Interface/AddOns/EPUGuild`; installed on this PC. Exact path is in the private handoff. |
| Private pre-install backup | `%LOCALAPPDATA%/EPUGuildPilot/backups/v0.45.0-before-20261210-202406Z` (private) |
| Previous working package | Keep the package/version recorded in that same handoff. |

</details>

## Preparation already completed on this PC

- [x] Published 0.45.0 as an opt-in pilot and verified all six official assets/manifest identities.
- [x] Backed up the previous 0.43.3 addon and 12 EPU saved-data files privately. These are the on-disk saves; the running game may hold newer unsaved changes.
- [x] Installed the verified 0.45 addon and checked 132 package files; preserved the existing `Inbox.lua` and separate `EPUGuild_Inbox`.
- [x] Left saved variables, running WoW, bot/helper programs and private connection settings untouched.
- [ ] **Your next action: quit WoW fully, reopen it and confirm 0.45.0.** All in-game checks below remain NOT RUN until you perform them.

## 1. Start safely

- [ ] If the organiser already installed 0.45.0 for you, confirm the installation handoff and skip copying files again.
- [ ] Finish anything important in WoW, then **quit the game normally and fully** before changing addon files. Do not force-stop it. A `/reload` alone does not load newly added files for the first installation.
- [ ] Confirm that the private backup location above has been recorded and the previous working package is retained. If either is missing, pause installation and ask the organiser to supply it.
- [ ] For a manual install, extract the verified **addon** ZIP and put its `EPUGuild` folder in the selected client's `Interface/AddOns` folder. The result must be `Interface/AddOns/EPUGuild/EPUGuild.toc`, with no extra `EPUGuild/EPUGuild` nesting. Do not replace `WTF`, `EPUGuild_Inbox`, connection files, bot or helper folders.
- [ ] Start WoW, enable **EPU Guild Tools** for your character, and check that the AddOns list shows **0.45.0**. Avoid running another addon update during this test. If it shows a different version or an unsupported-client warning, record it and stop here; do not edit the TOC or change guild permissions.

**Done with step 1?** You can now do the short XP check below. Nothing in these first checks needs a guild-bank withdrawal, donation, new request or event publication.

## 2. Try XP history — about five minutes

- [ ] Type **`/epu xp`**. The XP history window opens. With a fresh installation, an empty history is expected: it cannot recover XP earned before tracking began.
- [ ] Try **Daily**, **Weekly**, and **Monthly**. Hover a column, then click it to keep its amounts below the graph. Check the visible date range and source amounts/percentages. An unavailable hourly column should say it is unavailable, rather than inventing hourly amounts.
- [ ] If available, try **Previous period**, **Next period**, then **Current period**. Dates should move as labelled; navigation may stop when there is no older recorded history.
- [ ] Earn one ordinary XP award while playing as you normally would, such as a quest reward or creature kill. Note what the game shows and whether you levelled. Leave the window open and allow about **three seconds** for source evidence to settle. Check the recorded gain once, rather than adding the rested/bonus amount again.
- [ ] Look at the source and current-login rate. **Other / unclassified** is a valid result when there is no reliable source evidence. XP/hr is your observed pace this login; ETA is an estimate. A missing ETA, especially without an active XP bar, is not automatically a failure.
- [ ] Toggle **This character** / **All alts (realm)**. All alts means characters already recorded locally on this realm, not everyone in the guild or all past XP on your account. With only one recorded character, the totals may be identical.

If you do not want to earn XP now, mark the award/source check **NOT RUN** and continue with navigation. At maximum level, record that fact rather than trying to manufacture an XP gain.

## 3. Check that it is easy to find and keeps your history

- [ ] Open **Member tools → XP history**. Then open **Find a tool**, search for **XP history**, and open it there.
- [ ] Use **Gold tracker** in the XP window, then **XP history** in the Gold Tracker. Both windows should remain usable. Close and reopen XP history; controls and tooltips should still work.
- [ ] At a safe moment, with no test mail draft left open, log out normally or choose `/reload` yourself to save. Reopen `/epu xp`: recorded history should remain, while the current-login rate session starts fresh. Older XP must not be counted as a new award.
- [ ] Optional: log into another character normally, open `/epu xp`, and record what you see. Each character has its own view choices; realm and character scope should remain clear. Do not expect an alt to have history before it has been recorded.

**That is enough for a first session.** Record your results below. The optional checks that follow can wait; leave them **NOT RUN** until you have the right disposable setup.

<details>
<summary>Optional next session: recipes, bank viewing and an unsent test draft</summary>

## 4. Old tools, with viewing only first

- [ ] Open `/epu`, then **Recipes**. Search for a recipe you recognise. Verify that matching rows are actually visible, not just a result count. Try the available profession/category/character filters, then **Clear filters**. Note any unknown eligibility rather than assuming it means usable.
- [ ] Open **Bank** and inspect an item without moving it. Check the stock/snapshot information. An old snapshot is not proof that the item is physically present now.
- [ ] Open an existing request **for viewing only**. Compare **Delivered** and **Remaining** with its requested quantity. A partially delivered request should still show what is owed. Do not change its status, approve it, withdraw stock or fulfil it merely for this checklist.

### Mail draft — only with an isolated, disposable test scenario

Leave this **NOT RUN** unless the organiser has supplied a disposable test scenario and harmless test items. Do not repurpose a real member's request or real guild stock.

- [ ] At a mailbox, open that test request and review the full **deliver-to character** before using its mail-draft control, such as **Mail it**. Check that attached quantities match the **remaining** amount, not a whole stack. If the scenario has two items for the same recipient, inspect the combined draft.
- [ ] **Do not press Send.** Do not delete mail, use a collect-all action, spend gold or change request status for this check. Return test attachments to your bags with the normal mail controls and confirm the compose window is clear. If unsure, stop and ask before doing anything else.

A prepared draft is not a completed delivery. A protected-action warning is a reason to stop this path and save the error, not to disable security or retry repeatedly.

</details>

<details>
<summary>Optional next session: calendar and time preview</summary>

## 5. Calendar and time preview

- [ ] Open `/epu activities` and inspect an existing activity's displayed date/time and signups. Record your computer's named timezone and the local/server times shown.
- [ ] To try the picker, open an **unpublished draft**, use **Pick date & time**, and inspect the date/timezone preview. Do not press **Create**, **Save**, or a calendar publication button. Close the draft without publishing it. If a local time is ambiguous or invalid, keep the warning and record it rather than guessing an offset.
- [ ] If the native WoW calendar is available, compare an existing permitted test copy's time with the addon. If there is no test copy or you lack access, mark this **NOT RUN**. Do not publish an event or invite anyone for this basic check.

An addon activity is not automatically a published native-calendar event. Review/manual publication and signup evidence remain separate; seeing a row in one place does not prove all three of WoW, the addon and Discord have updated.

</details>

<details>
<summary>Optional separate session: consenting isolated sync test</summary>

## 6. Sync needs its own consent and isolated setup

**Skip this section for an addon-only test.** Your normal bot/helper setup does not need to be replaced to try XP history.

- [ ] The organiser and volunteer explicitly agree to the test and provide an **isolated test connection/folder and disposable client/account setup**. If that isolation is unavailable, mark sync **NOT RUN**. Do not switch a working guild helper to a test folder or share somebody else's connection file.
- [ ] Use only the organiser-approved helper package and assigned test setup. Keep pilot updates and optional health sharing off unless the volunteer separately chooses them. Never post `connection.json`, tokens, keys, saved-variable files or private folder contents.
- [ ] In that isolated helper, use **Check setup** and, when agreed, **Test cloud round trip**. Record the actual stage shown. A writable OneDrive/Google Drive folder alone does not prove that the organiser received anything.
- [ ] Observe the stages separately: incoming feed, local staging, game import, a later saved export, local upload, and bot receipt. Changed inbox files load at login or a player-chosen `/reload`; game results are saved by a later `/reload` or logout. A newly created inbox addon folder needs a full game restart. Do not force or repeatedly reload just because a cloud stage still says WAIT.
- [ ] If viewing `/epu timeline` on an already approved test officer/helper character, distinguish **local EPU application**, **helper-reported upload**, and **helper-reported bot observation**. Reports on disk are not live game memory. No receipt proves mail was sent, a player was invited, a native-calendar event was published or a Discord message was edited.

For provider-specific folder instructions, see [install and support](install-and-support.md#prepare-your-assigned-cloud-folder). Follow those only for the assigned isolated test connection.

</details>

## If something fails

Stop the affected check; you do not need to force-close WoW. Note the exact button/command, time, character level, client build and addon version. Copy the error message and stack if the game provides one. Keep the complete error privately, then redact credentials, private notes and personal paths before sharing relevant evidence with the organiser. Do not upload `WTF`, saved variables, the backup or connection files. A screenshot you take yourself can help with layout; none is required.

For rollback, finish safely and **quit WoW normally and fully**. Use the previous working addon package and the private pre-install backup recorded in your handoff. Ask the organiser to check compatibility and guide any saved-data restore while WoW is closed; do not overwrite active saves, delete history or restore a whole live `WTF` folder as an experiment. Restart fully after the agreed rollback and record the version and result. Keep the failing pilot package/error so the exact case can be reproduced.

## Small result record

Copy this for each session; every item starts **NOT RUN**.

```text
Date / tester:
Pilot addon version shown:
Verified source + ZIP hash: (organiser fills these)
Client version/build / locale:
Character / level / realm:
Computer timezone:
Private backup confirmed: yes / no  (do not paste the backup)

Install / restart: NOT RUN
XP window and navigation: NOT RUN
One XP award / source / bonus: NOT RUN
Save, reopen and current-login reset: NOT RUN
Recipe / bank viewing: NOT RUN
Unsent disposable mail draft: NOT RUN
Calendar / time preview: NOT RUN
Isolated consenting sync test: NOT RUN

What I tried / expected / actually saw:
Error text or private evidence reference:
Blocker / reason not run:
Rollback needed / result:
```

For a later organised acceptance session, use the [XP-specific cases](xp-history-live-checks.md), [full roadmap matrix](live-client-roadmap-matrix.md), and [environment/safety record](live-client-smoke-tests.md). This short guide does not mark those gates PASS or promote the pilot to stable. Unsupported readiness/third-party route integrations remain unsupported; they are not extra tasks for a first-time tester.

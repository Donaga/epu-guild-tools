# Candidate Discord guides — editorial draft, do not post yet

For the **unreleased 0.44.0 candidate**, verified against integration source `b087b7738436198718325980981d5269405b114d` on 2026-12-10. These are proposed messages for review, not announcements that a release or live workflow has passed. No message has been posted or pinned. All live-client/clean-install/cloud gates remain **NOT RUN** here.

Copy only one role's fenced block after the organiser approves the exact package and guide. Each block is below 2,000 characters, includes its own candidate warning, and contains no user/role/everyone mentions. Full repository URLs work when this document is read from an extracted package; they point to development documentation, not a download promised to be released.

## Members — requests first, more tools when needed

```text
**EPU member guide — unreleased 0.44 candidate; draft, do not post yet**

Start with `/epu`. Only use these candidate controls with the package your organiser has approved.

• **Request supplies:** open Bank, select an item, then **Request item**. Enter quantity/note and choose **Request**. Open the request and check the full **Mail to:** name. If **Change recipient** is offered, choose the toon and **Save changes**. Pending or approved is not delivered; check your mail before requesting again.

• **Request a kit:** `/epu kits` → choose **Recipient**, review Target/Have, then **Review missing**. For a different toon, enter known carried Have counts, including 0; a blank is unknown. Check the shown quantities before **Create shown pending requests**. Follow `/epu kitprogress`; this creates ordinary pending requests, not automatic approval or delivery.

• **Join an activity:** `/epu activities` → open the event, check local/server times, choose your role, then **Going**, **Tentative**, or **Can't make it**. For a dungeon, **Preparation** links to recorded supply/readiness evidence; unknown does not mean completed. **Signup sources** helps review disagreements. An availability poll is not an event signup.

**Useful next tools:** `/epu tools` opens Find a tool. Search **Recipe wishlist** for missing recipes, **Training plan** for observed costs, or **My other inventory** for recorded stock. Optional sources can be missing or stale. Use `/epu walkthrough` for step-by-step help; `/epureadability` for text size and participating main-control contrast.

Setup/help: https://github.com/Donaga/epu-guild-tools/blob/feat/roadmap-integration/docs/install-and-support.md
```

## Officers — review before sending or publishing

```text
**EPU officer guide — unreleased 0.44 candidate; draft, do not post yet**

Use your approved character and existing guild permissions. Candidate tools do not grant authority.

• **Deliveries:** `/epu deliveries` groups remaining bank requests by recipient. Choose **Review / resume** (or **Review draft**) and recheck the full recipient, recorded approval, remaining quantities, carried items and blockers. At a mailbox, review the fresh combined plan, then use **Prepare draft**. Inspect the native mail recipient/attachments and press **Send** yourself. Preparing a draft is not delivery. **Resume review** restores a choice, not proof of a previous send.

• **Claims:** inspect **Advisory delivery claims**. **Claim / renew (5 min)** and **Release my claim** help coordinate; they do not reserve stock or lock another officer out. Refresh and coordinate if claims compete or look stale. Older peers may not provide claim evidence.

• **Restock:** `/epu restock` → choose an item → **Review / refresh**. Edit or **Reject proposal**. **Apply minimum** sets a standing threshold; **Apply goal** sets a one-time target, replacing the item's existing policy. Delivery history is an incomplete proxy, not measured consumption. Item details show stock accounting separately.

• **Calendar:** EPU events are not automatically published. On the organising character, open **WoW calendar** → **Prepare WoW draft**, review, then press WoW's **Create**. Keep the EPU marker. Open the linked event and **Refresh open event** to review attendees. Check **Signup sources**; edits/cancellations need review in both calendars. Permissions and locks still apply.

More tools only when needed: `/epu tools`; guided steps: `/epu walkthrough`.
Help: https://github.com/Donaga/epu-guild-tools/blob/feat/roadmap-integration/docs/install-and-support.md
```

## Volunteer helpers — one assigned folder, recorded checkpoints

```text
**EPU helper guide — unreleased 0.44 candidate; draft, do not post yet**

Use only an organiser-approved package. Extract the entire helper ZIP before opening **EPU-Sync-Helper.exe**; afterwards use the permanent **EPU Guild Sync Helper** shortcut. No Discord token or second bot is needed.

1. Sign into the invited OneDrive/Google Drive account on this PC. Make the assigned shared folder available offline and wait for sync. Select that folder containing **connection.json**, not a browser link or another helper's folder. Keep it private; do not paste its contents or keys.
2. **Browse…** to the **Shared helper folder** and actual **WoW Forever folder** containing Interface and WTF. Choose **Start syncing**, then **Check setup**. If first staging creates the inbox addon, fully restart WoW before using it.
3. Use **Test cloud round trip**, let both cloud apps and the organiser bot run, then **Check setup** again. WAIT is not success; look for the matching signed reply. **Sync progress** gives recorded stages and **Next check**. A local write or bot receipt does not prove an individual game/Discord action finished.
4. Incoming updates load at login or `/reload`; a later save via `/reload` or logout returns game results. Save when convenient; repeated reloads do not fix paused cloud sync or rejected permissions. Keep the helper/cloud clients running.

**Start this helper when I sign into Windows** is optional and starts after sign-in, not while the PC is off or signed out.

For recovery: **Backup** to a new private location, **Verify backup**, then **Rehearse recovery** into a new offline folder. This is not a live restore. Keep backups out of shared feeds.

Setup: https://github.com/Donaga/epu-guild-tools/blob/feat/roadmap-integration/sync-helper/README.md
Recovery: https://github.com/Donaga/epu-guild-tools/blob/feat/roadmap-integration/docs/saved-data-recovery.md
```

## Editorial verification — not part of the pasted messages

- Members: `UI.lua` Request item/Request, Mail to/Change recipient/Save changes; `KitBuilderUI.lua` Recipient, Review missing, Create shown pending requests and kitprogress; `CommunityUI.lua` role responses, Preparation, Signup sources; `WorkflowTools.lua` named tool entries; `Readability.lua` scope.
- Officers: `FulfillmentQueueUI.lua` review/resume controls; `DeliveryClaimsUI.lua` exact claim labels; `RestockTargetsUI.lua` review/apply/reject controls; `CommunityUI.lua` native calendar draft, refresh and manual Create boundary. Claims are advisory, and recorded progress is not physical delivery.
- Helpers: `sync-helper/helper.py` folder labels, sync/probe/progress, sign-in checkbox and backup/rehearsal controls; helper README and install/support document for packaged launcher and cloud setup. No volunteer health-sharing/default-off toggle was verified in this candidate, so no such instruction is included. The updater's local health check is a different mechanism.
- The three distinct documentation URLs were verified through GitHub's repository Contents API on the integration branch. 47 exact control labels/command tokens were checked across 11 source files. The three copy blocks measure 1,683 / 1,831 / 1,891 UTF-16 units and passed the warning/no-mention checks. No screenshots or live proof are implied. Root's install/support guide, status ledger and release notes are unchanged.

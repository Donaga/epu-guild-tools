# Candidate Discord guides — editorial draft, do not post yet

For the **unreleased 0.44.0 candidate**, verified against integration source `6c977c2d4b8a5cd8faff461324713104d0c92438` on 2026-12-10. Optional helper sharing additionally requires E09 [draft #197](https://github.com/Donaga/epu-guild-tools/pull/197), source `950fcadce56e93dabceb04730e016b3779e87afd` (clean worktree and all six CI checks passed). These are proposed messages for review, not announcements that a release or live workflow has passed. No message has been posted or pinned. All live-client/clean-install/cloud gates remain **NOT RUN** here.

Copy only one role's fenced block after the organiser approves the exact package and guide. Each block is below 2,000 characters, includes its own candidate warning, and contains no user/role/everyone mentions. Full repository URLs work when this document is read from an extracted package; they point to development documentation, not a download promised to be released.

## Members — requests first, more tools when needed

```text
**EPU member guide — unreleased 0.44 candidate; draft, do not post yet**

Start with `/epu` in your organiser-approved candidate package.

• **Request supplies:** open Bank, select an item, then **Request item**. Enter quantity/note and choose **Request**. Open the request and check the full **Mail to:** name. If **Change recipient** is offered, choose the toon and **Save changes**. Pending or approved is not delivered; check your mail before requesting again.

• **Request a kit:** `/epu kits` → choose **Recipient**, review Target/Have, then **Review missing**. For a different toon, enter known carried Have counts, including 0; a blank is unknown. Check the shown quantities before **Create shown pending requests**. Follow `/epu kitprogress`; pending requests are not approval/delivery. Recorded fulfillment credit is not carried stock or mail collection. For a new goal, check mail/counts, then **Start fresh cycle** → **Confirm fresh cycle** when enabled and review missing again.

• **Join an activity:** `/epu activities` → open the event, check local/server times, choose your role, then **Going**, **Tentative**, or **Can't make it**. For a dungeon, **Preparation** links to recorded supply/readiness evidence; unknown does not mean completed. **Signup sources** helps review disagreements. An availability poll is not an event signup.

**Useful next tools:** `/epu tools` opens Find a tool. Search **Recipe wishlist** for missing recipes, **Training plan** for observed costs, or **My other inventory** for recorded stock. Optional sources can be missing or stale. Use `/epu walkthrough` for step-by-step help; `/epureadability` for text size and participating main-control contrast.

Craft inputs UNKNOWN? Ask the chosen crafter to reopen their profession on the current client and rescan. Variable/optional recipes may still need manual review.

Setup/help: https://github.com/Donaga/epu-guild-tools/blob/feat/roadmap-integration/docs/install-and-support.md
```

## Officers — review before sending or publishing

```text
**EPU officer guide — unreleased 0.44 candidate; draft, do not post yet**

Use your approved character and existing permissions.

• **Deliveries:** `/epu deliveries` groups remaining bank requests by recipient. Choose **Review / resume** (or **Review draft**) and recheck the full recipient, recorded approval, remaining quantities, carried items and blockers. At a mailbox, review the fresh combined plan, then use **Prepare draft**. Inspect the native mail recipient/attachments and press **Send** yourself. Preparing a draft is not delivery. **Resume review** restores a choice, not proof of a previous send.

• **Claims:** inspect **Advisory delivery claims**. **Claim / renew (5 min)** and **Release my claim** help coordinate; they do not reserve stock or lock another officer out. Refresh and coordinate if claims compete or look stale. Older peers may not provide claim evidence.

• **Restock:** `/epu restock` → choose an item → **Review / refresh**. Edit or **Reject proposal**. **Apply minimum** sets a standing threshold; **Apply goal** sets a one-time target, replacing the item's existing policy. Delivery history is an incomplete proxy, not measured consumption. Item details show stock accounting separately.

• **Calendar:** EPU events are not automatically published. On the organising character, open **WoW calendar** → **Prepare WoW draft**, review, then press WoW's **Create**. Keep the EPU marker. Open the linked event and **Refresh open event** to review attendees. Check **Signup sources**; edits/cancellations need review in both calendars. Permissions and locks still apply.

Craft materials use the chosen crafter's observed base yield/reagents on a matching client. UNKNOWN blocks exact quantities; confirm inputs manually. No talent/proc or profit guarantees.

More tools only when needed: `/epu tools`; guided steps: `/epu walkthrough`.
Help: https://github.com/Donaga/epu-guild-tools/blob/feat/roadmap-integration/docs/install-and-support.md
```

## Volunteer helpers — one assigned folder, recorded checkpoints

```text
**EPU helper guide — unreleased 0.44 candidate; draft, do not post yet**

Use an organiser-approved package. Extract the whole ZIP before running **EPU-Sync-Helper.exe**; afterwards use **EPU Guild Sync Helper**. No Discord token or second bot is needed.

1. Sign into the invited OneDrive/Google Drive account. Make your assigned folder available offline and wait for sync. It must contain **connection.json**. Keep its contents/keys private.
2. **Browse…** to **Shared helper folder** and **WoW Forever folder** (Interface/WTF). Choose **Start syncing**, then **Check setup**. Fully restart WoW if first staging creates the inbox addon.
3. **Test cloud round trip**, wait with both cloud apps and the organiser bot running, then **Check setup** again. WAIT is not success: look for the matching signed reply. **Sync progress** and **Next check** report recorded stages, not proof of completed game/Discord actions.
4. Incoming changes load at login or `/reload`; a later `/reload` or logout saves results for return sync. Save when convenient; repeated reloads cannot fix cloud/permission problems.

**Start this helper when I sign into Windows** is optional; it does not run while signed out or the PC is off.

Optional sharing is **OFF by default**. After starting sync and letting its check finish, tick **Share limited helper observations for this connection** and confirm only if you consent. It shares version and recorded feed/upload/save times, not proof of online status. Uncheck to stop future reports; old observations may remain until expiry.

For recovery: **Backup** privately, **Verify backup**, then **Rehearse recovery** into a new offline folder. This is not a live restore; keep backups out of shared feeds.

Setup: https://github.com/Donaga/epu-guild-tools/blob/feat/roadmap-integration/sync-helper/README.md
Recovery: https://github.com/Donaga/epu-guild-tools/blob/feat/roadmap-integration/docs/saved-data-recovery.md
```

## Editorial verification — not part of the pasted messages

- Members: `UI.lua` Request item/Request, Mail to/Change recipient/Save changes; `KitBuilderUI.lua` Recipient, Review missing, Create shown pending requests, kitprogress, Start fresh cycle/Confirm fresh cycle; tracked goal credit is not carried stock or mail collection; `CommunityUI.lua` role responses, Preparation, Signup sources; `WorkflowTools.lua` named tool entries; `Readability.lua` scope.
- Officers: `FulfillmentQueueUI.lua` review/resume controls; `DeliveryClaimsUI.lua` exact claim labels; `RestockTargetsUI.lua` review/apply/reject controls; `CommunityUI.lua` native calendar draft, refresh and manual Create boundary. Claims are advisory, and recorded progress is not physical delivery.
- Helpers: `sync-helper/helper.py` folder labels, sync/probe/progress, sign-in checkbox and backup/rehearsal controls; helper README and install/support document for packaged launcher and cloud setup. E09 `sync-helper/helper.py` provides the exact consent checkbox and confirmation; `epu-discord/helper_health.py` enables publication only for explicit local consent and supports withdrawal/expiry. Source and consent copy were verified at the #197 head above. The updater's local health check is a different mechanism.
- The three distinct documentation URLs were verified through GitHub's repository Contents API on the integration branch. The original command/control checks are retained; fresh-cycle labels and the consent/default/withdrawal behavior were rechecked at the source heads above. The three copy blocks measure 1,847 / 1,831 / 1,940 UTF-16 units and passed the warning/no-mention checks. No screenshots or live proof are implied. Root's install/support guide, status ledger and release notes are unchanged.

- Craft-material rescan instructions are intentionally deferred until the separate verified-yield/reagent fix has a finalized clean source. This follow-up does not guess quantities from market aggregates or claim that pending fix is shipped.

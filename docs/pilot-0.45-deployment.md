# 0.45 XP pilot: publication and local deployment

Published at the user's request on 2026-12-10. [Release](https://github.com/Donaga/epu-guild-tools/releases/tag/v0.45.0); [successful release build](https://github.com/Donaga/epu-guild-tools/actions/runs/48639074940). Source `a3a496de0b5de99f8597bf250d513b2db5a01a21`, release ID 477272421. All six official payload/manifest identities were downloaded and verified against digest, size, IDs, source and profile. Addon, public bot/updater source and helper package metadata checks passed. No downloaded helper executable was run locally.

The addon was installed into this user's selected Forever client using the staged installer. It replaced on-disk 0.43.3 files with 0.45.0. All 132 package files other than Inbox.lua match the verified package; the existing inbox and separate EPUGuild_Inbox were preserved. The previous addon tree is retained for recovery, plus a private backup of the addon and 12 on-disk EPU save files. The installer did not write saved variables or modify bot/helper/connection settings. WoW was running and was not closed; **a full normal game restart is required before the new files are loaded**. Installation is not an in-game acceptance pass.

Start with the [checkbox checklist](pilot-0.45-checklist.md). An additional private live-result template binds all 66 gates and XP subcases to the actual manifest; every result remains NOT RUN and review fields are blank, so it cannot authorize stable promotion. Stable/latest remains 0.43.3; no CurseForge upload or main merge occurred. The 0.44 pilot and its archived profile/assets remain unchanged.

## Blocker preparation performed

Read-only TOC inventory on this PC found Questie 12.19.1 (Forever interface 16001), Attune 16001-51, Syndicator 295, Auctionator 359, TSM v4.15.12, GatherMate2 1.52.7 and What's Training 12.0.0. Routes and Journalator were absent in the inspected named folders. This is installation metadata, not proof that addons are enabled, loaded, expose supported APIs or pass live behavior. No optional addon was installed/updated and no provider database or SavedVariables was read for this inventory.

The installed game executable reported 1.60.1.71346; actual runtime build/locale must still be recorded after restart. Work proceeds through solo read-only/normal XP checks, then approved disposable mail/calendar scenarios, then separate consenting peer/provider fixtures. Unsupported historical readiness/third-party Routes remain excluded rather than receiving fabricated PASS entries.

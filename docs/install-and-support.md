# Current installation, support and release guide

Reviewed for the **[v0.47.2 stable rollout](https://github.com/Donaga/epu-guild-tools/releases/tag/v0.47.2)**, whose retained packages come from source `3ca94a4a119710029687b0bbc4d222e4c880b4fc`. The candidate passed 6,586 automated checks, all six exact-source CI checks and packaging; all six official assets were verified. The owner confirmed the in-game fixes, and real helper startup plus managed launcher/window tests passed with Avast protections unchanged.

**Release acceptance:** the owner explicitly approved this version as a [one-time exception to the incomplete full live-check record](release-evidence/v0.47.2-approval.md). Volunteer cloud roundtrip and other unverified cases remain labeled unverified. Avast's formal verdict is not inferred from a successful launch. Future gate requirements are unchanged.

| Your role | Start here | What you need |
|---|---|---|
| Guild member | [Install the addon](#members-install-the-addon) | One addon installation method; no bot or helper required |
| Volunteer sync helper | [Windows helper setup](#volunteer-windows-helper) | Addon, assigned private cloud folder, Windows helper; no Discord token |
| Officer running the central bot | [Bot startup](#officers-running-the-central-bot) | Existing bot/config and its own authorised connection; volunteers use the helper |
| Developer/maintainer | [Validation](#developer-validation) and [release checklist](#maintainer-release-checklist) | Isolated checkout, exact commit/check/package evidence and outstanding live gates |

## Choose the right download

The [latest published release](https://github.com/Donaga/epu-guild-tools/releases/latest) is the stable download source. Confirm its version rather than treating a branch's TOC as a published release. These asset families are included in v0.47.2:

| Asset | Purpose |
|---|---|
| `EPUGuild-0.47.2.zip` | Addon folder for manual installation |
| `EPU-Updater-0.47.2.zip` | Optional Windows **addon updater**, not the sync helper |
| `EPU-Sync-Helper-0.47.2.zip` | Volunteer Windows helper; contains `EPU-Sync-Helper.exe`, `README.md`, `helper-version.json` |
| `epu-discord-0.47.2.zip` | Central Discord companion source package; not needed by volunteers |
| `release.json` | WowUp metadata; not an executable or a helper configuration |

Future releases use the same names with their own `x.y.z` version. GitHub's automatic **Source code** ZIP is a repository snapshot, not one of these built packages. A CI artifact or development checkout is not a stable release. Never share a bot token or somebody else's connection file to compensate for choosing the wrong package.

## Members: install the addon

1. Choose **one** addon manager: [CurseForge](https://www.curseforge.com/wow/addons/epu-guild-tools), WowUp using the repository URL, the EPU Windows updater, or manual ZIP installation. Multiple updaters can replace the same folder.
2. **Quit WoW fully** before installation/update. For manual installation, the result must be `YOUR_FOREVER_CLIENT/Interface/AddOns/EPUGuild/EPUGuild.toc`, not a ZIP or a doubly nested `EPUGuild/EPUGuild` folder. The client directory's actual name can differ from `_forever_`.
3. Start WoW again and enable EPU Guild Tools for the character. Confirm the installed version in the AddOns list. A full restart is needed for new files/folders; `/reload` is useful for already-installed data imports but cannot replace that first restart.
4. If the version/client is wrong or the addon is marked out of date, report both to the organiser. Do not edit the TOC to pretend an unverified client is supported. Start with the currently supported Forever package.

The addon updater ZIP must be extracted to a folder you keep. Run **Update EPU Guild Tools.bat** there. Its optional **Update automatically at startup.bat** configures a sign-in startup check; this installs addon files, not the volunteer helper. Details are in [updater/README.txt](../updater/README.txt).

## Volunteer Windows helper

### Prepare your assigned cloud folder

The organiser shares **one individual helper connection folder** with your OneDrive or Google account. It contains `connection.json`. Keep it private: this file contains an individual connection key. Do not post it, open it in a screenshot or use the parent directory containing other helpers. Your approved characters/rank and the game's officer/invite permissions remain separate from cloud access.

**OneDrive:** sign into the invited account in OneDrive for Windows. Accept the shared folder invitation; use **Add shortcut to My files/OneDrive** when needed so the folder appears in File Explorer. In File Explorer, mark that assigned folder **Always keep on this device**, then wait for download/sync to finish. Menu wording/location can vary by account type. See Microsoft's [shared-folder shortcuts](https://support.microsoft.com/en-us/onedrive/add-shortcuts-to-shared-folders-in-onedrive) and [Files On-Demand](https://support.microsoft.com/en-us/onedrive/save-disk-space-with-onedrive-files-on-demand-for-windows) instructions.

**Google Drive:** sign into the invited account in Drive for desktop. Find the shared folder on Drive's website and add a shortcut to My Drive if needed to expose it in your desktop Drive. Open its actual folder in File Explorer and choose the Drive **Available offline** option, or use a mirrored folder when supported. Wait for download/sync. See Google's [shortcuts](https://support.google.com/drive/answer/9700156?hl=en) and [desktop offline files](https://support.google.com/drive/answer/2375012?hl=en) instructions.

A browser link, `.lnk` file or downloaded one-off copy is not a continuously synced helper folder. Both PCs must exchange the same assigned files. Google Drive and OneDrive do not automatically bridge to each other; the organiser can configure separate provider locations for the same connection. Choose your assigned provider folder, not two cloud clients fighting over one local directory. Offline availability proves local files exist, not that the bot received them.

### Install once, then keep the permanent shortcut

1. With WoW closed and the addon installed, download **EPU-Sync-Helper-x.y.z.zip** from the stable release. Extract the whole ZIP to a local folder before running **EPU-Sync-Helper.exe**. Do not run inside the ZIP. No Python, Git, second bot or Discord token is needed.
2. The 0.43+ packaged helper installs a stable launcher under `%LOCALAPPDATA%/EPUGuildSync` and creates the **EPU Guild Sync Helper** desktop shortcut. Use that shortcut afterwards; do not keep opening new downloaded versions.
3. In the helper, **Browse** to the assigned cloud folder containing `connection.json` and the actual Forever client directory containing `Interface` and `WTF`. Ask the organiser if there are multiple client/account folders; a writable wrong directory does not prove a working connection.
4. Select **Start syncing**, then **Check setup**. Let a valid bot feed arrive and a sync check finish. Initial staging can create the `EPUGuild_Inbox` companion addon folder; start WoW after that first staging. If a new addon folder was created while the client was open, fully quit/restart WoW once more.
5. Use **Test cloud round trip**; leave both cloud clients and the organiser's bot running, then use **Check setup** again. Only the matching signed reply proves that probe travelled both directions. `WAIT` means waiting, not success; check paused/offline clients, folder permissions and the organiser bot.
6. Log into an approved character. Incoming changes load at login or `/reload`; a later `/reload` or logout saves resulting game data for return sync. When convenient, save once and leave the helper running so a signed **Bot receipt** can acknowledge the upload. A receipt still does not prove an individual Discord edit or a successful guild invitation.

The local helper checks periodically (normally about 15 seconds while active), but cloud transport, game imports/saves, permissions and the organiser bot determine completion. There is no guaranteed end-to-end delivery time and no forced periodic reload.

## Startup, updates and recovery

**Start this helper when I sign into Windows** runs after that user signs in. It is not a boot-time service and does not work while that PC is off, suspended, signed out or without its cloud/network dependencies. Starting sync saves the checkbox choice. The bot has its own separate logon task.

The installed Windows helper's automatic checks use eligible published non-preview releases, normally every 30 minutes while running. It verifies the release asset/digest/package/startup before selecting an update. A ready update restarts when minimized and idle, or through **Restart to update**. Keep the existing launcher/configuration and previous working version; do not manually replace private config/state with files from a release ZIP. Source Python does not get automatic application replacement.

If Windows/security software denies startup, inspect its notification/quarantine and ask the organiser to review the actual detection or permissions. **Do not disable antivirus, bypass checksum/startup checks or run a different binary to evade a block.** Stable 0.47.2 includes failed-stage/error-code reports and Copy update report. The actual 0.47.2 health and normal launcher tests passed with Avast unchanged; other PCs and the formal vendor verdict remain separate.

| Established helper controls | Also shipped in 0.47.2 |
|---|---|
| Check setup, Test cloud round trip, stable launcher, automatic update preference | Update details / Copy update report, recorded Sync progress with Next check, Backup / Verify backup / Rehearse recovery |

Recovery is **private offline rehearsal**, not a live restore: select account/character EPU saves, explicitly confirm a new private backup destination, verify the bundle, then rehearse into a new offline folder. It does not restore over active WoW, automatically import data, replay a bridge or schedule backups. A backup can contain private saved guild/player data and source paths. Keep it separate from volunteer shared feeds. See [saved-data recovery](saved-data-recovery.md) and the [helper README](../sync-helper/README.md).

For missing/stale sync, check the assigned folder, valid feed, enabled approval and both cloud clients/bot before repeatedly reloading. Use the candidate's recorded progress only if actually running that candidate; a local write is not cloud delivery and a handled ID can include a rejected action.

## Officers running the central bot

Use the existing [Discord companion setup](../epu-discord/README.md), not a volunteer helper as a second bot. Keep the bot's `config.json`, token, state, item data and virtual environment private.

`epu-discord/start.bat` runs its supervisor. Automatic bot code updates require that launcher, a clean Git clone on `main` and the configured stable release policy. Running `python bot.py` or the release ZIP does **not** enable that Git self-updater. Configured runtime data stays separate from tracked source. See [updates and starting at logon](../epu-discord/README.md#updates-and-starting-at-logon).

`Install-Autostart.ps1` adds the per-user **EPU Discord bot** logon task (with a delay); `-NoStart` installs without launching now and `-Remove` removes that task. This is not an always-on host or a service before login. Use one launcher/task, preserve the current config and avoid duplicate bot processes. This guide does not execute any setup task or send Discord messages.

## Developer validation

Use a separate checkout and test virtual environment from a live bot. The [Tests workflow](../.github/workflows/test.yml) installs `lupa` and [epu-discord/requirements.txt](../epu-discord/requirements.txt), checks generated guide data, discovers **every** `tests/test_*.py` through `tests/run_all.py`, runs the Windows staged updater checks and builds the packaged helper. Use the [root README commands](../README.md#running-the-tests-locally); UTF-8 environment variables on Windows must reach child test processes.

`py -3.12 sync-helper/helper.py` runs helper **source** with Tkinter. The source can show `0.0.0` without build metadata. Its optional sign-in entry points at that Python checkout; it is not the packaged stable launcher. A clean packaged build uses [build_sync_helper.ps1](../tools/build_sync_helper.ps1), requires Windows/PyInstaller and executes health plus isolated launcher/Tk checks. A successful CI package build is useful evidence, not a real volunteer/cloud/WoW install pass.

For Windows updater fixtures: `./tests/test_updater.ps1 -ScratchRoot $env:TEMP`. It uses isolated test directories; do not substitute a real WoW/live helper/shared folder as the scratch target. `python tests/run_all.py gold` filters suites for development and does not replace the full release run.

## Maintainer release checklist

1. Identify the exact integration commit and intended version; inspect its working tree and focused PRs/checks. Keep candidate notes separate from stable behavior. Do not claim all roadmap items complete because a source branch builds.
2. Run all regression suites, generated catalog checks, Windows updater checks and helper packaging for that candidate. Review the changelog and package filenames/version metadata. Current workflow details are in [release.yml](../.github/workflows/release.yml).
3. Record the required [live-client checks](live-client-smoke-tests.md) against an identified package: member/officer/helper roles, actual mail/calendar/recipe/map flows as relevant, Windows executable startup, cloud round-trip and private backup rehearsal. **E06/clean volunteer install is NOT RUN unless actual evidence is recorded.** Simulations and mock Tk callbacks cannot substitute for it.
4. Only after the agreed release gates and authorization are satisfied, update stable/candidate version labels in the root/addon/helper/updater readmes and this guide, promote the reviewed commit and publish the intended GitHub tag/release. This document grants no new publication, merge, Discord posting or rollout permission.
5. Verify the Release workflow, all five asset families, addon manifest/version, helper metadata/checksum/startup and any CurseForge upload result. GitHub release publication is not completion. CurseForge review duration varies; do not promise the file is already offered there.
6. Keep the prior working installation/private data until the new package is verified. If startup or protection software blocks an asset, stop rollout and review it; preserve the working version and report the actual failure.

The [pilot/promotion workflow](pilot-release-workflow.md) has been exercised: 0.47.2 was built as a numeric-tag prerelease, then promoted with the same retained bytes under a version-specific owner approval. GitHub stable metadata and all six asset identities were verified; CurseForge accepted the addon upload, and its [0.47.2 public file page](https://www.curseforge.com/wow/addons/epu-guild-tools/files/10216660) was verified December 12 with Download and Install Via App controls. The project is Unlisted; use the direct project/file link rather than relying on search discovery. The [approval record](release-evidence/v0.47.2-approval.md) explicitly preserves incomplete live acceptance. Future releases retain their normal requirements; do not infer a full live pass from publication.

## Reproducible fresh-install evidence

This is a fresh-install checklist, not a blanket recorded success. Some host/client observations already exist in the [current ledger](roadmap-status-2026-12.md); a clean volunteer walkthrough and full provider roundtrip remain pending:

- Record OS/client/locale, exact release/commit, chosen package names/digests, installed versions and role, with private paths/names redacted in shared reports.
- On a disposable test profile/setup, follow the stable member steps, verify the folder layout and full restart, then open EPU without baseline Lua/interface-action failures.
- Install the stable helper ZIP using only its packaged runtime; verify the permanent shortcut, one running instance and correct sign-in preference. Test source Python separately if relevant; do not conflate them.
- Use a deliberately approved isolated connection with the chosen provider, verify offline file availability, signed round-trip, import/save boundary and return receipt. Exercise both providers separately before claiming both tested.
- Record version-specific controls only for the package actually installed. For recovery, use disposable saves and new offline destinations; never clear or restore real history as a test.
- Capture screenshots **from that actual verified run** after hiding connection files, account/character details and other private data. Private owner screenshots support specific XP/reputation/Attune/chart observations; they are not public walkthrough assets or proof of unrelated cases. The repository logos are not UI evidence. Do not fabricate screenshots or treat mockups as proof.

E08 instructions are current source documentation; clean-install volunteer acceptance remains pending. Editing this guide does not install packages, change provider settings or post messages.

## Released roadmap tool navigation

These controls are included in stable 0.47.2. **Fully quit and restart WoW when upgrading from an older version missing these TOC files.** From 0.47.1 to 0.47.2, a convenient `/reload` is sufficient after files are updated. Open **Find a tool** (`/epu tools`) and search by the visible tool name; favorite the tools you use most.

| What you want | Search / command | Important boundary |
|---|---|---|
| Next personal tasks | Today; `/epu today` | Character-relevant recorded evidence; not a live cross-app dashboard |
| Larger text / contrast | Reading text; `/epureadability` | Main and Gold Tracker font participation; high contrast only participating main controls |
| Kit request / progress | Reusable kits; `/epu kits`, `/epu kitprogress` | Review full recipient and Have counts; children are pending requests, not approval/delivery |
| Officer delivery review | Deliveries; `/epu deliveries` | Fresh combined review, advisory claims, native Send remains manual |
| Stock arithmetic / proposal | Item ledger; Restock targets; `/epu restock` | Retained delivery history is a proxy, not measured consumption; officer reviews every change |
| Plan activities | Plan a session, Availability polls, Mentor matching | Availability is not signup; mentor sharing is explicit, expires and can be withdrawn |
| Personal profession evidence | Recipe wishlist, Training plan, My other inventory, Personal sales | Optional addons remain optional; unknown source/age/window stays unknown |
| Route transfer | Route exchange; `/epu routexchange` | EPU-owned private data only, explicit review/save; third-party Routes adapter unsupported |
| Understand pending sync | Sync save advice; helper Sync progress | Login/reload and later saves are separate stages; a receipt is not physical completion |
| Step-by-step help | Walkthroughs; `/epu walkthrough` | Navigation/instructions only; user performs actions |

For exact active implementations and remaining gates, use [the full status ledger](roadmap-status-2026-12.md), [combined evidence](build-lane-integration.md), and the [expanded manual matrix](live-client-roadmap-matrix.md). New protocol candidates need upgraded peers: legacy clients can discard new poll identity evidence and cannot establish new claims/commitments. Follow each contract's rollout limitations rather than assuming mixed-version parity.

## Candidate recipe-material and supply guidance

In the unreleased candidate, a request quantity is finished output items, while ingredients are calculated from fresh craft operations using the selected crafter's paired output/reagent observation. Reopen the relevant profession on the current client to share missing or outdated evidence. Variable outputs, optional ingredients or conflicting recipes can still require manual review with the crafter. Base API yield does not guarantee specialization/proc extras or account for materials already supplied. See [verified material quantities](verified-craft-materials.md).

Stock and restock views label incomplete material demand as unknown; a partial known-demand baseline is not the complete target. Supply contracts are available through Find a tool or `/epu supplies`: commitments are opt-in and completion requires reviewed donation evidence. They do not reserve items, pay members or infer fulfillment from a prepared mail.

Limited helper observations have a separate local sharing checkbox, default off. Reports expire and support withdrawal; they do not prove a player is online, that WoW imported data or that Discord was changed. See the [helper README](../sync-helper/README.md).

## XP history candidate (0.45, not in the 0.44 pilot)

Open XP history from Member tools, Find a tool, Gold Tracker or `/epu xp`. It retains private observed XP by source with daily/weekly/monthly charts and current-login rates. Read [data and uncertainty limits](xp-history.md) and [live acceptance cases](xp-history-live-checks.md). Fully restart after eventual installation; source tests do not attest actual Forever behavior. For the ready0.44 pilot, follow [publication and test steps](pilot-0.44-operation.md).

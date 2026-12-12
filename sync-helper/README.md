# EPU Guild Sync Helper

This Windows helper uses your guild's existing Discord bot. You do not need its token, a second bot or an officer rank.

Start with the [current install/support guide](https://github.com/Donaga/epu-guild-tools/blob/main/docs/install-and-support.md#volunteer-windows-helper) for the stable download, permanent shortcut and step-by-step Google Drive/OneDrive setup. Published stable is **0.47.2**. Update-failure details, recorded Sync progress and private recovery controls are shipped. Actual volunteer cloud/provider acceptance remains separate from source and startup checks; see the [current roadmap status](https://github.com/Donaga/epu-guild-tools/blob/main/docs/roadmap-status-2026-12.md).

1. Install the current EPU Guild Tools addon.
2. Accept your organiser's invitation to **your individual shared folder**, using OneDrive or Google Drive for desktop. Make sure it appears as a real folder in File Explorer, not just a web link. Keep it available offline. Both ends must access the same shared files; Google Drive and OneDrive do not automatically sync to each other.
3. Extract the whole `EPU-Sync-Helper-x.y.z.zip` download to a local folder first; do not run it inside the ZIP. Open **EPU-Sync-Helper.exe**. Browse to that shared folder, which contains `connection.json`, then to WoW's `_forever_` folder.
4. Select **Start syncing**. Optionally enable starting when you sign into Windows. Keep the helper open or minimized while playing.
5. Your organiser must whitelist each of your characters in game. Log into an allowed character and `/reload` to save the first game snapshot. Incoming actions load at login or `/reload`; they are not instant.

The helper stages guild invite requests, new bank requests awaiting approval and verified-character event signups. It exports a filtered copy of public guild bank/request/crafter/event/signup data, plus the Groups board (quick groups, help posts, run requests and who signed up), to the central bot, including officer status changes already confirmed through guild sync. It does not export officer notes/logs, your guide bookmarks, notification preferences, map coordinates, Discord credentials or unrelated account data. It cannot approve/reject bank requests, change event organisers' plans or post officer announcements. Those incoming officer actions remain on the officer's existing bridge.

**Officers:** if your organiser marks your connection as an officer's, the helper also carries Discord approvals, announcements, onboarding steps and helper whitelist grants, and sends the guild's announcements, milestones and message of the day back to Discord. They apply when you log into an officer character or `/reload`, so Discord keeps moving when the officer who runs the bot is away. The helper window says "Carrying officer actions for Discord" when this is on. Several officers can do this at once; each action changes the same record, so nothing is posted twice. Update both the helper and addon for Discord event signups; older helpers retain invite/bank sync.

Whitelisting does not change your guild rank. Receiving invite alerts/sending invitations still requires the game's guild-invite permission. The bot PC and both cloud sync apps must be running to exchange fresh files. Do not run the full Discord bot on the helper PC or point multiple helpers at the same WoW installation.

Each helper folder contains an individual connection secret. Share only your assigned folder with approved people. Never share the organiser's bot config, Discord token or the parent folder containing everybody's connections. The organiser can disable your connection separately. Signed files are validated and replay-protected; incomplete cloud copies are retried. Data older than 24 hours is not newly staged.

For source users, `python helper.py` needs Python with Tkinter but no extra Python packages. The Windows release executable includes its runtime.

## Check setup and prove the cloud connection (0.42)

Update both the helper and the organiser's Discord companion for these controls.

1. Select your private **Shared helper folder** and **WoW Forever folder** as usual. In Google Drive, make the shared folder available offline (or mirror it); in OneDrive, choose **Always keep on this device**. Wait for the cloud client to finish downloading it.
2. Click **Check setup**. Each check explains whether the connection file, addon, approved character, game export and last bot receipt are ready, waiting or need attention. Follow the remedy next to a failed check. The report never prints the connection key or a Discord token.
3. Click **Test cloud round trip**. This writes a small signed test file in the selected shared folder. Leave your cloud client and the organiser bot running.
4. After cloud syncing, click **Check setup** again. Only a matching signed reply from the bot marks the round trip as passed. Local folder write access alone is not enough. An old or modified reply cannot satisfy the new test.
5. If it still waits, check that both PCs use the same shared folder, that you have editor access, neither cloud client is paused, and the organiser runs the updated bot. If **Character approval** fails, ask the organiser to check your connection; cloud sharing does not grant in-game officer powers.
6. Log into an approved character with EPU enabled, then `/reload` or log out. Start syncing. A later **Bot receipt** confirms that the bot has actually received your game export. The cloud test proves file transport; it does not itself invite anyone, approve bank requests or write event responses.

The helper supports both OneDrive and Google Drive through their locally synced folders. Each volunteer keeps an individual private connection folder. Do not copy someone else's connection file or share it in Discord.

## Automatic updates and one permanent shortcut (0.43+)

This is a one-time upgrade from the old portable helper. Close the old helper and open the 0.43-or-newer **EPU-Sync-Helper.exe** once. It installs under `%LOCALAPPDATA%\EPUGuildSync`, adds **EPU Guild Sync Helper** on your desktop and opens your existing configuration. Use that desktop shortcut thereafter. You do not need Python, Git or administrator rights. Existing private connection files stay in their shared folder; the installed app and configuration stay on your own PC.

**Keep this helper up to date automatically** is on by default. While the helper is running it checks GitHub shortly after startup and every 30 minutes. Keep it minimized as usual: when a newer release is verified and the current sync is finished, the helper restarts itself on that version. If the window is open, it shows **Restart to update** so your current interaction is not interrupted. **Check for updates** runs a check manually; uncheck automatic updates if you prefer to choose when to check/restart.

If you previously chose **Start this helper when I sign into Windows**, starting sync from the installed copy updates that entry to the stable launcher. Leave that checkbox as you prefer. Your folders, approvals, cloud connection, queued receipts and pause/minimized state are retained across an automatic restart. The helper does not restart WoW or change guild permissions.

Updates use the latest non-preview published release in Donaga/epu-guild-tools. A missing asset (while packaging), unavailable network, missing checksum, wrong version or failed health check leaves your current version running. The official GitHub SHA-256 digest must match the complete download; unexpected ZIP entries are rejected. The last working executable is retained outside the incoming version directory. If a new app fails to start or crashes, the stable launcher can fall back, logs the failure and skips that failed release until a newer one is available.

Version, update status and controls are shown in the window. Troubleshooting history is in `%LOCALAPPDATA%\EPUGuildSync\updates.log`. Do not share `config.json` or `connection.json`: they contain private connection information. The versioned app folders do not contain those settings.


## If a helper update fails

The window identifies the failed step (release lookup, download, checksum, package staging, startup check or restart preparation) and a safe Windows/OS/HTTP error code when available. The working helper stays in place while a candidate fails verification; the launcher retains its existing rollback behavior.

Select **Update details** for the suggested next step and the local log location, or **Copy update report** to copy a shareable report. The report uses fixed descriptions and numeric codes: it does not include exception text, personal folder paths, signed download URLs, tokens or connection keys. It describes the last update failure, even if a later check succeeds. A failed automatic restart waits 30 minutes before retrying; you can choose Restart to update manually after addressing the problem. Review it before sharing. Full troubleshooting history remains local in `%LOCALAPPDATA%\EPUGuildSync\updates.log`.

For **Access denied** during the Windows startup check, inspect your security software's notifications or Quarantine for `EPU-Sync-Helper.exe` and ask the organiser to review the detection; Windows file permissions can also cause this code. Do not disable antivirus or bypass an update checksum/startup check. A network error can be retried later. A checksum or package-validation failure means the candidate was rejected: do not run that file or replace it with a different binary. Insufficient disk space should be resolved on the local app drive before checking again.


## Sync progress (recorded observations)

Use **Sync progress** to see the existing bridge evidence in one read-only view: bot queue in the signed feed, incoming feed verification, local inbox staging, saved game handling receipts, approved saved export, locally written upload and the bot receipt. Available timestamps are explicitly UTC. The view does not send a probe, write shared files, import an inbox, reload WoW or change guild permissions.

These are snapshots, not a live Discord/cloud/WoW connection. The signed feed only describes its queue when issued. A local staging record still needs login or `/reload` before WoW reads the inbox. Changes handled in game need a later `/reload` or logout before saved receipts become visible. A saved handling receipt can include a rejected or stale action; it does not prove every revision was accepted. A local upload alone does not prove cloud delivery. Only a valid signed bot feed acknowledging that upload sequence establishes the receipt, and even that does not confirm an individual Discord message was edited.

The progress view deliberately excludes character/account names, action IDs, message contents, private paths and connection keys. Missing or invalid evidence stays **WAIT/UNKNOWN**. This helper-side view is the first E02 slice; it does not add a guild-wide or in-game live progress panel, or change the signed protocol.


### Find the next check

The progress report starts with **Next check**: the first stage without the expected recorded evidence, plus an actionable next step. It distinguishes missing/invalid feeds, disabled access, local staging, saved game handling/export, locally written uploads and signed bot receipts. It never estimates a delivery deadline or declares an old snapshot fully synchronized. When every recorded stage is present, it still explains that newer changes and individual Discord message edits are unconfirmed.

Queued event actions that need an event module missing from the installed addon, and officer actions on a non-officer connection, show **BLOCKED** rather than suggesting repeated reloads. Ask the organiser to check addon compatibility and the connection role. This checks the selected addon's TOC and signed connection role; it does not grant access, install files, claim every action will be accepted or send anything to Discord. Missing/invalid evidence stays unknown.
## Private saved-data recovery

The Windows helper includes **Backup**, **Verify backup** and **Rehearse recovery**
controls. Python commands are not needed when using the packaged helper.

1. Quit WoW normally so its latest data is saved. Choose **Backup**, select only
   the account/character `EPUGuild.lua` files you want to protect, and choose a
   private recovery parent folder outside the game/helper folders. Review the
   numbered file selection and confirm. The helper creates a new snapshot inside
   that parent; it never overwrites an existing backup.
2. Keep the bundle private. It contains saved guild/player data and
   `source-map.json` with the original selected paths. The map matches the bundle
   ID and payload hashes, but origin/path labels are unverified references.
3. **Verify backup** checks sizes, hashes and parseability without changing the
   bundle. A missing/mismatched source map is shown separately from backup
   integrity. Use your own private account/character notes if labels cannot be
   trusted. No checksum proves who created a backup.
4. **Rehearse recovery** writes verified copies into a NEW offline directory,
   under numbered folders. It never uses original-path labels as destinations
   and never restores into live WoW files. Review output privately; live restore
   and bridge replay recovery need a separately reviewed game-closed procedure.

Sync/update/recovery work must finish before another recovery action begins.
Backup/rehearsal writes require explicit confirmation. There is no scheduled
snapshot, automatic import, live restore, forced reload or automatic deletion.
An interrupted write can leave incomplete output; use Verify before relying on it.
New helper module packaging and live GUI/client recovery still require their
release validation gates. See the source [saved-data recovery guide](https://github.com/Donaga/epu-guild-tools/blob/main/docs/saved-data-recovery.md). The packaged ZIP contains this README but not the full repository docs; use the repository link in the install/support guide when reading the extracted package.


## Source Python and packaged Windows helper

The packaged release includes its own runtime and version metadata; volunteers do not install Python. For source development, from the repository root run `py -3.12 sync-helper/helper.py` using Python with Tkinter. Source mode can show `0.0.0` when build metadata is absent and does not automatically replace its app from GitHub. Its Windows sign-in option points to that Python checkout, so moving it breaks the startup path. Use the installed release's permanent **EPU Guild Sync Helper** desktop shortcut for normal volunteer use.

**Start this helper when I sign into Windows** starts it after that Windows user signs in, not before sign-in or as an always-on service. The cloud client, network and organiser bot must also be available. See [startup and recovery](https://github.com/Donaga/epu-guild-tools/blob/fix/gold-chart-labels/docs/install-and-support.md#startup-updates-and-recovery).

## Sync walkthrough (candidate)

**Sync walkthrough**, beside **Check setup**, opens a reusable read-only guide through the existing controls:

1. Check setup and character approval.
2. Choose **Test cloud round trip** yourself in the main helper, then recheck its recorded signed acknowledgement.
3. Save game data with login/reload/logout at a safe time you choose.
4. Inspect **Sync progress** for local staging and game handling.
5. Check the recorded upload receipt and read the limits.

The guide does not click those actions for you. Opening, paging, refreshing, reviewing or closing it creates no probe, network request, backup, saved-state update or game reload. Missing observations stay unknown/waiting. A handled queue ID may be stale/rejected, a local write is not cloud delivery, and a bot receipt does not prove individual Discord edits.

Cloud app online/available-offline status is not inferred from local files: check OneDrive or Google Drive itself. The guide only renders fixed check/stage labels, states and observation ages; names, paths, connection IDs and secrets are excluded. Reviewing instructions is explicitly not end-to-end sync proof. The guide closes without persisting progress.
## Explicit pilot helper channel (E11 candidate)

Stable remains the default. In the helper window, **Opt into pilot helper updates on this installation** requires a confirmation explaining that pilots are prereleases. Declining changes nothing. This stores only a local updater preference; a guild/shared-folder connection cannot opt you in. Changing the automatic-update checkbox preserves the channel choice.

After opting in, update checks inspect up to 100 official releases and choose the highest newer numeric version eligible for that channel. Drafts are excluded. A prerelease must include the official `pilot-manifest.json` asset with a valid digest/size and exact binding to the helper ZIP's asset ID, checksum, size, release ID, numeric tag and source commit. An unfinished pilot without its manifest is skipped. The existing URL allowlist, ZIP validation, checksum, Windows health check, failed-version suppression and launcher rollback still apply; an access-denied binary is not run through a fallback.

Turning pilot updates off stops future prerelease selection and discards an unqueued pending update. It does not downgrade an already installed newer pilot. A channel change waits until any current update check finishes, so a stale worker cannot silently install a newly disallowed candidate. A newer stable release can still update an opted-in installation. Promotion of an installed pilot's exact numeric version does not reinstall the same binary.

This UI/selection candidate depends on the separate guarded publication workflow producing the official manifest. It does not publish/promote releases or change the game/shared-folder protocol. GUI callbacks and selection were tested only with temporary app homes, synthetic packages and inert process doubles; no real preference, blocked EXE, private connection or live provider was used. Actual packaged pilot acceptance and E06 live gates remain NOT RUN.

### Optional organizer observations

After starting the selected connection, you may explicitly enable **Share limited helper observations for this connection**. This shares only the running helper version and recorded feed/upload/game-save times; it does not report online status or game completion. It is off by default and separate from pilot/automatic-update preferences. Rotation or scope changes require fresh consent. Turning it off stops new reports and attempts withdrawal; undelivered old observations expire after 30 minutes. Raw provider history may persist. No private names, notes, locations, paths or credentials enter the report payload. The organizer sees only safe ordinal rows and helper-reported values.

0.44.0 is available as an opt-in GitHub pilot; stable remains 0.43.3. The 0.47.1 chart patch candidate in this checkout is not published and is not part of that pilot.

The 0.47.0 pilot is already published; this checkout contains the separate unreleased 0.47.1 chart patch candidate.

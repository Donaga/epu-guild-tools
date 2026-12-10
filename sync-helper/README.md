# EPU Guild Sync Helper

This Windows helper uses your guild's existing Discord bot. You do not need its token, a second bot or an officer rank.

1. Install the current EPU Guild Tools addon.
2. Accept your organiser's invitation to **your individual shared folder**, using OneDrive or Google Drive for desktop. Make sure it appears as a real folder in File Explorer, not just a web link. Keep it available offline. Both ends must access the same shared files; Google Drive and OneDrive do not automatically sync to each other.
3. Open **EPU-Sync-Helper.exe**. Browse to that shared folder, which contains `connection.json`, then to WoW's `_forever_` folder.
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

## Explicit pilot helper channel (E11 candidate)

Stable remains the default. In the helper window, **Opt into pilot helper updates on this installation** requires a confirmation explaining that pilots are prereleases. Declining changes nothing. This stores only a local updater preference; a guild/shared-folder connection cannot opt you in. Changing the automatic-update checkbox preserves the channel choice.

After opting in, update checks inspect up to 100 official releases and choose the highest newer numeric version eligible for that channel. Drafts are excluded. A prerelease must include the official `pilot-manifest.json` asset with a valid digest/size and exact binding to the helper ZIP's asset ID, checksum, size, release ID, numeric tag and source commit. An unfinished pilot without its manifest is skipped. The existing URL allowlist, ZIP validation, checksum, Windows health check, failed-version suppression and launcher rollback still apply; an access-denied binary is not run through a fallback.

Turning pilot updates off stops future prerelease selection and discards an unqueued pending update. It does not downgrade an already installed newer pilot. A channel change waits until any current update check finishes, so a stale worker cannot silently install a newly disallowed candidate. A newer stable release can still update an opted-in installation. Promotion of an installed pilot's exact numeric version does not reinstall the same binary.

This UI/selection candidate depends on the separate guarded publication workflow producing the official manifest. It does not publish/promote releases or change the game/shared-folder protocol. GUI callbacks and selection were tested only with temporary app homes, synthetic packages and inert process doubles; no real preference, blocked EXE, private connection or live provider was used. Actual packaged pilot acceptance and E06 live gates remain NOT RUN.

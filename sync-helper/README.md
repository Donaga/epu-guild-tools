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

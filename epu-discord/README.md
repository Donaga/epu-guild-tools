# EPU Discord companion

For a role-based starting point and current artifact names, see the [install/support guide](https://github.com/Donaga/epu-guild-tools/blob/feat/quest-readiness/docs/install-and-support.md). Published stable is **0.43.3** as checked 2026-12-10; the **0.46.0 roadmap build remains an unreleased candidate**. Keep its source validation separate from a live bot/volunteer rollout.

`start.bat` in a clean Git clone on `main` enables the existing supervised stable-release updater. A ZIP/Python launch does not gain that behavior. The optional **EPU Discord bot** task starts at Windows **user logon**, not before sign-in as a service; do not create a second bot/token for volunteers. Details remain under [Updates and starting at logon](#updates-and-starting-at-logon).

## Daily guild needs post

Once a day the bot can post a short **Guild needs** list: the materials guildmates are collecting with EPU's [needed mats](https://github.com/Donaga/epu-guild-tools/blob/main/docs/needed-mats.md), most-wanted first, grouped by profession, with who needs each one and how many. For example, under *Tailoring*: **Linen Cloth** x30: Tyler Baker (20), Pip Baker (10). It's off until you turn it on:

- `"guild_needs_post": true` turns it on (default `false`).
- `"guild_needs_channel_id"`: where it goes. Blank means the milestones channel (`feed_channel_id`, which itself falls back to the request channel).
- `"guild_needs_time"`: when, as a 24-hour time on this PC's clock (default `"18:00"`). If the bot starts later in the day than that, it posts when it starts. It posts once a day, and skips the day when nobody needs anything.
- `"guild_needs_max_items"`: how many materials to list (default 15, up to 40). The rest are counted at the end.

The list comes from the officer's last save, like the status post, so it's as fresh as the last `/reload`, `/epu save` or logout on this PC. It follows the addon's rules: only characters still in the guild, and only lists refreshed in the last 30 days. Anyone can see the same list privately with `/neededmats`. Restart the bot after changing these settings.

## Dungeon board on Discord

The companion posts the guild's dungeon board from the Groups page in game (`/epu groups`): quick groups ("Now" groups), help posts and run requests. Each one gets a card with the dungeon, levels, who's in (tanks, healers, DPS) and when it ends, or the times a run request suits. The card updates as people sign up and turns grey once the group closes, expires or becomes a guild event. Guild events keep their own cards in the events channel, so they aren't posted twice. Guildmates still join in game; the card says how.

- `"group_board_post"`: on by default. `false` turns it off.
- `"group_board_channel_id"`: where the cards go. Blank means the events channel (`events_channel_id`) if you set one, otherwise the milestones channel (`feed_channel_id`, which itself falls back to the request channel).

The bot sees a new post when the game data on this PC is saved (logout or `/reload`), or when a sync helper uploads its snapshot (helpers need this version's helper for board posts). A quick group can end before either happens, so for live groups the in-game ping is the fast way: EPU tells guildmates near the group's level about a new quick group or run request as soon as it's posted.

## Weekly leveling board

Once a week the bot posts a **Leveling board**: who in the guild gained the most levels last week, for example *Tyler Baker 12 → 19 (+7)*, with the top three marked. It's the same board as **Member tools > Leveling board** in game (`/epu levelboard`), and anyone can see this week so far privately with `/levelboard`. It's on by default:

- `"leveling_board_post": false` turns it off.
- `"leveling_board_channel_id"`: where it goes. Blank means the guild needs channel (`guild_needs_channel_id`, which falls back to the milestones channel).
- `"leveling_board_day"` and `"leveling_board_time"`: when (default `"monday"` at `"19:00"`, a 24-hour time on this PC's clock). It covers the seven whole days before that day, so on Monday it's Monday to Sunday. If the bot is off then, it posts when it starts, up to two days late; after that it waits for next week. A week when nobody gained a level is skipped.
- `"leveling_board_max"`: how many characters to list (default 15, up to 40). The rest are counted at the end.

The levels come from the level history EPU keeps on this PC as it reads the guild roster, so a level counts when this PC's game sees it: levels gained while nobody played here count in the week this PC next logged in. Only characters still in the guild are listed, alts with their main in brackets. Restart the bot after changing these settings.

## Guild chat history for EPU (0.28)

The bot reads the last day of the Discord channel linked to guild chat in game (`#in-game-chat` by default) and writes it into the Discord inbox (see below). At login or `/reload`, EPU's Guild chat adds whatever it missed while you were offline. Settings: `"ingame_chat_channel": "in-game-chat"` (matched by name; emoji ignored), or `"ingame_chat_channel_id"` for a channel with another name. `""` turns it off. It needs the **Message Content Intent** (Developer Portal → Bot) and View Channel + Read Message History in that channel. Linked members show under their main character.

## Linking and class/rank roles (0.23)

- **Linking by code.** `/link` gives each member a private code. They type `/epu link CODE` in game on any character. Every character on that WoW account links itself when it logs in with EPU 0.23+, and confirmed EPU alts (`/epu main` groups) come along. No officer step. The game only sends a scrambled form of code + character name, so guildmates can't tell from addon data which characters share an account. `/link character:` still asks an officer to approve by hand (`/approve_link`) for anyone who can't use the addon.
- **Roles.** Everyone linked who is still in the guild gets the **member role** (`member_role`, default *Member*), whatever their rank. They also get a **class role** for each linked character's class, and an extra **rank role** from their main's guild rank for the ranks in `rank_roles` (default Veteran and Initiate). Officer and GM ranks, and your `officer_role`, are never touched. The bot creates any role that doesn't exist yet. If your server already has a **rank** role with the same name (say *Member*), the bot uses it instead of making a duplicate (`"adopt_existing_roles": "rank"`, the default; `"all"` adopts class roles too, `"none"` never adopts). It won't adopt your officer role, a role with moderator permissions (Administrator, Manage Server/Roles/Channels/Messages/Webhooks, Kick, Ban, Timeout, Mention Everyone), another bot's role, or a role above its own; those are reported in the officer log instead. Adopted roles change only for linked members: people who never linked, or unlink, keep what they have. Roles update after each officer save. If a refresh would take roles from more than 5 people (or 20% of linked members) at once, nothing is removed until an officer runs `/roles confirm`.
  - Setup: give the bot **Manage Roles**, then in Server Settings → Roles drag the bot's role **above** the class and rank roles. Turn roles off with `"discord_roles": false` or `"class_roles": false`, or `"rank_roles": []`.
- **Officer log.** Set `officer_log_channel_id` to an officers-only channel for joins, leaves, returns, promotions and demotions, level milestones (`level_milestones`, default 60), new links and link conflicts. A save that suddenly loses over a third of the roster is ignored as a bad read.
- **Commands.** `/whois character` (who plays it, and their other characters), `/chars [member]`, `/main` (pick your main for the rank role; otherwise the in-game `/epu main` is used), `/roles` (officers: status, refresh now, confirm held removals), `/link_suggestions` (officers: link everyone whose Discord name matches an unlinked guild character with one button; needs **Server Members Intent** in the Developer Portal and `"members_intent": true`).

## Shared-folder volunteers and guild invitations (0.18)

See [guild invite setup](https://github.com/Donaga/epu-guild-tools/blob/main/docs/guild-invites.md) and [helper instructions](https://github.com/Donaga/epu-guild-tools/blob/main/sync-helper/README.md). Set `invite_requests_channel_id` and keep `sync_helpers` credentials in the private config. Each helper can have OneDrive and/or Google Drive folder locations; volunteers run the standalone Windows helper, not another copy of this bot. Privileged actions remain on the officer bridge, except on helpers marked `"officer": true`: then any officer running the helper carries Discord approvals and announcements while you're away (see [officer helpers](https://github.com/Donaga/epu-guild-tools/blob/main/docs/guild-invites.md#officer-helpers-any-officers-pc-can-carry-discord)).

## 0.10 identity and recovery changes

Upgrade this companion together with the addon. Old, unverified Discord links are preserved under `legacy_links` in state.json for reference, but no longer authorize requests. Each member uses `/link character:` and an officer verifies the person in game, then runs `/approve_link user: character:`. Verify each character separately. One character cannot belong to multiple Discord accounts; an officer can resolve mistakes with `/revoke_link user: character:`. `/unlink` still removes your own links.

Approval also queues the Discord onboarding checklist step for the next officer login/reload. Existing guild role checks still protect approvals. The companion records link approvals in its local audit and writes a previous-state recovery copy at `state.json.bak` before replacing state. Back up state.json and config.json with the companion stopped; the recovery copy can contain guild information and should stay on the officer PC.

The bot keeps the Discord inbox in a small addon of its own, `Interface\AddOns\EPUGuild_Inbox` (it shows in the AddOns list as **EPU Guild Tools: Discord inbox**). No EPU download contains that folder, so updating EPU through CurseForge, WowUp, the EPU updater or a folder copy can't replace what's queued there. It's created the first time the bot runs with this version of EPU installed; WoW only notices a new addon folder when the game starts, so restart the game once afterwards (a /reload isn't enough), and keep it enabled. Until EPU has loaded it, the bot also writes the same updates into the old `EPUGuild\Inbox.lua`, which EPU applies once by id; after that the old file is left empty. Anything that was only in the old file is moved into the bot's queue the first time it starts. With an older EPU installed, the bot writes only the old file, as before. Discord changes remain queued until the game imports them on login/reload. Partial-delivery counts are shown on request messages and reduce the outstanding shopping quantity.

Connects the **EPU Guild Tools** addon to a Discord channel.

- **Game → Discord:** new guild bank requests are posted to a channel, and each post updates as the request is approved, rejected or filled. Donations get a thank-you post (you can turn this off).
- **Discord → game:** members can `/request` items from Discord. Officers can **Approve** or **Reject** from the request post.
- **Pinned status post:** one "Guild Bank Status" message that the bot edits in place on every refresh. It shows each need's stock (red under half, yellow below target, green stocked), the shopping list, the guild focus professions officers have set (with progress toward each skill goal), gold on hand, open request counts and who holds the stock.
- **Pinned how-to post:** a "How to use the Guild Bank bot" guide, pinned in the request channel and refreshed each time the bot starts. `/help` shows it privately. Turn it off with `"help_post": false`. `addon_url` sets its download link.
- **Bank catalog and quantities:** `/request` offers only items the guild bank currently holds or has stocked before. Choices show banked and available quantities. Sold-out items remain requestable and are marked **Out of stock**; requests needing more stock show **Awaiting restock**. Direct links and IDs must belong to this catalog too. Open requests, including Discord requests not yet imported into WoW, reduce available stock. These are estimates from the latest officer save, not live reservations. Craft requests remain separate. The bot no longer downloads the complete game item list at startup; old `item_db` settings are ignored there.
- **Release announcements:** checks GitHub every 30 minutes for a new release and posts it with download links once CurseForge has approved its file, so the CurseForge app already offers the update when guildmates read the post (CurseForge usually approves within a day). `/download` shows the links any time (the updater, the addon zip, and WowUp instructions). Turn announcements off with `"announce_releases": false`.
  - **Where it posts.** `"release_channel_id"`: the channel for release posts, such as `#updates`. Blank means the request channel (`channel_id`). If the bot can't see that channel, it says so once in its console and posts as soon as it can.
  - **How it sees the approval.** With nothing to set up, it asks CFWidget (`api.cfwidget.com`), a public mirror of the project page from `curseforge_url` that only lists files anyone can download. For the most reliable check, ask CurseForge itself: get an API key at [console.curseforge.com](https://console.curseforge.com) (sign in, then **API keys**), and put it in `"curseforge_api_key"` with the numeric **Project ID** from the right-hand side of the project's CurseForge page in `"curseforge_project_id"`.
  - The version is only marked as announced once it's posted, so while it waits the bot tries again every 30 minutes, and the bot's console says once that it's waiting.
  - **It doesn't wait forever.** CFWidget may not list an **unlisted** CurseForge project, and either check can be unreachable. So once a release has been on GitHub for `"curseforge_wait_hours"` (default 12) without the bot seeing it approved, it's posted anyway, with a footer saying the CurseForge app offers it once CurseForge approves it. `0` posts at once. The console says once why it couldn't ask CurseForge.
  - `"announce_after_curseforge": false` posts as soon as the GitHub release appears, as before.
- **Lookups:** `/needs` shows what the bank is short on. `/bank <search>` shows what it holds. `/requests` lists open requests. `/craft` shows who can make an item, guild crafters first.

## How it works (and the one catch)
WoW addons can't use the internet, so this program runs on **your PC**, next to WoW, and passes messages through two files:

| Direction | File | When it updates |
|---|---|---|
| Game → Discord | `WTF\Account\<you>\SavedVariables\EPUGuild.lua` | WoW only writes this on **/reload** or logout. `/epu save` does a reload. |
| Discord → game | `Interface\AddOns\EPUGuild_Inbox\Inbox.lua` | WoW only reads this at **login** or **/reload**. |

So it isn't instant. A Discord request shows up in game the next time you /reload or log in. A request made in game shows up in Discord the next time you /reload or log out. Typing `/epu save` before you log off for the night pushes everything at once.

It must run on an **officer's** PC. Members' addons ignore the inbox file, so nobody can forge approvals through it.

## Setup (about 10 minutes, once)

### 1. Create the Discord bot
1. Go to https://discord.com/developers/applications and click **New Application**. Name it, e.g. *EPU Guild Bank*.
2. Open **Bot** → **Reset Token** → copy the token. Keep it secret; it's the bot's password.
3. Open **OAuth2 → URL Generator**:
   - Scopes: `bot` and `applications.commands`
   - Bot permissions: View Channels, Send Messages, Embed Links, Read Message History, Manage Messages (only used to pin the status post), Manage Roles (class and rank roles)
   - Open the generated URL and add the bot to your server.

This needs its own bot. Don't reuse your One Ring bot's token, because two programs can't log in as the same bot.

### 2. Get the IDs
In Discord: **User Settings → Advanced → Developer Mode** on. Then:
- right-click your server icon → **Copy Server ID**
- right-click the channel for requests (e.g. `#guild-bank`) → **Copy Channel ID**

### 3. Configure
Copy `config.example.json` to `config.json` and fill it in:

```json
{
  "token": "your bot token",
  "server_id": "your server ID",
  "channel_id": "your #guild-bank channel ID",
  "officer_role": "Officer",
  "wow_path": "C:\\Program Files (x86)\\World of Warcraft\\_forever_",
  "guild_key": "E Pluribus Unum",
  "account": "",
  "post_donations": true,
  "poll_seconds": 15,
  "status_post": true,
  "status_channel_id": ""
}
```
- `officer_role`: the Discord role allowed to Approve or Reject. Server admins can always do it.
- `feed_channel_id`: where guild milestones go (level-ups every 10 levels, first mounts, profession ranks, big donations, new members). Blank means the request channel. Set `post_milestones` to `false` to turn them off.
- `announce_channel_id`: where announcements go, both ones posted in game and ones posted with `/announce`. Blank means the request channel. A `#announcements` channel works well.
- `import_channel_id`: an existing Discord announcements channel to copy into the game. New posts there (and ones from the last `import_days` days when the bot starts) show up in the addon's News page and pop up in game for everyone; edits and deletions follow. The first line of a post becomes the title. Set `import_officers_only` to `true` if people other than officers can post in that channel. **This needs the Message Content Intent:** Developer Portal > your application > Bot > Privileged Gateway Intents > turn on *Message Content Intent* > Save. The bot also needs *View Channel* and *Read Message History* in that channel. Leave it blank to turn copying off.
- `post_motd`: when the in-game guild message of the day changes, post it to the announcements channel (default on).
- `status_channel_id`: where the pinned status post lives. Leave it blank to use the request channel, or point it at a read-only `#bank-status` channel. Set `status_post` to `false` to turn it off. If you delete the post, the bot makes and pins a new one at the next refresh.
  When Discord updates wait two minutes for game sync, this post shows **WoW reload would help**. A companion user or eligible helper can log in or reload when convenient. EPU reminds the importer to reload again or log out to save the results back.
- `account`: leave blank unless you have several WoW accounts. Otherwise set it to the folder name under `WTF\Account`.

### 4. Run it
Double-click **start.bat**. The first run creates a private Python environment and installs `discord.py`. You need Python 3.10+ from python.org; you probably have it already for your One Ring bot.

Leave the window open while you play. It should say `Logged in as ... Watching ...EPUGuild.lua`.

### 5. Start it at logon (optional, once)
To have the bot start by itself whenever you log in to Windows, close the bot window, open **PowerShell** (Start, type PowerShell, press Enter; no administrator needed) and run, with your own path to this folder:

```
cd "$env:USERPROFILE\Documents\GitHub\epu-guild-tools\epu-discord"
powershell -NoProfile -ExecutionPolicy Bypass -File .\Install-Autostart.ps1
```

It adds a Task Scheduler task, **EPU Discord bot**, and starts the bot now in a minimized window with that title. To stop starting it at logon, run the same command with `-Remove` at the end. See [Updates and starting at logon](#updates-and-starting-at-logon).

### Folder permissions
If it says it can't write the Discord inbox, or that Windows won't let it make **EPUGuild_Inbox**, Windows is blocking writes to `Program Files`. Make the folder once and let your Windows user change it. Open **PowerShell as administrator** (Start, type PowerShell, right-click it, **Run as administrator**) and run:

```
cd "C:\Program Files (x86)\World of Warcraft\_forever_\Interface\AddOns"
New-Item -ItemType Directory -Force EPUGuild_Inbox
icacls EPUGuild_Inbox /grant "Users:(OI)(CI)M"
```

Change the first line if WoW is installed somewhere else. Then restart the bot, and restart the game once so WoW finds the new folder. Until then the bot keeps using the old `EPUGuild\Inbox.lua`, as before.

Never copy an EPU folder over this one, and don't delete it while requests are waiting.

## Using it
Sold-out weapons and armor are excluded from `/bank` and `/request`; other
classified supplies can remain available for restock requests. Their history is
kept, so gear returns automatically when stocked again. If historical item
categories are missing, update the addon and `/reload` on the officer character
to export metadata. Existing requests are preserved.

**Members (in Discord)**
- `/link` with your character's full name, e.g. `/link character:Tyler Stonefist`. The list autocompletes from the guild roster, and a first name works if only one member has it. Your first link is your main.
  - If the addon already knows your alts (they've logged in with it), linking one character links all of them.
  - Otherwise `/link` each alt yourself. `/unlink` removes one.
- `/request item:<start typing> qty:5 note:for bags character:<alt>`. `character` is optional and picks which of your characters gets the mail (default: your main).
- The item list comes from items the guild has seen. You can also paste a Wowhead link or item ID.
- `/needs`, `/bank search:cloth`, `/requests`

**Officers**
- Click **Approve** or **Reject** (with an optional reason) on any pending request post.
- In game, Discord requests appear on the Requests tab marked "(via Discord)". Approve, Reject or Fill them as usual.
- Mailing the item still marks it filled automatically. The Discord post updates after your next `/epu save` or logout.

## Updates and starting at logon
**The bot updates itself.** On the same 30-minute check that announces releases, a bot started with `start.bat` from a git clone of the repo looks at the latest GitHub release. If it's newer than the clone, the bot fetches the release tag, fast-forwards `main` to it, reinstalls `requirements.txt` if it changed, checks that the new code loads and restarts on it. Release announcements are unaffected: they still wait for CurseForge.

It only updates when it's safe, and otherwise changes nothing, logs why once and keeps running the version it has:
- the clone must be on `main` with no changes to tracked files (commit or undo them and it updates on the next check),
- `main` mustn't have commits the release lacks (it never merges, resets or forces),
- git must be on PATH and GitHub reachable,
- the bot must have been started with `start.bat` (a bot run as `python bot.py`, or from the release zip, doesn't update itself).

If the new requirements won't install or the new code won't load, it puts `main` back where it was and keeps running; it tries again at the next release, not this one. `config.json`, `state.json`, `items.*` and `.venv` are ignored by git, so an update never touches them. Each update and each problem goes in `updates.log` in this folder; nothing is posted to Discord. Set `"auto_update": false` in config.json to turn it off.

**start.bat keeps it running.** It runs `supervise.py`, which starts the bot again after it updates itself and after a crash (10 seconds later, growing to 5 minutes if it keeps crashing). It stops for good when config.json needs fixing, so read the window then. Only one copy of the bot runs at a time: a second `start.bat` says the bot is already running and stops. Close the window, or press Ctrl+C, to stop the bot.

**Starting at logon.** `Install-Autostart.ps1` (step 5 of the setup) adds a Task Scheduler task for your Windows user that opens `start.bat` minimized 30 seconds after you log in. It also lists anything else it finds that starts the bot, such as an old Startup-folder shortcut, so you can delete it. `-NoStart` adds the task without starting the bot now; `-Remove` deletes the task.

## Trying it without WoW
`testkit.py` builds a fake WoW folder with you and a few made-up guildmates, so you can test the whole Discord side before you can log in:

```
.venv\Scripts\python testkit.py setup "Donlock Gaeilge"
.venv\Scripts\python testkit.py use        (then restart the bot)
.venv\Scripts\python testkit.py show       (and request / approve / fill / donate / stock / need / gold / reload)
.venv\Scripts\python testkit.py unuse      (back to real WoW; restart the bot)
```
`reload` plays the part of an officer typing /reload: it applies anything done in Discord. Run `testkit.py` with no arguments for the full list.

## Files
- `bot.py`: the Discord bot
- `start.bat` and `supervise.py`: start the bot and keep it running; `self_update.py`: moves the clone to each new release
- `Install-Autostart.ps1`: starts the bot at logon (run once)
- `epu_core.py`: reads and writes the addon's files (no Discord code)
- `state.json`: created automatically; holds linked characters, which Discord message belongs to which request, and queued Discord actions. Back it up if you move PCs.

0.44.0 is available as an opt-in GitHub pilot; stable remains 0.43.3. The 0.46.0 quest evidence candidate in this checkout is not published and is not part of that pilot.

The 0.45.1 pilot is already published; this checkout contains the separate unreleased 0.46.0 quest-evidence candidate.

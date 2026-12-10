# EPU Guild Tools

A guild helper for **E Pluribus Unum** on WoW: Forever. It covers the time before the guild has a real guild bank, and stays useful after.

## Install

For the current stable download, exact folder layout and helper setup, use the [install/support guide](https://github.com/Donaga/epu-guild-tools/blob/feat/quest-readiness/docs/install-and-support.md). Stable is **0.43.3** as checked 2026-12-10; this checkout's **0.46.0** is an unreleased candidate with live checks pending.

**Recommended:** install it with the CurseForge app from https://www.curseforge.com/wow/addons/epu-guild-tools (click **Install**, pick your Forever install). The app keeps it updated. WowUp (Install from URL with the GitHub link) and the EPU updater work too; use just one.

**By hand:**
1. Unzip so the folder is `World of Warcraft\_forever_\Interface\AddOns\EPUGuild\`. The `_forever_` folder name may differ; it's the folder for the Forever client. Inside it you should see `EPUGuild.toc`.
2. Quit WoW fully before installation/update, then start it again. Updates that add files/folders require this full restart; `/reload` alone does not load new files.
3. If the AddOns list says **Out of date**, confirm you chose the Forever client and current stable package. Report the client/build and addon version to the organiser. Do not edit the TOC to claim compatibility with an unverified client.

Everyone in the guild should install it. The more members who have it, the more complete the data is.

## Historical migration note: 0.10

This is retained for old installations. Current Discord linking/setup is described in the [companion guide](https://github.com/Donaga/epu-guild-tools/blob/main/epu-discord/README.md#linking-and-classrank-roles-023) and the [current support guide](https://github.com/Donaga/epu-guild-tools/blob/feat/quest-readiness/docs/install-and-support.md).

Update the addon for everyone and update the Discord companion on the officer PC together, then `/reload` and `/epu sync`. Log onto each alt once to confirm its main/alt relationship. Unverified claims from older clients are no longer used as proof of ownership. Existing Discord links need `/link` followed by officer approval using `/approve_link user: character:`; each character is verified separately.

Automated simulations cover this version. Live Forever client testing remains recommended before a guild-wide rollout.

## Calendar, quest matching, catch-up and personal notifications (0.13+)

These tools are additional boards under **Guild activities**. Shortcut commands:
`/epu calendar`, `/epu quests`, `/epu catchup` and `/epu notifications`.
Participating guildmates need the updated addon; no companion migration is required.

### Casual event calendar

Any member can create an event up to 28 days ahead, with a meeting place, note,
planned group size and duration of 15–480 minutes. Enter **Local start** as
`YYYY-MM-DD HH:MM` in your computer's local timezone. The preview and event
show local and server times for the same stored instant. Server display uses
the realm's **current** timezone offset; check it again across daylight saving
changes. If the client cannot supply the realm clock, server time is labelled
Unavailable instead of being guessed. Invalid dates are rejected.

Sign up as Going, Tentative or Can't make it, with a role and optional note.
Signups show interest and can exceed planned slots; the organiser confirms the
group. The organiser can edit an upcoming event; the organiser or an officer can
cancel it. A cancelled event cannot be revived by an old edit. Declining stops
following the event. Followed events and your signups receive one local reminder
per start time, normally 15 minutes before the start; notification preferences
can suppress it or send it to your digest. No native game-calendar invitations,
automatic group invites or public guild-chat messages are sent.

### Quests and same quest nearby (0.27.1+)

**Quests** in the sidebar lists your quest log with how many online guildmates are on each quest (and how many are nearby), flags group quests, and shows **Questing near you**: guildmates in your zone, most quests in common first. Click a quest to whisper or invite them, or **Ask for help with this** to post a quest help request with the quest filled in.

When a guildmate in your zone (and not on another layer) has a quest you have, you both get one **Same quest nearby** notification, once per guildmate and quest, after combat if you're fighting. It follows your notification settings.

Sharing is **on by default**: EPU sends which quests are in your log (up to 25, not ones ready to turn in) and your zone to online guildmates. It is kept only in memory, expires after five minutes, and is never saved in guild data or sent to Discord. Turn it off under **Quests â†’ Sharing**. Showing your objective progress (for example 3/8) is optional, per quest, up to eight quests. Exact quest IDs are matched; phases and quest-chain steps can still differ.

### Returning-player catch-up

Catch-up brings together unread announcements, recent changes to your requests,
active projects, upcoming events and your personal notification digest, using
whatever guild data has synced so far. After a day away, one local chat hint
points you to it; quiet hours and notification settings suppress that hint.
Opening news from Catch-up marks that announcement read. **Mark reviewed**
clears the digest and advances your visit marker, while active projects and
upcoming events remain visible. It does not mark every announcement read.

### Personal notification controls

Choose Instant, Digest or Off globally, with category preferences for requests,
crafting, news, milestones, followed projects/activities/events, event reminders
and the returning-player hint. Global Off/Digest takes precedence over category
settings. Quiet hours use local `HH:MM`, support midnight crossings, and send
notices to the digest without pop-ups or sound. Both fields blank disables quiet
hours. Sound can be muted separately; reminder lead time is 5–120 minutes.

Use **Follow updates** and **Mute post** in request, project, activity and event
details; news supports per-post muting. Followed/muted items can be managed from
Notifications. Digests are read in Catch-up. Historical sync does not produce a
popup storm; repeated revisions are deduplicated, queued notices for the same
post are coalesced and excess instant notices go to the bounded digest.
Clicking a notification opens the relevant item. Settings, digest and visit
markers remain private to this character and guild, and are never synced.

Automated simulations cover these features, including the actual form controls.
Live Forever visual validation remains pending.

## Guild activities (0.12+)

Open **Guild activities** in `/epu`, or use `/epu activities`. Choose a board
from the toolbar. Search covers titles, descriptions, member names and zones;
**Mine** shows your own posts and activities you responded to. **My level**
uses an activity's suggested level range, or helpers within five levels.
These filters do not apply to starter-kit templates.

- **Quest / elite help:** post what you need, the zone, a suggested level range,
  planned group size and a lifetime of 15–240 minutes. Edit your open post or
  close it when finished. Officers can also close a post.
- **Dungeon groups:** post a dungeon and any preferences. Choose your role and
  respond **I'm ready** or **Tentative**, add a note, or **Withdraw**. Ready and
  tentative interest and role totals are separate. Levels are suggestions and
  interest can exceed planned slots; the organiser chooses the group and
  manually invites members. A signup is not a confirmed group slot.
- **Available helpers:** choose **My availability**, select tank, healer, DPS,
  crafter and/or mentor, and set a note and duration. This is opt-in, appears
  only while online, expires automatically and does not restart at login.
  It does not enable map location sharing.
- **Starter kits:** officers can copy the bag, First Aid or Tailoring examples,
  customise item quantities, choose bank supplies or craft work per line, and
  save a reusable guild template. **Prepare kit** previews the recipient and
  requires a guild crafter with a shared recipe for each craft line. It creates
  one Project with normal bank/craft requests, which retain the existing
  approval, exact-mail and delivery tracking. The same kit cannot be launched
  again for the same member while its project remains active. Finish or cancel
  its requests and archive the old project before repeating it. Retiring a
  template preserves projects already created from it. An officer confirms the
  starter-kit checklist step after reviewing delivery progress.

New features require the updated addon on participating members' clients.
Posts expire, draft fields survive background refreshes, and actions do not
announce themselves to guild chat. Recent records can sync from their author
when a member joins even without an officer online. Officer sync recovers
missed guild data; old activity records are removed after 30 days. Starter-kit
templates are retained until retired, and retirement records are retained to
prevent old copies reappearing. The Discord companion does not manage these boards.

## Home, Groups and Guildmates (0.26+, redesigned in 0.27)

The sidebar has three blocks: **Home, Groups, Guildmates** (playing together), **Bank, Professions, Guild**, and **Member tools, Settings, Sync**. Hover any entry for a one-line description.

- **Home** shows what's happening:
  - the message of the day, and anything waiting for you
  - four tiles: who's online (and how many use EPU), open groups, your open requests and the next event
  - left column: **Right now** (quick groups and help wanted, with tank, healer and DPS counts) and **Coming up** (run requests and events)
  - right column: **Who is where** (online guildmates by zone; click a zone to list them) and **Today in the guild** (joins, level-ups, milestones, new announcements)
- **Groups** opens on **All groups and events**: quick groups, run requests and events for the week, grouped into Right now, Later today and This week. The board menu switches to **Dungeons and raids**, Scheduled events, Quest help wanted, Groups forming now, Run requests (planned), Guildmates offering help or Starter kits. **Only mine** and **Near my level** narrow any board; **Calendar** jumps to events by date.
- **Dungeons and raids** lists every dungeon and raid with its level range, how many guildmates are online in range and how many groups or run requests are open for it. Dungeons in your range are green. Click one to see who's in range (click a name to whisper or invite), open its groups, or **Start a group now** / **Request a run** with it already filled in. Classic ranges are the usual suggested ones, so treat them as a guide.
- **Create** (on every Groups board). The top row picks **Group or run**, **Scheduled event** (a set start time with sign-ups and role slots), **Ask for quest help** or **Offer to help**; switching from a group to an event keeps what you picked. For a group:
  1. **Activity:** **Dungeon** (choose it from the list), **Raid** (choose from the raid list or type one), **PvP** or **Other** (type what it's for). **Going for:** **Quests**, **Loot farming** or **Quests or loot**.
  2. **When:** **Now** posts a quick group that stays open 1, 2 or 4 hours (**Post group**). **Today**, **Tomorrow** or a weekday, with a From and To time, makes a **run request** guildmates tick their times on (**Post run request**; see Run requests).
  3. Pick your role, add a note if you like, and tick **Also post in guild chat** for guildmates without EPU.
- **Guildmates** is a table: name, level (green within 5 of yours), zone, layer, group status, EPU and role. **Show** picks Online, Everyone, Near my level, Looking for a partner or On my layer. **I want a partner** flags you as looking for a leveling partner in everyone's list and on your tooltip until you turn it off or log out. **Right-click** a guildmate (here, on a name in chat, on a conversation or on a map pin) for a menu like WoW's own chat menu: whether they're online, whisper, invite, add friend, ignore, who, copy name, set a waypoint to them (when they share their location), ask to join their layer, and **More WoW options** for the game's own menu.
- The floating **Events bubble** has a small **Groups** button: click to find a group, right-click to start one.

Shortcuts: `/epu groups`, `/epu lfg` to start a group, and `/epu who` for guildmates online. Key bindings for opening the addon, Groups, Create a group and Guildmates are under **Options â†’ Keybindings â†’ AddOns** (restart WoW once after updating to 0.27 so they appear).

## Bank managers (0.27.2+)

Officers are ranks 0–1 (change under Officer → Officer ranks) plus any rank with "Bank" in its name, and have every tool. **Bank managers** are a second, bank-only level that officers choose once for the whole guild under **Officer → Bank managers**, by rank or by character (linked alts are added too). Bank managers can publish bank contents, edit needs, approve and mail requests, record donations, and other members sync from them as verified. They can't post announcements, write member notes, manage other people's events, use the Officer tab or add other bank managers.

## Chat (0.27.1+, a messenger page since 0.27.3)

WoW clears chat on every /reload. EPU saves your **whispers** (in and out) on your PC, and after a reload puts the last hour back into your chat windows. Party and raid chat are kept too unless you turn them off. Guild chat is kept by default. When you log in, guildmates who use EPU fill in the guild chat you missed (up to a day; officer chat is never shared), and the game's own recent history shows for the session, plus guildmates coming online and going offline. Chat settings > Text sets the font, size and outline. Chat settings choose tabs or one window per person, opening on new whispers, tucking windows away in combat, fading, sounds per chat, mention alerts (your name or words you add), "typing..." between EPU users, and colors (per chat or per person). Web links in messages are clickable to copy, and **Copy** exports a conversation as plain text, Discord or BBCode. The pop-out window has tabs (Tells, Guild, Officer, Party, Raid) with unread counts. Colors follow the game's chat colors; Chat settings lets you pick your own per chat. **Chat** in the sidebar works like a messenger: conversations on the left (guild and officer chat pinned on top if you keep them, then one per person, newest first, with unread counts), the open conversation on the right with a reply box. **New message** whispers any guildmate; **Chat settings** turns keeping guild chat or (for officers) officer chat on, clears saved chat and turns the after-reload replay off. Chat is shared by all your characters on this PC (guild chat per guild) and nothing is ever sent to the guild. Newest messages are on top, under the reply box. **Pop out** (or `/epu messenger`) opens a small movable, resizable chat window you can minimize to a small round bubble; the bubble shows a badge for new whispers and opens again with a click. `/epu chat` opens the page. Battle.net whispers aren't kept, and messages the game hides in combat show as a placeholder.

## STV pages (0.25+)

Questing in Stranglethorn? On the **Bank** page, open the **STV pages** tab. It lists the 15 Green Hills of Stranglethorn pages by chapter (I: 1, 4, 6, 8 · II: 10, 11, 14, 16 · III: 18, 20, 21, 24 · IV: 25, 26, 27). For each page you see:
- how many the bank has, and which bank character holds them
- whether you already carry it
- how many are already requested

Each chapter shows how many full sets the bank could hand out and which pages it's short on. Chapters you've turned in show as Done.

Click a chapter, tick the pages you want (the ones you're missing start ticked) and click **Request pages**. Each page becomes its own request, so it counts toward the guild's open-request limit.

Officers can click **Keep 3 of each page** to set a restock minimum for all pages at once. Short pages then show on **Needs** and at the top of the mailbox donate panel. Pages aren't soulbound, so duplicates you loot can go straight to the bank.

## Run requests (0.24+)

Want to run a dungeon but don't want to schedule an event yet? Open **Guild activities**, choose **Run requests** and click **Request a run**:

1. **Choose dungeon** from the list (Forever dungeons show their suggested levels).
2. Pick **Quests**, **Loot farming** or **Either**, and your role.
3. Under **When**, pick a day (Today, Tomorrow or later this week) and a **From** and **To** time. **Add another day** for up to three. Times use 30-minute steps.
4. Add a note if you like, then **Post request**.

Guildmates get a notice. They open the request, pick a role, tick the days that work (and narrow the times if they need to) and click **I'm in**. **Not anymore** takes them back out.

**Best times** shows where the most people's times overlap, with tank, healer and DPS counts. When it looks good, the requester or an officer clicks **Schedule** on one of them. That creates a 90-minute dungeon event, and everyone who picked that time is signed up automatically with their role. People who picked other times get a message so they can sign up themselves.

Times are stored as real moments, so everyone sees them in their own time zone. You can have three open requests. They close when their last time passes, or when you or an officer closes them. Both players need 0.24 or newer.

## One mail for a member's bank requests

With a mailbox open, view an approved bank request and choose **Fill mail for
this member**, or open the recipient's Roster details and choose **Fill member
mail**. `/epu mail <member>` prepares the same combined draft directly.

The preview lists approved bank requests for that exact recipient. **Fill mail**
combines their remaining quantities, including several requests for the same
item, up to the game's attachment limit. Requested items must already be in
the bank character's bags; the addon cannot mail directly from bank storage.
It preserves an existing draft and uses the same exact-quantity safeguards as
single-request mail. Review the attachments and click **Send** yourself.
Only quantities actually sent are counted, oldest selected requests first.
Missing stock or quantities beyond the attachment limit stay open, and requests
that arrive after preparation do not consume this draft's delivery credit.

## Crafting projects

The **Projects** page lets officers create a named guild goal, then **Add craft task** for each shared recipe. Shift-click an output item (or enter its item ID), choose a crafter who knows it, enter the quantity and recipient, and **Assign**. Each task creates a normal craft request: the crafter accepts or declines, and deliveries advance project progress. Multiple tasks can cover a larger guild goal such as bags for recruits or equipment for several members.

Project details show the remaining recipe materials and bank counts. **Stock materials** raises standing material reserves in Needs; approved bank-funded craft requests add their own consumption to Shopping so the reserve is maintained after crafting. Reagent quantities use the addon's existing recipe calculation; check recipes that produce multiple items per craft. Enchants are services and must be marked made manually after the trade. Completed project requests retain their history. Finish or cancel active tasks before archiving a project.

## Getting started checklist

**Getting started** shows your checklist; officers can review everyone's progress. Members confirm their own rules and setup steps. Officers confirm Discord identity and record a public mentor/starter-supply note. **Edit instructions** beside a checklist step changes the guild's instructions; officers can add steps using a new Step ID and select whether a member or officer confirms them. Confirming a step is a record of a person's acknowledgement, not automatic proof that they read a document or delivered starter supplies.

## Delivery and bank accuracy

Requests now keep **delivered** and **remaining** quantities. A partial shipment leaves the request approved. Mail prepared with **Mail it** counts toward that request only; other deliveries are allocated to the oldest approved matching request first. Reopening a filled request resets its delivery credit and preserves its history. Officers should coordinate before simultaneously sending the same request: an addon cannot make two offline clients' physical deliveries atomic.

Mail preparation leaves an existing draft alone: send or remove its attachments before preparing another request. The helper checks actual attachment quantities after splitting and removes an attachment if it differs from the requested amount. Missing or locked stack information stops preparation. Always review the outgoing attachments before pressing Send.

A guild-bank snapshot is published only after every tab is accessible and has responded. If a scan is incomplete, the previous snapshot remains in use with its previous observation time. Reopen the bank to retry a query that never responded. Recent guild sync does not mean someone recently inspected the physical bank.

## One-time setup (officers)
- **Bank alt:** log onto the bank character and type `/epu bankalt on`, then open its bank once. Give the bank alt a guild rank with "Bank" in its name (e.g. *Bank*), or an officer rank. Otherwise other members' addons ignore its updates.
- **Trust:** by default ranks 0–1 (GM + officers) are trusted. If officers sit at rank 2, type `/epu officerrank 2`. Each player sets this locally, so it's easiest to keep officers at rank 0–1.

## The window
Open it with `/epu` or the minimap bag. It has a sidebar on the left with counts on each section: red for low-stock needs, gold for requests waiting on an officer. The search box at the top filters whatever section you're in. Drag the bottom-right corner to resize; `/epu scale 0.9` makes everything smaller and `/epu resetwindow` puts it back.

**Click any row for details.** From there you can fix mistakes:
- Requests: change the quantity, note or which character it's mailed to. Officers can also set any status (including reopening something filled by mistake) and give a reason when rejecting.
- Needs: change the target or switch between Restock and One-time goal.
- Donations: officers can void one that was logged by mistake.
- Bank and shopping items: request them, or add them as a need.

**Mail it.** With a mailbox open, an officer clicks the mail icon on an approved request (or **Mail it** in its details). The addon fills in the recipient and subject and attaches the right number of the item from your bags, splitting a stack if needed. Check it and press Send; the request turns Filled when the mail goes. If the items are in the real guild bank, open it first and click **Pull for request** in the request's details: EPU moves exactly the quantity still owed into your bags, ready for Mail it.

**Crafters and recipes**
- **Crafters** lists everyone's professions and skill. Officers can mark **guild crafters** (for example, our Tailor) from a crafter's details. Guild crafters get a star and are listed first everywhere.
- **Recipes** lists every recipe guild members can make. It's searchable, and you can filter by profession, *Online* (someone who can make it is on now) or *Guild crafters*. Click a recipe to see who can make it, with a Whisper button for each. BoP items are left out, since they can't be passed on.
- A crafter's recipes (with their materials and skill-up colors) are shared the first time they open their profession window with the addon, and again when they learn something new.
- **Materials:** a recipe's details list its reagents and how many the guild bank has, plus how many crafts the bank could cover. Officers can click **Stock mats for 5 crafts** to raise the bank's needs to match.
- **Skill-ups:** a colored **+** after a crafter's name means they'd still get a skill point making it (orange always, yellow usually, green sometimes). The *Skill-ups* filter shows only those, so work goes to the crafters who are still leveling.
- **Craft requests:** in a recipe's details click **Ask ... to craft**, pick the amount and who provides the materials (you, the guild bank, or the crafter). The crafter gets a pop-up and can **Accept** or **Decline**; mailing or trading what they made marks it **Made**. Craft requests appear under Requests (use the *Crafts* filter) and on Discord. They don't count toward the bank's request limit. **Mail materials** fills a mail to the crafter for you.
- **Tooltips:** crafted items show which guildmates make them. Patterns and recipes say whether someone in the guild already knows them, and if not, who has that profession.
- **Coverage:** the Officer page lists professions nobody has and ones without a guild crafter. **Profession coverage** shows each profession's players, best skill and who's online.

**Helping out without opening the window**
- **Tooltips:** hover any item and you'll see "Guild bank needs 40 more" (or how many the bank holds, or your request's status).
- **Bag coins:** items the bank needs get a small gold coin in your bags. It works in Blizzard's bags and in Baganator; in Baganator you can move it under its icon corner settings.
- **Donate at the mailbox:** a panel opens next to the mailbox listing the needed items you carry. Choose how many of each with - / + (shift for 10), the mouse wheel, or **Max** (what the bank still needs; click again for all you have). Nothing is added unless you pick it. **Fill mail** addresses it to the bank and attaches your picks; you check it and press Send. "Show everything I carry" lets you give other things too.
- **Pop-ups:** you get a notice when your request is approved, filled or declined. Officers also get one for each new request.
- Turn any of these off with `/epu tooltips`, `/epu markers`, `/epu donate`, `/epu notices` (officers: `/epu officernotices`). `/epu welcome` shows the welcome tips again.

**Roster and News**
- **Roster** lists every member with level, class, zone (when online) or when they were last seen. Filters: *Online*, *Near level* (online and within 3 levels, for finding leveling partners), *My layer* and a role dropdown. Guildmates in your zone are tagged *same layer* or *other layer* (see Layers below). Click someone to whisper or invite them, or, when they're on another layer, to ask them for an invite so you can join it.
- **Profile** (on the Roster page): tick Tank, Healer and/or DPS and add a short "looking for" note, like "LF Deadmines". Alts without their own profile show their main's.
- **News** shows officer announcements, then guild milestones: every 10 levels, first mount, profession ranks (75/150/225/300), big donations (5g+, or 20+ of something the bank needs) and new members. Guildmates online get a pop-up; turn them off with `/epu milestones`. `/epu milestonechat` also announces your own in guild chat.
- **Announcements** pop up for everyone the next time they log in, until they click Got it. Officers post them from News, or from Discord with `/announce`.

**Officer review** (officers only, on the Roster page and each member's details): join date, levels gained in the last 14 days, donations and requests in the last 30 days (across alts), an *Inactive* tag after 30 days away, and a *Promote?* tag for members at the lowest rank who meet the promotion check you set on the Officer page. Officers can leave **notes** on a member. Notes and the **Officer log** (who approved, rejected, voided or changed what, and when) only travel on the officer channel, so members never receive them.

**Officer page** (officers only): which ranks can manage the bank, whether this character is a bank, a per-player limit on open requests, the Discord inbox, and tools to post needs to guild chat, force a sync, or tidy finished requests away.

## What it does
| Tab | What it's for |
|---|---|
| **Needs** | Officers set targets. A **Restock** target is a standing minimum ("always keep 20 healing potions"). A **One-time goal** removes itself once the bank reaches it ("100 Runecloth for the raid push"). Everyone sees progress bars against what the bank alt actually holds, turning red when an item is under half stocked, plus how many of each item **they're carrying** (shown in green). |
| **Shopping** | What the bank needs to buy: every shortfall below target, plus approved requests the bank can't cover. **To Auctionator** saves it as an Auctionator shopping list called "EPU Guild Bank", quantities included, so it can be bought in one pass at the AH. |
| **Bank** | Searchable contents of the **guild bank** and every bank alt's bags and bank, plus their gold, without logging onto the bank alt. The guild bank is read whenever an officer opens it. Its deposit log also feeds the Donations tab; deposits by bank alts (the guild's own stock moving in) aren't counted as donations. |
| **Requests** | Members ask for items, and the request starts as *pending*. Officers **Approve** or **Reject** it; type a reason in the Note box first to include one. Officers' own requests are approved automatically. When an officer or the bank alt mails or trades an approved item to the requester, or the requester takes it out of the guild bank themselves, the request is marked **filled** automatically. There's also a manual **Fill** button. Requesters can **Cancel**. |
| **Donations** | Automatic log of anything a guild member mails or trades to a bank alt. COD mail and Auction House mail are skipped. Shows top donors for the last 30 days. |
| **Crafters** | Each member's professions and skill levels, filled in automatically. Search by profession or name. **Who crafts?** asks the guild live who knows a recipe. |

Adding an item: click into the item box, then shift-click the item in your bags. You can also drag the item onto the box.

## Commands

The request-status dropdown counts the same search, Mine and Crafts matches as the list. The footer shows how many requests are visible out of the selected status total. Use the X in the search box to clear the search.

The Donate panel includes eligible items in your equipped reagent bag as well as your backpack and regular bags. Prepared donation mail and guild-bank deposits can draw from those containers; stored bank items and soulbound items are not offered as carried donations.

If WoW reports message throttling, EPU pauses and retries with increasing delays rather than rapidly resending. Login syncs and visible guild needs/milestone posts share conservative pacing. `/epu net` reports EPU's queue, accepted/refused sends, recent-send warnings and cooldown for this session. A shared server warning cannot identify which addon caused it; EPU does not hide these warnings.

```
/epu                         open/close the window (or click the minimap bag)
/epu need <item> <qty> [goal]  officers: set a restock minimum, or add "goal" for a one-time goal (qty 0 removes)
/epu shop                    save the shopping list to Auctionator
/epu request <item> <qty> [note]
/epu who <item or name>      who in the guild can craft this?
/epu post                    post the top 5 open needs to guild chat
/epu bankalt on|off          mark/unmark this character as a bank alt
/epu main <name>             choose which of your characters is your main
/epu alts                    list your characters the addon knows about
/epu officerrank <n>         ranks 0..n are trusted
/epu sync                    ask online officers for a full resync (also: right-click minimap button)
/epu save                    save now (a /reload) so the Discord companion sees the latest
/epu minimap                 show/hide the minimap button
/epu button                  position presets, spacing, lock and visibility controls
/epu minimap reset           recover a misplaced/hidden minimap button
```

## How sharing works
- Data travels over hidden addon messages on the guild channel. There's no website or server. Each player's copy is saved in their SavedVariables.
- When you log in, the addon asks for anything new. One online officer answers, and the others stand down.
- Only trusted ranks can publish needs, bank contents and donation records, or approve, reject and fill requests. Anyone can post (or cancel) their own requests and their own professions.
- Each crafter's recipe list is shared with the guild (only theirs; nobody else can publish it). The older "Who can craft...?" button still asks online members live, for anyone who hasn't opened their profession window yet.
- Craft requests can only be accepted, made or declined by the crafter they were sent to (or an officer).

- Join dates start when an officer first runs 0.8.0, so everyone already in the guild shows "in the guild since before" that day. Levels gained come from each officer's own PC, so they start counting from when that officer installed it.
- The Roster page turns on "Show offline members" in the guild list once, so it can see everyone.

## Mains and alts
The addon notices every character you log in with, since its saved data is shared across your WoW account, and tells the guild which characters are one player.
- Alts show as **"Pip Quickfoot (Brenna Ashford)"** in tooltips.
- The donor list counts a player's alts together.
- Your main is the first character you used with the addon. Change it with `/epu main <name>`.
- When you request something, the **For:** button on the Requests tab picks which of your characters it gets mailed to. Officers see that character under **Mail to**. Mailing the item to that character marks the request filled.
- A character joins your group once it has logged in with the addon at least once.

## Discord
The **EPU Discord companion** (a separate download) posts requests to a Discord channel and lets members `/request` and officers Approve or Reject from Discord. Because addons can't reach the internet, changes pass through files when an officer types /reload or logs in or out. See the companion's README.

### Linking your characters (0.23+)
1. In Discord, use `/link`. The bot replies privately with a code like `ABCD-EF23`.
2. In game, type `/epu link ABCD-EF23` on any character.

Every character on that WoW account links itself the next time it logs in, and characters in your confirmed EPU alt group (see Mains and alts) come along, even on another WoW account. The link shows up in Discord after an officer's next save. Linked members get the Member role, a class role for each character, and a Veteran or Initiate role when their main has that rank; officer roles are set by hand. `/main` in Discord picks a different main for Discord only. `/epu link` shows your status; `/epu link off` stops new characters linking. The game only shares a scrambled form of the code, so guildmates can't use it to see which characters are yours.

## Sort the bank (0.23+)
On the **Bank** page, click **Sort** to see the bank (and the current character's mailbox) the way an officer would hand it out:
- **Recipes to hand out:** for each pattern, the guildmate with the highest skill in that profession who can learn it and doesn't know it yet. Designated crafters and online members win ties. People who haven't opened that profession with EPU are only suggested after everyone confirmed, marked "hasn't shared recipes". If nobody can learn it yet, it names whoever is closest. The required skill is read from the recipe's tooltip.
- **Materials guildmates can use:** who can get orange or yellow skill-ups from each stack, and the most profitable guild craft it goes into.
- **Sell:** everything else, by total value at the current AH low (less the 5% cut) or the vendor price. Stock kept for needs targets and open requests is left out. Recipes the whole guild already knows land here too.

Click an item for the full list and up to three **Mail to** buttons. Open a mailbox on the character carrying the item first; the item goes into a mail for you to check and send. Click **Back** to return to the normal list.

## Known limits
- Needs at least one officer (or the bank alt) online to sync someone who was offline.
- Guild bank contents are only published when an **officer** opens the guild bank. Members' views stay local, so nobody can fake the counts.
- Bank contents update while the bank alt is online. The bank itself is re-read each time its bank window is opened.
- Mail logging hooks the standard mail functions. A mail addon that loads before this one and grabs mail its own way could slip past. Trades are always caught.
- A guild member who isn't in the roster yet (just joined) won't be credited for donations until the roster refreshes.

## Guild map (0.11+)

Shift-click the EPU minimap button or use `/epu map` to open the guild map controls.
Choose **Move minimap button**, or use `/epu button`, to position the addon button
without dragging. Pick one of eight positions, adjust its distance from the edge,
lock dragging or reset it. The button follows the actual minimap size and reported
round/square shape. `/epu minimap reset` shows the button at its default position
and unlocks it. Left-click still opens EPU; right-click still resyncs.
Sharing, world-map markers, minimap markers and circular class icons start on.
The 0.16 update resets these map settings to on **once per installation**, including
previous off settings. After that initial reset, your choices persist across reloads
and updates. A login message explains sharing and points to these controls.
Uncheck **Share my outdoor location** to stop sharing on this account.
You can also use `/epu sharelocation on` or `/epu sharelocation off`.
Showing world map markers and nearby minimap markers can be toggled separately.
Click a marker to whisper; hover for name, level, class, zone, coordinates and update age.

Both players need EPU 0.11 or newer, and the member being shown must have sharing on.

### Layers (0.22.3+)

Forever runs several copies (layers) of each zone, and the game has no setting that shows
which one you're on. EPU works it out from NPCs: whenever you target or mouse over an NPC,
or one's nameplate appears, its ID reveals your layer copy. That reading is shared with
your location (same opt-out) and stays valid for five minutes.

For guildmates in the same zone, the Roster shows **same layer** (green) or
**other layer** (amber), the *My layer* filter lists only those you can see in the world,
and map marker tooltips say the same. Both of you need 0.22.3+ and a recent NPC reading;
otherwise no tag is shown. To join someone's layer, open their details and use
**Ask to join their layer**: it whispers them for a group invite. Once grouped, accept
the game's prompt to move to their layer. Layers only compare within one zone.
Use **Use class icons** to choose circular class icons or class-colored round dots.
Updates are approximate, at most once per 30 seconds while moving, with a 60-second
heartbeat while stationary. Busy sync traffic takes priority. Markers expire after
two minutes without an update and disappear when the roster reports the player offline.
Sharing stops inside instances or when coordinates are unavailable. No location
history is saved or relayed by the addon or Discord companion. Guildmates may be
on another layer or phase, so a marker does not guarantee that you can see them.

Map placement uses bundled HereBeDragons 2.18, which supports Forever and handles
parent maps, minimap zoom, rotation and clipping. Live Forever verification is pending.

## Connected workflows (0.42)

Fully quit and restart WoW after installing 0.42, which adds WorkflowTools.lua.

- **Member tools > Find a tool**, or `/epu tools`: search by what you want to do (mail, talents, fishing, bank, groups). Enter opens a sole match; Previous/Next browse all tools.
- **Group Finder > Needed roles**, or `/epu missingroles`: filter your last search for the current party's missing roles. Assign group roles first. Right-click opens the normal EPU player menu; invitations are manual. Search age is shown separately from listing age. Search again in WoW for newer results.
- **Event details > Find missing players / Preparation / Signup sources**: carry the dungeon into the player list, check signed-up members' keys and levels, review your consumables/recorded lockouts, or compare signup sources. Native calendar snapshots expire after three minutes. Pending internet responses are unknown until imported; locally staged, unprocessed Discord responses are visible to approved importers. Conflicts are displayed without silently rewriting either source.
- **Failed conversation > Retry / copy failed**: copy the latest failed message or prepare it in WoW chat and press Enter. There is no automatic retry queue.
- **Gear for you > Compare**: select a role for a simple stat estimate, or retain item-level comparison. Weapons, trinkets, paired slots and unavailable stats retain the item-level fallback. Proc, set and weapon DPS effects are not simulated. Structured class/unique restrictions are checked when the client supplies them; always read the item tooltip before requesting.
- **Item/request details > Stock confidence**, gear action tooltips and **fulfilment > Explain blockers**: distinguish recorded bank/alt stock from an open-bank check and see approval, recipient, withdrawal and restock issues. `/epu fulfilhelp` opens the explanations directly for bank managers.
- **Category vault**: pick up an item and hover a slot to preview the destination tab/slot. The status line also updates on cursor changes. The live plan is checked again when you drop; nothing is moved by a preview.
- **Market > Evidence**: compare price freshness and available sales evidence. Source demand/sell-through values are estimates, not a history of your own completed sales; even stronger evidence does not guarantee profit.
- **Notification settings > Use a preset**, or `/epu noticepresets`: Quiet uses digest, Social uses instant alerts, Organiser uses digest with instant event alerts/reminders. Existing quiet hours, mutes and sharing options remain in effect.

0.44.0 is available as an opt-in GitHub pilot; stable remains 0.43.3. The 0.46.0 quest evidence candidate in this checkout is not published and is not part of that pilot.

The 0.45.1 pilot is already published; this checkout contains the separate unreleased 0.46.0 quest-evidence candidate.

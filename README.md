# EPU Guild Tools

Guild bank and guild helper tools for **E Pluribus Unum** on WoW: Forever.

**Install/support:** start with the [current member, officer and sync-helper guide](docs/install-and-support.md).
**What is done / what is next:** [current 60-item roadmap](docs/roadmap-status-2026-12.md) · [remaining checkoff sessions](docs/remaining-live-checks-0472.md).
Stable release: **[0.47.2](https://github.com/Donaga/epu-guild-tools/releases/tag/v0.47.2)** — owner-approved rollout on December 11, 2026.
This release uses the retained verified packages. The owner approved a one-time exception to incomplete live acceptance; [the exact approval and remaining limits](docs/release-evidence/v0.47.2-approval.md) are recorded without inventing test passes. Future release requirements remain unchanged.

| Folder | What it is |
|---|---|
| [`EPUGuild/`](EPUGuild/) | The WoW addon. Everyone in the guild installs it. See its [README](EPUGuild/README.md). |
| [`epu-discord/`](epu-discord/) | Discord companion bot. One officer runs it. See its [README](epu-discord/README.md). |
| [`sync-helper/`](sync-helper/) | Volunteer Windows relay helper; no Discord token needed. See its [README](sync-helper/README.md). |
| [`updater/`](updater/) | One-click updater for guildmates (Windows). Ships as `EPU-Updater-x.y.z.zip` on each release. |
| [`tests/`](tests/) | Simulators that run the addon outside WoW, with stubbed game functions, plus the Discord file round trip. |

Quest progress (`/epu questprogress`) shows native completion evidence, Questie turn-in reports and an explicit current-character Attune snapshot. See [behavior and live checks](docs/quest-evidence-live-checks.md); it does not automatically mark dungeon readiness.

Guild activities include scheduled dungeons, leveling, quest help, fishing, professions, farming and other group plans, with a month picker and volunteer signups. Quick-help boards, voluntary helpers and starter kits remain available. Officers can combine a member’s approved bank requests into one mail draft.

Discord guild invite requests use `/guildinvite` with required first/last-name fields, or a standalone `Character: First Last` line in the configured channel. Eligible inviters get an in-game alert and manual Invite button. Game-confirmed invitations return a ✅ to the original Discord request. See [guild invite requests](docs/guild-invites.md).

The [Windows sync helper](sync-helper/README.md) lets whitelisted characters relay invite/new pending bank requests and return filtered public game snapshots to the existing bot through shared OneDrive or Google Drive folders. No Discord token or rank change is needed. An organiser-approved officer connection can also carry supported officer actions to eligible officer characters; ordinary whitelisting does not grant officer powers. Login or `/reload` is still required. Each volunteer has an individual connection folder, and the bot can mirror it to both providers.

Use `/epu activities` or `/epu calendar` for the activity agenda. Optional WoW guild-calendar copies let members without EPU see an event. Open the linked native event to refresh its attendees into a combined signup view, or explicitly send your own response to both. Native snapshots expire after three minutes; event edits/cancellations remain separate. See [Activities and calendar](docs/activities-calendar.md) for publishing, linking and limitations.

Bank requests are limited to items currently or previously stocked by the guild
bank. The Bank page and request pickers show quantities; sold-out items remain
available for waiting requests. Open bank requests and approved bank-paid craft
materials reduce the displayed available count. Requests needing more stock say
**Awaiting restock**. Counts are estimates from the latest shared bank snapshots,
not live reservations; approval and delivery remain manual. Craft requests are
separate. New stock-history metadata retains item IDs after depletion/retirement;
existing snapshots and recorded bank donations seed history, but previously lost
history cannot be reconstructed. Upgrade the Discord companion too for matching
request rules, then sync and `/reload` on the bank/officer character.

Sold-out weapons and armor are hidden from the bank catalog and request pickers;
they reappear when restocked. Other classified supplies remain available for
restock requests. Historical items without category metadata wait for item data
instead of appearing as unknown equipment. Bank filters combine item category,
**In stock**, **Available now**, **Awaiting restock** and quality; **Reset** clears
the filters and search. Available now subtracts open requests; In stock shows
physically recorded quantities even when already requested.

The event calendar, selected-quest matching, returning-player catch-up and private notification controls are available under Guild activities.

Guild map markers now use circular class icons. `/epu map` also offers round dots.
For the addon button, `/epu button` offers position presets, spacing, lock and
visibility controls. `/epu minimap reset` recovers it if hidden or misplaced.
The button follows the actual minimap edge and has a larger drag target.
The 0.16 rollout enables outdoor location sharing, both map displays and class icons
once for everyone who updates, including installations with previous off settings.
Subsequent player choices are preserved. Members need the update and `/reload`;
this cannot reset installations that have not updated. Use `/epu sharelocation off`
or the map controls to stop sharing. Location history is not saved.

Open **Member tools → Your guides** or type `/epu guides` for Forever class, leveling, talent and profession
sources filtered to this character's class, level and learned profession skills.
Choose a talent focus in Settings if the game cannot identify one. The home screen
shows one task per topic, such as **Level my Paladin** or **Level Blacksmithing**.
Open a task for its recommended guide; **Other sources** holds alternatives and
**Source details / notes** holds review metadata and private progress. Save sources,
keep private notes and mark the current bracket reviewed. Best-fit sources show
by default; alternatives retain beta/pre-launch labels. Short original
summaries are available in game; **Read full guide** lets you copy a source URL
to your browser. Notes and reading progress are never synced to the guild.
See [guide maintenance](docs/guide-sources.md) for the source selection, review
dates and weekly external review process. Updates reach players through normal
addon releases; the game does not download guides in the background.

## Improvement roadmap

See the [prioritized review and full build plan](docs/improvement-roadmap-2026-12.md) for 60 improvements/additions, usefulness ratings, estimates, dependencies and parallel-chat ownership. This is proposed work, not a list of implemented features.

## Getting the addon (guildmates)
- **Recommended: CurseForge.** Install the free [CurseForge app](https://www.curseforge.com/download/app), open **https://www.curseforge.com/wow/addons/epu-guild-tools** and click **Install**, then pick your *Forever* install. The app keeps it updated (turn on auto-update in its World of Warcraft settings). Use the project link to select the intended addon.
- **Updater:** download `EPU-Updater-x.y.z.zip` from the latest [Release](https://github.com/Donaga/epu-guild-tools/releases/latest), unzip it somewhere you'll keep it, and double-click **Update EPU Guild Tools**. It finds WoW: Forever, installs the addon, and updates it whenever you run it. Double-click **Update automatically at startup** once and it keeps itself current.
- **WowUp:** pick your *Forever* install from the dropdown at the top, then Get Addons > Install from URL, paste `https://github.com/Donaga/epu-guild-tools` and click Install. WowUp updates it like any other addon.
- **By hand:** quit WoW, unzip `EPUGuild-x.y.z.zip` so `Interface\AddOns\EPUGuild\EPUGuild.toc` exists, then start WoW again. A full restart is required when an update adds files/folders; `/reload` alone is insufficient.

Use just one of these; each would try to update the same folder. In game, the addon tells you when a guildmate has a newer version. On Discord, the bot announces each release and `/download` gives the links.

The release workflow attempts a CurseForge upload when its project settings and token are configured. Check the actual workflow/upload result; CurseForge review timing varies. Publishing a GitHub release alone does not prove its assets or CurseForge file are ready.

## Making a release

Use the [release/support checklist](docs/install-and-support.md#maintainer-release-checklist). Review focused PRs and exact-head checks, record the required [live-client evidence](docs/live-client-smoke-tests.md), then promote a reviewed commit under the agreed release authorization. A version bump or passing simulation is not a live-client pass. **Do not promote a pilot to stable while its recorded live gates remain unmet.**

Publishing a GitHub release starts [.github/workflows/release.yml](.github/workflows/release.yml). It tests the code, builds the Windows helper and produces `EPUGuild-x.y.z.zip`, `EPU-Updater-x.y.z.zip`, `epu-discord-x.y.z.zip`, **`EPU-Sync-Helper-x.y.z.zip`** and WowUp's `release.json`. Verify all jobs, attached assets and any CurseForge upload before announcing availability; build/review time is not guaranteed. Bot/helper automatic updates follow eligible published releases, not local branches or arbitrary CI artifacts.

**CurseForge (optional):** each release can also upload to CurseForge. Create the project once on CurseForge, then in GitHub go to Settings > Secrets and variables > Actions and add a **secret** `CF_API_KEY` (an API token from your CurseForge author account) and a **variable** `CURSEFORGE_PROJECT_ID` (the numeric Project ID from the project page). Until both are set, the upload step just skips. The text in `media/curseforge-description.md` and the logo in `media/epu-logo.png` are ready for the project page.

## Running the tests locally

Use a separate checkout/environment from a running bot. The same suite discovery as CI is:

```powershell
$epuTestEnv = Join-Path $env:TEMP ('epu-tests-' + [guid]::NewGuid().ToString('N'))
py -3.12 -m venv $epuTestEnv
$epuTestPython = Join-Path $epuTestEnv 'Scripts/python.exe'
& $epuTestPython -m pip install lupa -r epu-discord/requirements.txt
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
& $epuTestPython tools/build_guide_catalog.py --check
& $epuTestPython tests/run_all.py
```

`tests/run_all.py gold` (or `helper`, `recipe`, etc.) runs matching suites, not the full release regression set. On Windows, also run `./tests/test_updater.ps1 -ScratchRoot $env:TEMP` for isolated staged-install/inbox-preservation checks. See [test and package verification](docs/install-and-support.md#developer-validation) for packaged-helper and live-client distinctions.

0.47.2 is the owner-approved stable rollout. Earlier pilot tags and their assets remain retained.

The full live-check policy remains the default for future releases. The specific 0.47.2 exception and unverified cases are disclosed in its release evidence.

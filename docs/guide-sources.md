# Maintaining the Forever guide library

`data/guide_sources.json` is the reviewed source registry. Run
`python tools/build_guide_catalog.py` after editing it; commit the resulting
`EPUGuild/GuideCatalog.lua`. The game reads this offline catalog and never
downloads web pages. Summaries are original, short descriptions, with credited
authors and copyable full-source links. Do not reproduce complete articles,
talent allocations, quest routes or material tables.

## Selection and coverage

The initial review on November 7, 2026 compared Forever-specific class,
leveling, talent and profession sources from Mobalytics, Method, Icy Veins,
WoW-Professions and 60.tools. The catalog has 107 sources; a player sees only a
small relevant subset. Creator-authored Mobalytics class routes are the default
leveling source. Method offers an alternative. Icy Veins adds class references
and matching specialization routes. 60.tools supplies class planners and
profession routes. These choices prioritize coverage and useful explanations
for a casual leveling guild, and are editorial choices rather than universal
rankings.

Several sources still contain beta/pre-launch assumptions despite a recent
page date. Preserve those labels. Some WoW-Professions routes still explicitly describe beta-derived advice;
retain those labels per article. Tailoring and Alchemy have since removed their
beta disclaimers and remain optional alternatives after individual review. Some Method
crafting pages describe coverage only through skill 225: keep them capped at
224 and choose an applicable broader route from 225 onward. Do not trust a
1–300 title over the actual article. 60.tools currently identifies launch data
build 1.60.1.70790; a data snapshot is not proof of later tuning compatibility.
Some general zone pages have stale or inconsistent ranges and were excluded.
Do not substitute Classic, Season of Discovery or Retail advice for Forever.

The November 9 review capped Method Skinning at skill 224 and Herbalism at
204. On November 23, Skinning coverage was expanded through 299 after reading
the added 225-300 sections. Its stale introduction is flagged. Herbalism
retains its cap because the later sections remain speculative. Leatherworking
retains a beta disclaimer. A `focus` label identifies a class leveling path aimed
at one playstyle; it remains a labelled option before a playstyle is chosen and
is hidden when a different focus is chosen. A stricter `spec` entry requires a
matching chosen/detected specialization. Saved guides bypass neither filter.
Short `notice` fields flag verified conflicts or announced changes without
inventing post-hotfix builds.

Blizzard confirmed that the delayed Enhancement tuning went live on November 12.
The November 13 Mobalytics guide now favors Strength and Attack Power. The
Icy Veins leveling reference still ranks Intellect above Strength and carries
a dated caution. No talent allocations are copied into the catalog.

The full automated check found 98 accessible
sources and nine Mobalytics HTTP 403 responses; blocked pages were checked with
the web tool. No broken links were confirmed. Icy Veins text was unchanged even
where raw-page hashes differed. Beta route table edits were read but no recipe
quantities are copied into the addon.
Blizzard also confirmed a November 8 hotfix increasing dungeon enemy kill XP by
50%; class leveling sources now carry a dated note about older route comparisons.
Since November 13, dungeon kills award zero XP to the entire party when the enemy
is trivial to any party member. Since November 20, each dungeon allows five
entries per hour. The November review also records the reduced group healing
from Vampiric Embrace while explaining that solo self-healing is unchanged.
See the official hotfix references in the registry.

Player relevance is mandatory: current class, level, learned profession IDs and
skill range, and matching talent focus for specialization entries. Never show
other classes or unlearned professions through saved guides or alternatives.
Use live skill APIs, not another character's cached profession data. Where a
recognized active specialization is unavailable, let the player choose a focus
from their own class; never infer a Classic tree from a Retail numeric index.
Private bookmarks, notes and progress stay in the per-character saved variables.

## Weekly review procedure

The chat automation **Review EPU Forever guides** runs Mondays at 9 a.m.
America/Indianapolis. This is an external Codex task, not an addon timer or a
GitHub workflow. Local automation needs the computer and Codex app running.

1. Read repository instructions and inspect the worktree. Preserve unrelated
   work. Review current official Blizzard Forever hotfixes and class tuning;
   `patchSources` records starting references, not a permanently current feed.
   In particular, November 10 tuning was announced but had not landed at the
   initial review. Do not describe future changes as already live.
2. Run `python tools/check_guide_sources.py --output /path/to/report.json`.
   This read-only report fetches approved HTTPS hosts with bounded requests.
   A changed text hash is a review signal, not evidence that advice changed.
   Dynamic navigation, ads and timestamps can also change the hash. The checker
   does not modify the registry or make content decisions.
3. Read changed/relevant source sections and compare actual live coverage,
   talent/skill ranges, author update dates and official changes. HTTP 401/403/429
   means access is restricted, not that the guide is dead. Try a normal browser
   or another verified source; report what remains unverified. Confirm 404/410
   results and replacements manually before disabling a source.
4. Update only verified facts, original summaries, coverage, source URLs and
   metadata. `updated` is the publisher's date; `reviewed` is the date of actual
   editorial review, not merely a successful request. Update `pageHash` after
   examining the page. Use `needs_review` or `unavailable` to suppress an unsafe
   source when warranted. Flag uncertainty instead of inventing exact builds.
5. Regenerate the catalog and run `python tools/build_guide_catalog.py --check`
   and `python tests/test_guides.py` with the project's test dependencies, plus
   relevant regressions. Inspect the diff and privacy/relevance behavior.
6. For substantive verified corrections, bump the TOC patch version and
   changelog, create a focused PR, wait for all checks, merge, wait for main
   checks, and publish the next patch release using the established release
   process. Verify Release workflow success and addon, companion, updater and
   release.json assets. Do not release merely to advance review dates.
7. Report checked sources, actual changes, remaining uncertainty and the PR or
   release link. If nothing needs changing, report that without making a release.

The UI shows each source's status, publisher date and editorial review date;
after fourteen days it labels review as due. That label is an age indicator,
not proof that the guide became wrong. Full guides open through a copyable URL;
the addon does not execute downloads, apply talents or silently change advice.

## December 7 review

The read-only health report reached 106 of 107 sources. Mobalytics Druid returned
403 but was readable through the web tool; no dead source was confirmed. The
97 changed hashes were review signals, not 97 verified editorial changes.

Hunter sources were read against the confirmed December 4 hotfixes: the older
Survival rotation chains Strider Kick into Multi-Shot, and the class overview
still gives the old Lone Wolf value. Dated notices warn about these conflicts
without inventing replacement rotations. Method Hunter now describes a live
Beast Mastery route and is filtered to that focus. The November 4 Balance route
still uses old talent names after November 25 changes. WoW-Professions Tailoring
now describes a full live route, late pattern acquisition and Loom limitations,
so its obsolete beta label was removed; its stable ID and optional status remain.

The December 4/7 announcement is not evidence that every planned change has
landed: only Hunter tuning is confirmed in the current hotfix log at review time.
The delayed November Enhancement changes remain confirmed live November 12.
Method Herbalism still labels 205+ as speculation and Method Tailoring still
labels 225+ untested, so their caps remain. Other unverified publisher dates,
client builds and source hashes were left unchanged.

Sources: [official hotfix log](https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-december-4-2026/2403040/1),
[tuning announcement](https://us.forums.blizzard.com/en/wow/t/class-tuning-incoming-december-4-7/2438971).

## December 14 review

The read-only check reached 98 of 107 sources: 95 changed hashes, three unchanged
and nine Mobalytics HTTP 403 access limitations. No missing guide was confirmed.
These hash changes do not certify editorial changes; unreviewed entries retain
their existing dates and limitations. Mobalytics class pages could not be
certified current in this review.

Read the [WoW-Professions Alchemy article](https://www.wow-professions.com/forever/alchemy-leveling-guide)
through its 225-300 section. The beta disclaimer is gone; trainer, recipe access
and perk-dependent shopping estimates now accompany the full route. Corrected
its obsolete beta label while retaining its optional status and skill range.
No recipe quantities or talent allocations are copied.

Read [Icy Veins Frost Mage](https://www.icy-veins.com/wow-forever/frost-mage-leveling)
leveling, defenses and utility sections and its displayed November 17 update
date. A short dated notice flags the newer lower-rank defensive improvements.
These two entries alone receive a December 14 editorial date and current hash.
Character, specialization, profession and skill relevance and private bookmarks
are unchanged.

The [official December 11 hotfix log](https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-december-11-2026/2403040/1)
confirms lower-rank Mage defenses, Priest shields and Warlock Drain Life changes,
Hunter pet fixes and Alchemy cost/duration changes. The Alchemy notice directs
players to live recipe costs before bulk shopping. Its December 7 section also
confirms that the remaining previously announced tuning went live; the November
12 entry explicitly confirms the delayed November 10 deployment. This is a
confirmation of historical rollout, not a new talent recommendation. Remaining
class/spec pages and their exact post-hotfix rotations require further editorial
reading; their old review dates are retained.

## December 21 review

The read-only health check reached 98 of 107 sources. Nine Mobalytics URLs
returned 403. The remaining 94 changed hashes and four identical hashes do
not certify changes to the guide text. The Mobalytics advice remains unverified.

Read the leveling and relevant combat sections of Icy Veins' [Holy Paladin](https://www.icy-veins.com/wow-forever/holy-paladin-leveling),
[Discipline Priest](https://www.icy-veins.com/wow-forever/discipline-priest-leveling),
[Restoration Shaman](https://www.icy-veins.com/wow-forever/restoration-shaman-leveling)
and [Fury Warrior](https://www.icy-veins.com/wow-forever/fury-warrior-leveling) guides.
All four show a November 16 publisher update. The [Blizzard hotfix log](https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-december-18-2026/2403040/1)
confirms the later healing changes and the Fury Enrage fix. It also reconfirms
November 12 for the delayed Enhancement changes. The four spec entries have
dated cautions, updated publisher dates and the hashes of the reviewed pages.

## December 28 review

Read [Method Tailoring](https://www.method.gg/wow-forever/tailoring-in-wow-forever-1-300-leveling-guide-and-trainers), including its December 9 author date,
225-300 route and pattern-dependent alternatives. The earlier untested
disclosure is absent, so the entry now covers skill 1-299. The source ID,
profession filter and bookmarks keep their existing meanings. Recipe quantities
and route tables remain in the original article.

The read-only health report reached 98 of 107 URLs, with nine Mobalytics 403
responses. Ninety-four changed hashes and four identical hashes are health
signals. The Holy Paladin and Restoration Shaman articles still predate the
December 15 healing changes. Existing dated cautions remain applicable.
Method Herbalism still describes 205+ advice as speculative. Blizzard's
[official hotfix log](https://us.forums.blizzard.com/en/wow/t/wow-forever-hotfixes-december-18-2026/2403040/1)
continues to confirm November 12 for the delayed Enhancement tuning.

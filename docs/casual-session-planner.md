# C12: casual session planner candidate

Open `/epu sessionplan`, select **20 / 45 / 90 minutes**, and optionally prefer the current zone. Review cards open the existing request, personal materials/training, guild activity, event/preparation, Market or zone guide controls. They never respond, approve, send mail, start a route, move the character or change calendar entries.

The window offers a short review order with a time budget per card. Five minutes are reserved for your own travel/setup review. These are planning-policy budgets, **not measured task durations or a timetable**. Scheduled appointments take precedence: check the displayed local start/end before starting another block. An event can extend beyond your available time; that is stated explicitly and requires coordinating partial attendance. No completion, XP, profit, capacity, access or live-node guarantee is implied.

## Evidence and scope

- Current level, exact zone label and map come from readable live APIs. Missing values remain unknown. Same zone does not establish distance or safe access.
- Existing Today tasks retain their current-character, recipient and bank-permission rules. Request/material/training completion is not inferred from opening a card. Source age remains visible; private request notes are not copied.
- Active public help posts are considered only within their author's stated level range. Their expiry is a posting deadline, not a completion estimate. Ask the author if help is still needed.
- Scheduled events must overlap the selected session. Organizers and current Going/Tentative responses remain relevant even when level data is unavailable; other events need a known level within the stated range. Known dungeon preparation opens the actual checklist; otherwise the event opens.
- D07 measured gathering is offered only for a reported material on the current known map and a profession detected by stable live skill ID. Manual reports do not establish current nodes or future yields. Review opens Market without starting navigation. The existing session summary reader may accrue an active measurement's elapsed time; the planner does not start/stop/report units or change measurement phases.
- The zone guide is a reference fallback; this planner invents no quest locations or durations.

Each issued action is single-use, bounded to five minutes and the selected window, and revalidated against character, guild, zone, level, current permission, source revision and availability. Resolved/expired/cancelled/moved activities cannot open through an obsolete card. Hidden or replaced UI callbacks are inert. Stale review offers Refresh instead of assuming success.

Only `cdb.sessionPlan={version=1,minutes=20|45|90,localFirst=boolean}` is saved. No zone, coordinates, task identifiers, notes, account links, helper configuration or shared protocol is persisted. Unknown future preference formats are preserved. The fixed three-row UI pool does not grow during repeated refresh.

## Verification

Synthetic Lua/client tests exercise actual duration/local preference/Review controls, bounded windows, ongoing-event overruns, unknown API evidence, private/current-character work, permission revocation, resolved/cancelled/expired/stale sources, known preparation and optional fallback, gathering without route starts, read-only shared state and zero widget growth.

Live WoW smoke checks **NOT RUN**: narrow/large-font rendering, real zone transition, native timezone display, actual event/preparation navigation and Market/zone guide integration. This candidate is not a release. Its new Lua files require a full game restart when eventually deployed.

Root launcher hook: `{"Session plan","Budget a casual session using your tasks and nearby guild activities","sessionplan"}`. Shared UI.lua and CommunityUI.lua are untouched.

# Combined activity controls review — 2026-12-10

The isolated review composes integration `620dcbc9309dea2b50db1bade5ddf6915f19406e`, mentor candidate `526b7b3c3f5131a802610cae794c2ddc855c622f`, and session candidate `2259e80d35bbc69a27bf54ba995af203fedf2054`. Composition base `ff5414fd7bced4601cdaf50c5182441030b56a2a` is preserved as `feat/activity-control-review-base`. Only additive TOC conflicts were resolved; no existing worktree or source branch changed. Local composition is for review/testing, not a GitHub PR merge or deployment.

## Concrete fixes

- Mentor profile forms previously bound guild/revision but not character identity. A same-guild character/store change with revision zero could use an old unsubmitted form. Context now includes owner and character store; session profile reset, stop, private unhide and delayed reload withdrawal use matching scope. The new `OpenMentorMatching` export supports existing extension hooks.
- Poll create previews, ballots, approval/finalization/cancel/open callbacks and explicit reshare now reject a changed character/guild context before acting. Opening a recorded event rechecks its current canonical draft mapping. No poll wire schema or event identity changes.
- Per-event reminder buttons retain owner/character/guild/event/start context. A stale button cannot snooze a newly rescheduled start or clear another character's private snooze. Existing programmatic callers without a context keep the prior API behavior.
- `/epu preparation` previously passed dungeon catalogue IDs into the event-based preparation checklist. An independent slash wrapper now presents relevant scheduled supported-dungeon **event IDs** and rechecks character, event revision/time and relevance before navigation. Empty selection opens the event board with an explanation. No event, signup, waypoint or readiness mark is authored by choosing an event.
- Session and preparation suggestions exclude events whose organizer left the roster and events explicitly declined by the current non-organizer. Existing organizer behavior remains intact.
- Existing event/activity/preparation detail hooks expose Availability polls, Plan a casual session, Mentors / learners and Choose activity preparation. These are navigation only; no automatic opt-in, poll sharing or contact. Root's shared launcher ownership remains separate.

## Ownership and compatibility

No UI.lua, CommunityUI.lua, WorkflowTools.lua, GoldTracker.lua, Data.lua or Comm.lua edits. No new message kind, shared field or saved schema. Case-sensitive M (mentors), p (polls), P (legacy map) and v (delivery claims) remain distinct; existing protocol registry fixtures pass.

MentorMatching.lua edits are confined to Reset/context/UnmuteMentor and the delayed PLAYER_LOGIN withdrawal guard. **Accept and Active replay/withdrawal blocks are untouched**, as assigned to native sync_build. Integrators must preserve that separate replay/quarantine change and Comm.lua queue guard. No conflict resolution or trust changes are claimed here.

Root should retain ActivityReviewUI.lua after MentorMatchingUI.lua and SessionPlannerUI.lua in the TOC. It delegates every unrelated slash and personal-action extension. Root may independently expose the public entry functions through WorkflowTools; this candidate does not edit that file or duplicate its launcher registry.

## Checks and bounds

The new 31-check fixture exercises actual pooled buttons, independent windows and the full slash chain, same-guild character/store changes, delayed callbacks, rescheduled reminders, preparation event routing/revalidation, declined/departed relevance and absence of outbound traffic/shared mutations for navigation. Existing mentor (48), poll (110), session (49), reminder (30) and protocol registry (26) checks pass in the composed candidate. Full-suite outcome and exact tested head are recorded in the lane handoff.

All validation is synthetic Lua 5.1. Live layout, client transitions, guild traffic, mentor contact, calendar actions and private helper data: **NOT RUN**. No GitHub merges, releases, deployments or installs. C09 historical readiness adapters remain blocked on verified API/mapping evidence; these fixes do not alter that claim.

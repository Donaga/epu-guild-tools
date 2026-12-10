# Combined activity integration lane — 2026-12-10

- Draft PR: https://github.com/Donaga/epu-guild-tools/pull/183, branch `fix/activity-control-integration`.
- Exact tested implementation head: `6e8029102ae0aa74fee624147e51e9956a0d56aa`. This lane record is a documentation-only follow-up.
- Worktree: `C:/Users/Owner/.codex/worktrees/roadmap-guide-coverage-activity-review/epu-guild-tools`.
- Focused base: `feat/activity-control-review-base` at `ff5414fd7bced4601cdaf50c5182441030b56a2a`, locally composed from integration `620dcbc9309dea2b50db1bade5ddf6915f19406e`, mentor `526b7b3c3f5131a802610cae794c2ddc855c622f`, session `2259e80d35bbc69a27bf54ba995af203fedf2054`. Additive TOC conflicts preserved all modules. Root's integration worktree/branch was not altered.

Full synthetic Lua 5.1 suite: **4,592 checks passed in 99s**, including 31 new actual-callback combined activity checks. Existing mentor 48, polls 110, session 49, reminders 30 and protocol registry 26 checks passed. `git diff --check` passed. No new protocol namespace or shared schema; uppercase M / lowercase p / legacy P / advisory v remain distinct.

Fixes: character/store/guild-bound mentor forms and delayed withdrawal, poll preview/vote/approval/finalization/open/reshare, reminder snooze/cancel tied to event start; preparation command selects relevant actual event IDs; session/preparation suppress departed organizers and explicitly declined non-organizer events. Independent detail hooks make activity tools discoverable. See [review and scope](activity-control-integration-review.md).

Integration: cherry-pick the implementation plus this record onto root's combined candidate. Preserve `ActivityReviewUI.lua` after mentor/session UI TOC entries. Root owns WorkflowTools launcher additions; no UI.lua, CommunityUI.lua, WorkflowTools.lua, GoldTracker.lua, Data.lua or Comm.lua edits. MentorMatching.lua Accept/Active are untouched; preserve sync_build's independent replay/quarantine and Comm queue fixes when composing. Changes there affect Reset/context/private unhide/delayed login callback only.

Live clients, layout, character transitions, network delivery, private helpers, Discord/calendar/contact: **NOT RUN**. No PR merged/release/deploy/install. C09 historical mapping/API block remains honest. C08/C09/C11/B11 branches preserved. Next assigned lane is D12 supply contracts with B06/B12/C07 dependencies; its work will be separate.

# C11 activity-time polls lane — 2026-12-10

**Partial candidate: working simulated poll/vote UI and approved proposal boundary; exactly-one activity creation remains blocked on a safe event commit API.** No live or shipped completion claim.

- Worktree: `C:/Users/Owner/.codex/worktrees/roadmap-guide-coverage-polls/epu-guild-tools`.
- Branch: `feat/activity-time-polls`.
- Base: C02/C03 #124 `feat/roadmap-usability`, `b132b616691b890ae67d24890b7ec833a81036f5`.
- Exact implementation head: `90ca7a1a51ba38bc3ccae2bfab769e21cc658343`; subsequent commit documents the contract/handoff only.
- Draft [PR #153](https://github.com/Donaga/epu-guild-tools/pull/153), targeting `feat/roadmap-usability` to keep the diff focused.
- Detailed protocol, APIs, bounds, private/helper scope and finalization limits: [activity polls contract](activity-polls.md).

## Implemented candidate

Independent `/epu polls` window: create/review/share multiple local time choices, explicit Yes/Maybe/No voting, received-vote counts, organizer choose/confirm draft, cancellation, navigation and explicit own-record reshare. C02 handles exact instants and ambiguous local times. Main UI.lua, CommunityUI.lua and Core.lua are unchanged; only two TOC additions register the new modules.

The new schema-v1 lowercase `p` envelope authenticates author/voter ownership independently of trusted-helper status. Definition generations invalidate old votes; replays are no-ops; forks quarantine rather than choose by timestamp; stale UI revisions fail. Poll records persist per character/guild, remain outside existing helper exports, and never author event responses. Ballots are shared with guild members, not anonymous. Queue refusal has an explicit local-retention/reshare message; accepted enqueue never claims receipt. No automatic relay, periodic sends or Discord/calendar publication.

## Explicit remaining integration

Do not call SaveGuildEvent directly from approval. That function generates a random event ID per creation and has immediate share/signup side effects; it cannot enforce exactly one event across retry, crash or divergent clients. The only implemented handoff is a stable `ActivityPollDraft` with `state='proposal_only'` and `activityCreated=false`. It is not a distributed commit, and a conflict arriving later can invalidate local approval evidence.

Root must design/review an idempotent event-creation key and atomic event/mapping recovery before enabling activity creation. Preserve explicit organizer approval and never turn poll votes into signups. E02 receipts are not integrated; counts reflect only received ballots. Late join/recovery requires organizer reshare followed by each voter's reshare; votes received before polls are rejected. Bounded local storage retains history and has no pruning/reset UI yet. Backend supports editing and up to five times; this candidate window creates two or three times and does not expose definition editing. These are documented product limits, not completed backlog claims.

## Validation

- New synthetic Lua 5.1 suite `tests/test_activity_polls.py`: **51 PASS**, including actual paced multi-client transport, ownership/forgery, simultaneous voters, replacement/withdrawal, malformed records, stale revisions, terminal replays, same/different-revision approval forks, ambiguous ballots, detached views, actual create/review/approve controls, ambiguous-local-time error handling, refused queue reporting, persistence reconstruction and expiry.
- Full final `tests/run_all.py`: **3,257 PASS in 87 seconds** on the implementation above, with `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`, using `C:/Users/Owner/AppData/Local/Temp/epu-foundation-tests/Scripts/python.exe`.
- Initial full run found the existing strict global-assignment guard rejected a newly named slash global. Fixed by routing the exact `polls` command through the addon-owned handler and delegating all other commands; no guard relaxation or shared source edit. The final full run includes the passing guard.
- Generated guide registry check: PASS. `git diff --check`: PASS. Hosted CI must be checked on final PR head.
- Actual WoW display, narrow/large-font window, live packet delivery, timezone API behavior and full live workflow: **NOT RUN**. Fixture UI execution is not visual client validation.

C08 remains separately on draft #130. C09 remains research-only and blocked on draft #141. No external addon was installed, no private helper/bot configurations or volunteer folders were touched, no real Discord/chat/calendar/game action was exercised, and no merge/release/deploy occurred.

# C11 activity polls v1 — candidate contract

Open `/epu polls`. This independent window lets an organizer review and share two or three proposed local times, then lets guild members explicitly vote Yes / Maybe / No. The backend supports two to five distinct ascending epoch instants. Local input uses C02 `ParseEventLocal`; ambiguous DST hours require `earlier` or `later`. The review shows viewer-local, UTC and realm time with the existing current-offset/future-DST caveat. Duration is 15–480 minutes; capacity is 2–40. All proposed starts must be at least a minute ahead and within 28 days of poll creation.

**Partial C11 candidate:** organizer approval closes the poll and exposes a proposal-only draft. It does not create an activity. Exactly-one activity creation is a separate, unresolved integration gate. Poll votes are never signups or confirmed attendance. Live client/layout checks have NOT RUN.

## Separate transport and ownership

Existing addon transport carries a new lowercase `p` message kind with `{schema=1,guild,kind,id,record}`. `kind` is `poll` or `vote`. Unknown versions, wrong guild keys, non-GUILD channels and nonmembers are rejected. The transport authenticates sender; the poll owner or voter must equal that sender. Officers/helpers receive no relay or rewrite exemption. Unknown fields are discarded by record sanitizers.

Poll record: `owner,title,created,changedAt,revision,generation,minutes,capacity,slots,status,selected?`. IDs start with the owner plus the unit separator and `P:`. Times are integer epoch seconds; slots are sorted and unique. Status is `open`, `approved` or `cancelled`. Approved records require exactly one selected proposed instant. Other statuses cannot carry a selection. Integer revisions are limited to 1–1,000,000; timestamps are bounded to the recent 30-day window and at most five minutes ahead. Creation time and owner are immutable.

Vote key: poll ID, record separator, voter. Vote record: `who,poll,generation,sequence,changedAt,choices`. Choices map proposed instants to `yes`, `maybe` or `no`; omitted choices mean no recorded choice. An empty choice map clears availability. Votes bind to the exact proposal generation, never to a title or array index. Definitions changed by the owner invalidate older-generation votes. No vote is authored on behalf of another member; duplicate votes replace the same voter's ballot rather than add to totals.

Storage is `EPUGuildCharDB.activityPolls[guildKey]` with separate polls, votes and conflict flags. **These records are guild-shared, not anonymous/private ballots**, despite character-scoped persistence. They are not added to `CASUAL_FIELDS`, guild/event snapshots, helper exports or the existing shared bridge schema. No helper access scope is widened. There are caps of 200 stored polls and 2,000 stored ballots per character/guild; a full store refuses new entries. Automatic history pruning/reset controls are not implemented in this candidate. Polls older than 30 days are hidden/rejected for receipt; retained local history still consumes the cap.

## Delivery and partial evidence

Only explicit user mutations or Share my records enqueue poll messages. Opening, viewing and Refresh view do not broadcast or request anything. Share my records sends only the current character's own records. Poll owners must reshare polls and voters must reshare their own votes for late joiners. There is no automatic relay, acknowledgement, global quorum, Discord bridge or offline mailbox. A vote received before its matching poll is rejected; reshare after receiving the poll. Late votes after closure are rejected. Thus counts can differ between clients and are labelled as received evidence, not a complete ballot census.

The common paced/chunked transport is reused unchanged. Queue refusal retains the local change and reports an explicit reshare remedy; accepted enqueue is not proof of delivery. E02 end-to-end receipts are not integrated. This preserves unknown delivery rather than advertising live synchronization.

## Replay, stale actions and finalization boundary

Identical record/revision replays are no-ops. Older open snapshots cannot reopen a terminal poll. Same-revision divergent owner records mark a persistent conflict; contradictory terminal transitions also mark conflict even across different revision numbers. Poll conflicts block voting/editing/approval and draft retrieval, and cannot be cleared by choosing a later timestamp. Create a new poll to resolve one in this candidate. Same-generation/sequence ballot forks exclude that ballot; an explicitly newer vote can resolve it.

Mutation APIs require the expected poll revision. Approval verifies owner, conflict-free open state, the expected revision and a future selected proposed instant. Repeated approval of the same already-approved instant returns the same deterministic draft ID. Choosing another instant or reopening is rejected. UI previews are invalidated on refresh/cancel/close; changed creation input requires a fresh time review. Detached views/drafts prevent callers from mutating stored tables accidentally.

`ActivityPollDraft(id)` returns `{schema=1,id=pollID..':draft',poll,guild,owner,pollRevision,title,starts,minutes,capacity,approvedAt,state='proposal_only',activityCreated=false}`. It refuses conflicting, non-approved, orphaned or expired/too-soon proposals. An approved snapshot can arrive before the original open record; receiving it still creates no activity or signup. Receipt does not prove that no conflicting owner snapshot exists elsewhere. **This is not distributed consensus or an exactly-once event commit.**

The existing `SaveGuildEvent(opts,id)` cannot supply the required commit boundary: a new call generates a random event ID, publishes the record and adds an organizer signup. Its optional ID edits only an already-existing local event; it is not an idempotency key. A separate poll-to-event side table cannot safely repair a crash between event creation and mapping persistence or concurrent stale clients. This candidate deliberately never calls that API and does not copy its event mutation logic.

## Integration hooks

- `SaveActivityPoll(options, id?, expectedRevision?)` creates/edits an own open poll. Returns ID and optional queue warning, or nil and a fixed validation reason.
- `VoteActivityPoll(id, expectedRevision, choices)` writes only this character's ballot. Returns success and optional queue warning.
- `ActivityPollList()` and `ActivityPollView(id)` return detached local evidence including received counts, own choices and conflict state.
- `ApproveActivityPollDraft(id, expectedRevision, selectedInstant)` returns the approved draft and optional queue warning, or nil/reason.
- `CancelActivityPoll(id, expectedRevision)` closes an own open poll; terminal states cannot reopen.
- `ActivityPollDraft(id)` is the safe read-only handoff boundary described above.
- `ShareOwnActivityPolls()` returns enqueued/refused counts. `MergeActivityPoll(sender,envelope,channel)` is the validated ingestion entry point.

`ActivityPolls.lua` loads after Community.lua. `ActivityPollsUI.lua` loads after UI.lua and delegates every non-`polls` command to the existing addon-owned slash handler. No shared UI.lua, CommunityUI.lua or Core.lua edits. Root should preserve these two TOC entries when integrating C02/C03 #124 and other lanes.

To complete C11, design an idempotent event-creation API with a stable poll key, atomic event/mapping semantics, organizer authorization, duplicate/replay conflict rules and crash recovery. It must explicitly avoid chat/calendar publication and prevent votes becoming signups. Then add a separately reviewed activity-commit confirmation UI and real multi-client/live checks. Do not wire the present draft straight to repeated SaveGuildEvent calls and call the requirement complete.

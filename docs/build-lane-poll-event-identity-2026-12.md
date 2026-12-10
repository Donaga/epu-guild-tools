# C11 poll event identity lane — 2026-12-10

- Branch: `feat/poll-event-identity`; isolated worktree `C:/Users/Owner/.codex/worktrees/roadmap-guide-coverage-poll-finalize/epu-guild-tools`.
- Draft PR: [#162](https://github.com/Donaga/epu-guild-tools/pull/162), stacked on preserved #153 / `feat/activity-time-polls` at `06a0979b0c4bcb56249dbe1ea1bc88548107084f`.
- Exact tested implementation head: `dd512d3a89e959ff14c5773c119c05ea337163a9`. This record is a subsequent documentation-only commit; final PR head/CI can be read from GitHub and the handoff.

## Implemented boundary

`CreateGuildEventFromPoll(id, expectedRevision)` validates current owned approval and maps its canonical P identity injectively into reserved EP event identity. One local event assignment contains immutable approval evidence. Duplicate calls and another organizer device derive the same key; conflicting approval never gets a second identity or overwrites stored content. Existing later edits/cancellation survive retries. New creation preserves limits and trust rules and never adds an RSVP. Legacy SaveGuildEvent retains its ordinary behavior and preserves evidence on explicit edits.

Independent `/epu polls` window: approve draft, Create activity preview, Confirm create, then Open activity. No receipt-triggered creation. No shared UI.lua/CommunityUI.lua/navigation changes. See [full contract and limitations](poll-event-identity.md).

## Validation

- Full local test run: 3,281 checks passed; only `test_bot_self_update.py` failed because sandbox prevented temporary Git HEAD creation. Rerunning that synthetic fixture with required permissions passed all 34 checks.
- After final evidence wording and existing-event button check: both poll suites pass 110 checks (51 original + 59 new). New suite covers delayed/reordered organizer clients, two snapshot arrival orders, real paced synthetic addon transport, conflicting evidence, stale/future/namespace/creator inputs, capacity limits, interrupted post-assignment notification, explicit UI callback and legacy creation/edit/cancel behavior.
- `tools/build_guide_catalog.py --check`: pass, no catalog edits or review date changes. `git diff --check`: pass.
- Runtime: isolated temporary embedded Python 3.12 copy with existing Lua 5.1 lupa package. Previous venv executable no longer found its Python312 home; no installed runtime/addon/private helper was modified.

## Remaining integration gates

1. Integrate after #153 and its C02/C03 #124 base; preserve both independent poll TOC entries. Root owns shared navigation. No E02 delivery receipt hooks added.
2. Mixed-version proof stripping: old clients discard pollOrigin, so upgraded clients reject their proofless EP snapshots. Legacy-client event relay/edit and digest agreement are not supported/certified; review rollout before live use. Existing helper scopes unchanged, but ordinary finalized events remain visible to existing event consumers.
3. Conflicting disconnected organizer approvals can retain different content under the same key on different clients. Merge quarantines conflict without overwriting; no automatic reconciliation or distributed consensus claim. Snapshot identity deduplication is not atomic network confirmation or guaranteed SavedVariables flush.
4. Live multi-client flow, layout, client compatibility, private helpers, Discord, native calendar and external publication: **NOT RUN**. Nothing installed, merged, released, deployed or sent to live game/Discord. C08 and blocked C09 candidates remain separate.

## Protocol reservation inventory (C10 coordination)

C11 does **not** reserve or use uppercase `M`. No C11 conflict with C10's proposed mentor advertisement kind. This records the published contract without changing it.

- New case-sensitive Comm kind: lowercase `p` only, registered as `ns.comm.p` in ActivityPolls.lua. Envelope fields: `{schema=1,guild,kind,id,record}`, with `kind='poll'|'vote'`; authenticated GUILD sender must own that poll or ballot.
- Poll record fields: `owner,title,created,changedAt,revision,generation,minutes,capacity,slots,status,selected?`. Poll key: `owner + US + P:created:nonce:serial`.
- Vote record fields: `who,poll,generation,sequence,changedAt,choices`. Vote key: `pollID + RS + voter`; choices map epoch instants to yes/maybe/no.
- Persisted poll store: `EPUGuildCharDB.activityPolls[guildKey]` with `polls,votes,conflicts,voteConflicts`. This store is not added to CASUAL_FIELDS or helper snapshots; ballots are guild-shared via p, not private ballots.
- Finalized activities reuse existing uppercase `D` record synchronization and existing `guildEvents` field. No additional Comm kind or top-level shared field. Reserved event key: `owner + US + EP:created:nonce:serial`.
- New nested guildEvents field: `pollOrigin={schema=1,poll,created,approvedAt,revision,generation,title,starts,minutes,capacity,proposed}`. Existing event field/trust validation remains in force. Proof-stripping mixed-version limitation remains as documented above.
- US means byte 31; RS means byte 30. P:/EP: are record-key namespaces, not Comm message kinds. Event finalization adds no new slash command beyond the existing candidate's `/epu polls`.

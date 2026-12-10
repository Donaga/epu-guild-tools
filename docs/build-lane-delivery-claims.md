# B02 advisory delivery claims v1

## Contract before implementation

Independent branch `feat/advisory-delivery-claims`, based on foundation `ebe06b9e28863b3e058a6b855b07ff331b51bd8c`. B08 final PR run `48570158628` passed at head `1a1640da1e8d216b3a261e5a592ea5701b2f7649`; B08 files remain in their own checkout.

New module only, with a separately versioned additive guild store `deliveryClaimsV1` and unused addon message kind `v`, envelope version 1. Older clients ignore the message. No ordinary request/delivery fields or existing sync digests change. Delivery claims are advisory, never a transactional reservation, proof of delivery, or exclusive cross-client ownership.

Each request retains separate per-owner records. An authenticated current roster sender may announce only its own claim. Claim creation/renewal requires existing bank trust and a current approved, non-crafter item request with a current guild recipient. A claim records owner, request ID, monotonic revision, issue/expiry time, recipient, remaining quantity and an allowlisted current request fingerprint. Only the owner can release its record; release tombstones outrank same-revision active records. Claims last five minutes and are never auto-renewed. Tombstones and expired records remain through a bounded replay window before pruning. Malformed/oversized/future/expired payloads are rejected; per-owner and total record caps bound storage.

Transport uses the existing serializer, rate-limited Send queue and authenticated message dispatcher. No officer relays another owner's claim. Explicit Refresh asks online owners for their own current records/tombstones with per-sender response throttling. There is no complete-fleet acknowledgement and no assumption that an absent claim means nobody else is preparing mail.

Evidence lists owners deterministically. Two valid simultaneous claims are `competing`, with no elected winner. Changed requests, expired claims and revoked authority are excluded from active ownership and explained. Delayed/replayed older claims cannot replace a retained newer release. Existing request fields are never modified by claim, release, refresh or evidence reads.

Focused runtime wrappers around MemberMailPreflight and ValidateMemberMailDraft will preserve B01 checks and add claim-evidence fingerprints. Known competing/other-owner claims block addon preparation; changed claims invalidate a retained preview/draft review. Existing native Send is never intercepted or disabled. Actual request/recipient/inventory/postage checks remain B01's authority; the player and server still control sending. New request-details Claim/Release/Refresh controls may be installed through AddPersonalActions, without shared UI.lua/CommunityUI edits.

All tests use disposable mocked clients and packets. No actual guild message, bank/mail action, private data, stable release or deployment is authorized by this candidate. Live-client gates remain NOT RUN.

## Implemented root integration contract

Load `DeliveryClaims.lua` after MemberMail.lua, MailSafety.lua, Sync.lua and WorkflowTools.lua; load `DeliveryClaimsUI.lua` after it. This candidate appends both to the TOC. The lowercase `v` message kind must remain unique when integrating other lanes. No changes to Data.lua, Sync.lua, MailSafety.lua, UI.lua or CommunityUI.lua are required.

- `ClaimDelivery(requestID)` explicitly records/renews this character's five-minute claim and queues its announcement; returns `(ok, message)`. It rejects known competing/other claims, unknown/unconfirmed/non-approved/crafter/service requests, aliases instead of full recipients, missing current membership and missing bank trust. Simultaneous isolated claims remain possible and are subsequently shown as competing.
- `ReleaseDeliveryClaim(requestID)` creates this owner's tombstone without changing any other owner. A current member whose bank authority was revoked can release an already-known own record. A boolean success proves local recording, never remote receipt.
- `RefreshDeliveryClaims()` explicitly requests direct-author updates. Responses include only the responding character's own records; a requester is rate-limited to one response per owner every 30 seconds. No relays or auto-renewal. Absent/offline/older clients are not inferred to be free of competing work.
- `DeliveryClaimEvidence(requestID)` is read-only and returns `advisory=true`, `exclusive=false`, deterministic `records`/`active` arrays, `context`, `status`, `message` and `fingerprint`. Status is `none`, `mine`, `other`, `competing` or `unavailable`. Per-owner statuses explain `active`, `released`, `expired`, `authority_changed`, `request_changed` and `clock_uncertain`. Expiry is checked at read time, without deleting requests or automatically claiming success.
- `MemberMailPreflight` is wrapped once: existing B01 recipient/request/inventory/lock/draft checks are preserved, `deliveryClaims={v=1,fingerprint,evidence,exclusive=false}` is attached, and the preview fingerprint includes claim evidence. Known other/competing claims add blockers. Existing MailMemberRequests dynamically calls this wrapper before moving anything; stale previews are rejected before bag mutations.
- `ValidateMemberMailDraft` is wrapped once: it preserves all B01 actual recipient, current request/remainder, attachments, postage and permission checks, adds claim blockers, and rejects changed/missing claim evidence from a retained snapshot. A newly received claim refreshes an already-prepared native review panel via `BeginBankMailReview(...,true)`. No SendMail/native Send hook exists. Root should continue calling this current review immediately before presenting any send advice; `canSend` is advisory and never proof of a send or delivery.
- Request details gain explicit Claim/renew, Release my claim and Refresh claims controls through an AddPersonalActions wrapper. Root may reuse `report.deliveryClaims.evidence` in the combined-mail preview, but must not label it exclusive/reserved/confirmed delivered. Preserve the wrappers and snapshot fields if refactoring B01.

## Protocol and replay limits

Wire envelope `{v=1,record=...}` or `{v=1,query=true}` uses existing authenticated GUILD/WHISPER transport and queue. Each record allowlists `v, owner, request, revision, issued, expires, on, requestToken, recipient, remaining`. Owner must exactly equal the authenticated current-roster sender. Active records additionally require current bank trust. Unknown versions and channels, oversized fields, invalid integers, expired active records and stamps more than 30 seconds ahead are rejected. Only field copies enter storage; caller tables are not retained.

Five-minute claims have exact `expires=issued+300`; tombstones have `expires=issued`. Records are retained until 630 seconds after expiry and pruned only during accepted merges. Claims older than their expiry cannot resurrect even after tombstone pruning. Owner revisions are monotonic using NextVersion; equal-revision releases outrank active claims, with canonical ordering for other ties. Caps: 64 records per owner and 2,048 total; existing records may still be released at capacity. Clock skew/rollback and transport failure are limitations, not ownership guarantees. No broad snapshot/digest migration or legacy-client compatibility claim is made.

## Validation and gates

- Dedicated offline multi-client fixtures: 69 checks PASS. These exercise actual addon serialization/dispatch, simultaneous claims, owner-only releases, opposite replay orders, same-revision collisions, persisted tombstones, trust revocation, malformed/future/expired data, bounded storage, direct-author query throttling and real B01/native-review/detail callbacks.
- Existing B01 preflight: 22 checks PASS. Generated guide registry/catalog: PASS.
- Full repository Python suite: **3,137 checks PASS in 68 seconds**, using the foundation test environment with `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8`. Exact source head and PR are recorded below after publication.
- Live WoW, real guild transport timing/throttling, mixed client versions, UI text wrapping, full bags, real mail sending/rejection and clock skew across machines: **NOT RUN**. No stable release/deployment/installed-addon change or private data access.

This is an offline implementation candidate, not completed live validation. B01 live gates still block stable rollout. Native Send remains controlled by the player and server; an advisory record never changes request delivery totals.

## Publication evidence

Implementation/test head: `a9c6eef521a7663d384509e59fc3a570f1b45cf5`.
Draft PR: [#158](https://github.com/Donaga/epu-guild-tools/pull/158), targeting `feat/roadmap-foundation`.
Worktree: `C:/Users/Owner/.codex/worktrees/roadmap-delivery-claims/epu-guild-tools`; branch `feat/advisory-delivery-claims`.
This following documentation-only commit records source/PR evidence without changing the tested modules. Requery exact current head/checks before integration. B07/B08 and every existing checkout are preserved. All live gates above remain NOT RUN.

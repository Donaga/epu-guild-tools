# B04 visible fulfilment queue and recovery

Independent branch `feat/fulfillment-queue-controls`, based on B02 head `f5eedae3bd1771bf0bab5da33748ae75670e5771`. B02 final PR workflow `48573596956` passed. Preserve B08 mail warnings during root integration; this lane does not edit MailSafety.lua or shared UI/navigation.

## Contract before implementation

New FulfillmentQueue.lua and FulfillmentQueueUI.lua modules expose `/epu deliveries` and additive AddPersonalActions controls. The queue groups current remaining active bank item requests by recipient, separates recorded approvals from pending requests, uses existing B01/B02 preflight to show carried stock/blockers/claim evidence, and labels bank data as snapshots. Carried stock is shared across recipient rows, not reserved or additive stock.

One explicit Review/Resume action recomputes the recipient's current queue entry and opens existing `membermail` preview or matching `membermaildraft` review. The existing Prepare draft callback performs final B01/B02 request/recipient/inventory/claim checks. Native Send stays manual. Pending/invalid-recipient requests open the real request details for review. Stale row callbacks never act on old request snapshots.

Only the last explicitly selected recipient and guild may persist in per-character private settings. Preparation/failed/closed/send-reported notes are session-only, advisory and tied to the current guild. No shared request, stock, claim or delivery record is changed by queue viewing or recovery. Mail failure and closure expose fresh next steps; success events merely trigger rereading existing remaining quantities, not new delivery accounting.

The window uses bounded pagination and widget pools, with explicit Refresh and Resume controls and scroll clamping. All tests are disposable mocked UI/mail/claim fixtures. Live client, actual guild transport and real Send gates remain NOT RUN.

## Implemented controls and root mail-review contract

Load FulfillmentQueue.lua after B01 MemberMail/MailSafety and B02 DeliveryClaims, then FulfillmentQueueUI.lua after existing UI, WorkflowTools and DeliveryClaimsUI. The TOC appends these two files. Preserve B08 MailSafety warnings and the B02 preflight/draft wrappers when integrating; this lane changes none of those source files.

- `OpenFulfillmentQueue()` opens the real `EPUGuildDeliveries` window. `/epu deliveries` and Open deliveries buttons on fulfillment, request, membermail and membermaildraft details invoke it. Refresh rereads current evidence. Previous/Next page through at most four recipient rows, with pooled fonts/buttons and clamped scrolling. Each row shows approval/pending counts, recorded approvers, current item quantities, blockers/recovery and active advisory claim states. Review opens the existing full item/stock-freshness list, rather than truncating the actual delivery preview.
- `FulfillmentQueueSnapshot()` returns deterministic recipient groups with IDs, recorded approval revision/author, pending/approved/remaining counts, B01 preflight items/blockers, B02 claim evidence, bank snapshot evidence, and a current next step. A matching prepared draft uses actual attached counts and labels `quantityBasis="attached in current draft"`; otherwise counts are `carried for next mail`. Neither is delivered quantity. Bank snapshots never count as carried stock. Recipient rows share carried inventory; their ready totals are not additive reservations.
- `OpenFulfillmentRecipient(key)` rechecks bank authority and recomputes the group by its key. It opens current `membermaildraft` only for the matching prepared recipient with an open mailbox; otherwise it opens a fresh `membermail` preview. Pending/invalid-recipient groups open current request details. A stale row whose recipient disappeared refuses navigation instead of acting on an old record. It never prepares automatically.
- The existing **Prepare draft** button calls B01/B02 MailMemberRequests with the fresh retained preview. That existing path rejects changed recipient/request/inventory/claim fingerprints before moving items, and opens `membermaildraft` after successful preparation. B04 wraps MailMemberRequests only to preserve its complete return tuple and record session recovery notes; it does not change its validations or attachments.
- The existing **Recheck actual draft** path still invokes current ValidateMemberMailDraft, preserving B08 variant warnings and B02 advisory conflicts in the root-composed implementation. Native Send remains manual. There is no new send hook, delivery counter or mark-filled action.
- Recovery notes are session-local and tied to the current guild/explicit prepared attempt. MAIL_FAILED retains existing requests/draft for review; MAIL_CLOSED discards no queue records and offers reopening/fresh review; MAIL_SEND_SUCCESS only causes a reread of existing request accounting. A mail failure after merely viewing a recipient is not attributed to that recipient. Failure text cannot identify every client failure cause; failed splits/full-bag-style refusals conservatively ask for locks/quantity/bag-space/draft review.
- Per-character `fulfillmentResume={v=1,guild,recipient}` remembers only the last explicit recipient choice. It is never shared or a request snapshot. Resume is disabled once no current requests remain for that recipient. Forget choice clears only this private setting. Guild changes and separate characters cannot reuse the saved recipient blindly.

Root must chain the module wrappers rather than replacing them: MailMemberRequests preserves prior return values; Changed calls the previous hook before refreshing the queue; AddPersonalActions and SlashCmdList call the previous implementations. All refreshes are debounced and do not send mail or claim requests. No new shared schema/protocol is introduced in B04.

## Validation and gates

- 44 new mocked checks PASS: actual slash/window/row/details/Prepare/recheck/resume controls, multi-item grouping, stale recipient and request callbacks, partial delivery, mailbox closure/failure, full-bag-style refused split, B02 conflicts, permission changes, private guild/character isolation, bank snapshot separation and 45-recipient bounded-pool/pagination/scroll behavior.
- Generated guide registry/catalog PASS.
- Full repository Python suite: **3,181 checks PASS in 89 seconds**, using `C:/Users/Owner/AppData/Local/Temp/epu-foundation-tests/Scripts/python.exe tests/run_all.py` with `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8`. Source/PR evidence recorded below after publication.
- Live WoW layout/text scaling, native inventory/mail behavior, real send failure/full bags, guild transport/mixed versions and stable rollout: **NOT RUN**.

This is an offline UI/workflow candidate. Do not infer actual delivery, cross-client exclusivity or completed live validation from the mocked tests or queue states.

## Publication evidence

Implementation/test head: `7839fce18dd7893ede30371270935d2c58414a11`.
Draft PR: [#165](https://github.com/Donaga/epu-guild-tools/pull/165), stacked on B02 `feat/advisory-delivery-claims` / PR #158.
Worktree: `C:/Users/Owner/.codex/worktrees/roadmap-fulfillment-queue/epu-guild-tools`; branch `feat/fulfillment-queue-controls`.
The following documentation-only commit records this evidence without changing tested modules. Requery current head/CI before root integration; integrate B02 first and preserve B08 mail warnings. Existing B07/B08/B02 and all other checkouts remain preserved. No live-client gate has been run.

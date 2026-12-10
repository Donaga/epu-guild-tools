# B10: missing-only reusable kits candidate

Use `/epu kits`. Choose an existing guild/example template, or customize targets/modes and **Save private copy**. Members can keep up to 24 private reusable templates; this does not edit guild templates or grant officer permission. Existing officer kit/project controls and legacy request behavior remain unchanged.

1. Check the **full Recipient name**. It defaults to the character opening the window, never their main. The picker offers current known account toons; bank-trusted users can choose another current guild member. Abbreviations and ambiguous/partial names are rejected by the new backend.
2. **Have** uses current carried bags, including the reagent bag. Personal bank, equipped items, mailbox contents and B09 alt snapshots are excluded. For a different toon, enter each known carried count explicitly, including `0`. Blank/failed/restricted scans remain unknown; they never mean zero. Check mail before re-requesting recently delivered supplies.
3. Review the target minus carried count minus remaining active requests already addressed to that recipient. For bank lines, available quantity uses B06 accounting and holder/snapshot evidence. Unreconciled accounting or approved crafts with unshared material demand block allocation until reviewed. Requests are capped at available stock by default. Explicit **Wait for supply restock** permits eligible historical supplies to wait; sold-out equipment/unknown historical items remain excluded and the toggle cannot bypass reserved equipment quantity.
4. Craft lines require a selected full-name current guild crafter who actually shares that item recipe, and an explicit material supplier. This is a pending craft request, never a promise of materials, skill readiness or completion.
5. **Review missing** shows exact quantities and excluded/unknown/already-covered lines. Editing a target/mode/title requires saving a private copy first. **Create shown pending requests** creates only the displayed eligible lines after rechecking recipient, carried counts, stock, template, policy capacity, recipe and character/guild scope. The review expires after three minutes. Every child starts pending, even for bank-trusted users in this new explicit-review flow. No automatic approval, stock reservation, withdrawal, craft, send-mail or calendar action occurs.

## Tracking and queue states

`/epu kitprogress` opens this character's local kit tracking. It shows actual child quantities, recorded delivery, active remaining quantities, missing/unavailable records and shortages not requested at the original review. Partial/cancelled/rejected states come from current shared request records. Viewing a request or preparing mail never marks a kit delivered. An explicit shared `filled` state is counted like the existing project workflow; it is not proof that the recipient collected mail.

A successful call to the existing throttled communication queue is labelled **Queued locally; guild delivery unconfirmed**. Refusal/error retains all child records and private tracking as **Saved locally; queue not confirmed**. **Retry queue** resends those same IDs only if their original pending contents and context still match; it does not create duplicate requests or overwrite later officer decisions. Normal full guild synchronization may also propagate saved request records; this label is local queue evidence, not proof that no peer received them. There is no new transport protocol or delivery acknowledgement.

Once ordinary officer review has approved bank children, bank-trusted users can open **Recipient mail**, which revalidates permission and approved requests before opening the existing combined-recipient mail review. Preparation and Send remain their existing explicit controls. B04 queue/claim integration is optional and is not duplicated here.

**Forget local entry** requires a second confirmation and removes only that private tracking entry. It never cancels its child requests. Tracking holds up to 50 entries, with no automatic expiry; missing shared history remains unknown rather than becoming complete. Private templates/plans use versioned `cdb.kitBuilder` data and are not shared. Newer private formats are preserved. No helper secrets, account-link metadata or unrelated notes are copied.

## Atomicity and limits

The new isolated `ReviewedRequests.lua` contract validates all children before writing any request or calling Send. It uses existing request schema, validation/ownership rules, policy counting, shared-recipe evidence, stock APIs and rate-limited transport. Local validation failures create zero children. A local all-or-none commit cannot reserve bank inventory across different clients; concurrent changes elsewhere may arrive after review. Pending requests require officer review, and actual stock/withdrawal permissions must be checked again during delivery.

## Verification and integration

Synthetic tests exercise carried/reagent versus bank counts, explicit alternate-recipient controls, partial/unknown deliveries, stock/recipient/template/quantity/context races, open limits, last-child validation failure, queue refusal/retry/idempotency, historical supply and equipment rules, incomplete B06 demand, private format preservation, actual Review/Create/Save controls, stale/hidden callbacks and fixed widget pooling. No live files or installed components are modified.

Live WoW checks **NOT RUN**: actual bag/reagent scanning, full-name menus with real ranks, large-font/narrow window layout, remote officer review and combined unsent mail. New Lua files require a full game restart when eventually released. This is an unreleased candidate.

Root launcher hooks: `{"Kit builder","Review missing eligible supplies for this toon or a selected recipient","kits"}` and `{"My kit progress","Track actual child requests and queue evidence","kitprogress"}`. Shared UI.lua/CommunityUI.lua remain untouched.

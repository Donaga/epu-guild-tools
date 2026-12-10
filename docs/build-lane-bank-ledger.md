# B06 bank item ledger lane — 2026-12-10

Status: read-only module candidate; shared UI integration and live validation remain outstanding. No release, deployment, merge, schema or protocol change.

- Base: `8f1ab9a`, branch `feat/roadmap-foundation`.
- Branch: `feat/bank-item-ledger`.
- Worktree: `C:/Users/Owner/.codex/worktrees/roadmap-bank-ledger/epu-guild-tools`.
- Tested implementation head: `1f3517c330839fe4f2311bacecfb37e46f880134` (later commits only document validation/PR).
- Draft PR: [#129](https://github.com/Donaga/epu-guild-tools/pull/129), base `feat/roadmap-foundation`.

## Accounting contract

`BankItemLedger(itemID)` returns a fresh detached view. Physical/requested/available totals come from the existing `BankRequestStock` API. Physical includes non-retired bank snapshots once, with `BankHoldings` using per-tab detail only when its sum agrees. `BankStockEvidence` retains B03 source/age explanations; recorded physical stock is not necessarily live or withdrawable.

The request breakdown reproduces existing accounting: pending/open/approved direct item requests deduct `Remaining`; only approved bank-funded craft requests deduct reagent units times remaining crafts. Filled/cancelled/rejected records remain context with zero deduction. Duplicate reagent entries are summed as the existing API does. `reconciled` detects divergence between the breakdown and canonical total. Availability clamps at zero; shortage remains visible. This does not allocate stock among members or create cross-client reservations.

Recorded deliveries reduce remaining demand once. Craft delivery quantities are craft units, not proof that materials were withdrawn. Donations (including voided/duplicate context rows) never add to snapshot stock. The historical donation subtotal excludes void/dup and is not a complete inventory movement balance; stored history may be capped. Approved bank-funded crafts with unshared reagents produce explicit unknown-demand warnings rather than invented quantities.

## Shared UI integration hooks (root owner)

The TOC loads `BankLedger.lua` after existing stock/evidence modules. No shared UI/navigation files were changed.

1. At bank item details (and optionally a request's item), call `local rows, ledger = ns.BankItemLedgerRows(itemID)` on each refresh. Render `rows` in order with wrapping and scrolling, retaining summary, warnings, provenance and accounting caveats.
2. Each row exposes `kind` and plain `text`. Request/donation rows additionally expose `detailKind` (`request` or `donation`) and `detailKey`, suitable for existing `UI:OpenDetails(row.detailKind, row.detailKey)` callbacks. Check current record existence when acting on a retained callback. No callback automatically approves, sends, moves, or edits anything.
3. `ledger.requests` has request ID, recipient, status, requested/delivered/remaining units, per-craft materials and deducted units for richer columns. `ledger.donations` has record ID, quantity, recipient, void/duplicate flags. These are detached copies; UI edits must not imply saved changes.
4. Treat reconciliation warnings and unknown-material rows as review prompts. Do not use this informational snapshot as delivery preflight or a stock guarantee; existing action checks still apply.
5. Validate narrow/wide details, long names, large text, empty state, large histories, and pooled callback freshness after integration. No dedicated window was added because the existing item-details surface is the natural entry point and belongs to root.

## Validation

- Lua 5.1 simulated bank suites: **329 checks PASS**, including **21 new ledger checks**.
- Full suite: **3,055 checks PASS**, with `test_bot_self_update.py` blocked on disposable Git fixture creation under the sandbox; permission-enabled isolated rerun then passed all **34 updater checks**. Combined result: **3,089 checks passed across all suites** (not one uninterrupted full-suite pass). Guide catalog check PASS. GitHub checks must be queried at the current PR head.
- Test coverage: partial deliveries; approved vs pending/self-funded craft materials; repeated reagents; legacy open and inactive states; shortage clamping; retired holders; matching/mismatched tab totals; void/duplicate donations; detached results; deterministic rendering; actionable detail targets; no guild; invalid input; no state mutation or outbound messages.
- Existing Python 3.12 venv had a missing base interpreter. Tests used the official Python 3.12.8 embeddable runtime in `%TEMP%/epu-bank-ledger-python312` with the existing isolated test dependencies. No installed addon/helper runtime changed.
- Live WoW, actual stock/permissions/mail, final UI workflow and guild pilot: **NOT RUN**. B06 is not complete as an end-user workflow until root integrates the hooks and records live checks.


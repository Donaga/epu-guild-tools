# Full roadmap implementation status

Updated 2026-12-10 during the user-authorized continuous parallel build. This ledger covers all 60 items so independent chats do not silently duplicate or forget work. Root owns the shared UI and integration; each builder owns an isolated branch/worktree.

**Nothing in this roadmap batch has shipped. Stable remains 0.43.3.** Candidate means code exists with the stated tests; it does not mean live-client acceptance or rollout. Building means active or assigned implementation, not a completion claim. Partial candidates explicitly retain missing acceptance work. Planned items remain unbuilt. Follow the source/proof details in build-progress-2026-12.md and each build-lane/contract document; query exact GitHub heads before promotion.

No stable merge/release/deployment until recorded live gates. External integrations also need current API/license/source verification where applicable. Missing host/client access is an explicit acceptance limitation, not a simulated pass. No automatic reloads, live destructive tests or unsolicited Discord sends.

| ID | Item | State | Candidate / owner | Remaining work or gate |
|---|---|---|---|---|
| A01 | Confirm destructive history clearing | Candidate | #117 | Live disposable-history check |
| A02 | Refine and explain recipe eligibility | Candidate | #117 | Live real-item/localization check |
| A03 | Generalize toolbar wrapping | Candidate | #117 | Live narrow/large-font layout |
| A04 | Remember character/page filter choices | Candidate | #124 | Live reload/two-character filters |
| A05 | Consolidate and explain notifications | Building | notification builder | Routing/dedup integration and tests |
| A06 | Profile refresh cost and redraw changed sections | Planned | roadmap | Prerequisite contracts and implementation |
| A07 | Readable text and color-independent status | Planned | roadmap | Prerequisite contracts and implementation |
| A08 | Full-name, locale and time-zone regression coverage | Candidate | #126 | Live localized profession scan |
| A09 | Personal favorite tools | Building | favorites builder | Final full suite and focused PR |
| A10 | Personal task dashboard | Planned | roadmap | Prerequisite contracts and implementation |
| A11 | Share safe settings profiles | Planned | roadmap | Prerequisite contracts and implementation |
| A12 | Contextual walkthroughs | Planned | roadmap | Prerequisite contracts and implementation |
| B01 | Final combined delivery preview | Candidate | #117 | Live unsent-mail draft validation |
| B02 | Advisory delivery claims between officers | Waiting | B01 | Recorded B01 client gate before cross-client claims |
| B03 | Stock freshness at Request/Approve/Fill | Candidate | #117 | Live open-bank versus bank-alt evidence |
| B04 | Visible fulfilment queue and recovery | Waiting | B01/B02 | Delivery claim prerequisite |
| B05 | Explain excluded recipes and categories | Building | recipe review builder | Root UI wiring then regressions |
| B06 | Explain donation and reservation arithmetic | Building | bank-ledger chat | Root item-ledger UI wiring |
| B07 | Recheck vault permissions and tab changes | Building | vault-permissions chat | Focused PR/checks and live vault gates |
| B08 | Handle item variants and output ambiguity | Planned | roadmap | Prerequisite contracts and implementation |
| B09 | Optional Syndicator inventory adapter | Planned | roadmap | Prerequisite contracts and implementation |
| B10 | Reusable guild kit builder | Planned | roadmap | Prerequisite contracts and implementation |
| B11 | Missing-recipe wishlists and verified sources | Planned | roadmap | Prerequisite contracts and implementation |
| B12 | Suggested restock targets | Planned | roadmap | Prerequisite contracts and implementation |
| C01 | Explicit WoW calendar-copy status | Candidate | #117 | Live native calendar |
| C02 | Organizer/viewer time-zone preview | Candidate | #124 | Live host timezone semantics/layout |
| C03 | Inline signup-source conflicts | Candidate | #124 | Live attendee snapshots |
| C04 | Calendar edit/cancellation difference review | Candidate | #124 | Live calendar-copy review |
| C05 | Clearer waitlist and role changes | Candidate | #133 | Exact CI and live role/card checks |
| C06 | Actionable personal event preparation | Building | bank-ledger chat follow-up | B06 evidence/navigation contract |
| C07 | Relevant reminders with event snooze | Planned | roadmap | Prerequisite contracts and implementation |
| C08 | Guide coverage and uncertainty labels | Building | guide-coverage chat | Focused PR/checks and live guide layout |
| C09 | Optional Questie/Attune readiness adapters | Planned | roadmap | Prerequisite contracts and implementation |
| C10 | Mentor/learner matching | Planned | roadmap | Prerequisite contracts and implementation |
| C11 | Event-time availability polls | Planned | roadmap | Prerequisite contracts and implementation |
| C12 | Casual-session planner | Planned | roadmap | Prerequisite contracts and implementation |
| D01 | Distinguish market demand from personal sales | Candidate | #118 | Live tooltip/layout |
| D02 | Evidence and freshness per metric | Candidate | #121 | Live market/source tooltip |
| D03 | Export/back up permanent gold summaries | Partial candidate | #122 | CSV export built; integrated recovery/live large copy checks remain |
| D04 | Historical navigation in gold graphs | Planned | roadmap | Prerequisite contracts and implementation |
| D05 | Profit sensitivity and spending scenarios | Building | #125 + profit-controls branch | Explicit controls final full suite and PR |
| D06 | Explain profitability recipe coverage | Planned | roadmap | Prerequisite contracts and implementation |
| D07 | Avoid inaccessible gathering locations | Building | gathering-controls chat | Focused PR/checks and live route gates |
| D08 | Use measured session yield and travel time | Building | gathering-controls follow-up | Measured-session evidence |
| D09 | Optional personal-sale evidence adapter | Planned | roadmap | Prerequisite contracts and implementation |
| D10 | Gathering data and route interoperability | Planned | roadmap | Prerequisite contracts and implementation |
| D11 | Optional training-cost planner | Planned | roadmap | Prerequisite contracts and implementation |
| D12 | Guild supply contracts | Planned | roadmap | Prerequisite contracts and implementation |
| E01 | Actionable helper update failures | Candidate | #117 | Host packaged-executable checks |
| E02 | End-to-end sync progress | Partial candidate | #119 | Recorded-stage view built; full in-game/fleet timeline incomplete |
| E03 | Versioned saved-data backups and restore rehearsal | Candidate | #120/#132 | Private backup/rehearsal UI built; host/client recovery gates |
| E04 | Reload advice tied to pending work | Planned | roadmap | Prerequisite contracts and implementation |
| E05 | Versioned optional-addon capability contracts | Candidate | #123 | All optional consumers wired; live addon capability checks |
| E06 | Recorded live-client smoke-test checklist | Partial candidate | live-client-smoke-tests.md | Checklist prepared; actual client executions NOT RUN |
| E07 | Concurrent/delayed multi-helper delivery tests | Building | multi-helper-tests chat | Focused deterministic fixture PR and provider live gates |
| E08 | Current support and release instructions | Planned | roadmap | Prerequisite contracts and implementation |
| E09 | Organizer helper-fleet overview | Building | multi-helper-tests follow-up | Existing opt-in evidence only; unsupported metrics unknown |
| E10 | Volunteer connection setup wizard | Planned | roadmap | Prerequisite contracts and implementation |
| E11 | Opt-in pilot release channel | Planned | roadmap | Prerequisite contracts and implementation |
| E12 | Evaluate an always-on bot host | Planned | roadmap | Prerequisite contracts and implementation |

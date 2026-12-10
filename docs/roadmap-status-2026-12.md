# Full roadmap implementation status

Updated 2026-12-10 during the user-authorized continuous parallel build. This ledger covers all 60 items so independent chats do not silently duplicate or forget work. Root owns integration and the launcher. Shared UI font/contrast follow-up is explicitly delegated to the readability chat; each builder owns an isolated branch/worktree.

**Nothing in this roadmap batch has shipped. Stable remains 0.43.3.** Candidate means code exists with the stated tests; it does not mean live-client acceptance or rollout. Building means active or assigned implementation, not a completion claim. Partial candidates explicitly retain missing acceptance work. Planned items remain unbuilt. Follow the source/proof details in build-progress-2026-12.md and each build-lane/contract document; query exact GitHub heads before promotion.

No stable merge/release/deployment until recorded live gates. External integrations also need current API/license/source verification where applicable. Missing host/client access is an explicit acceptance limitation, not a simulated pass. No automatic reloads, live destructive tests or unsolicited Discord sends.

| ID | Item | State | Candidate / owner | Remaining work or gate |
|---|---|---|---|---|
| A01 | Confirm destructive history clearing | Candidate | #117 | Live disposable-history check |
| A02 | Refine and explain recipe eligibility | Candidate | #117 | Live real-item/localization check |
| A03 | Generalize toolbar wrapping | Candidate | #117 | Live narrow/large-font layout |
| A04 | Remember character/page filter choices | Candidate | #124 | Live reload/two-character filters |
| A05 | Consolidate and explain notifications | Candidate | #140 | Live routing/dedup/quiet-hour checks |
| A06 | Profile refresh cost and redraw changed sections | Candidate | #142 | Measured bank refresh optimization; live frame-time gates |
| A07 | Readable text and color-independent status | Partial candidate | #150/#164; readability chat follow-up | Actual main/gold integration built; composed font-count test under investigation; scoped contrast audit active; live glyph/layout gates |
| A08 | Full-name, locale and time-zone regression coverage | Candidate | #126 | Live localized profession scan |
| A09 | Personal favorite tools | Candidate | #135 | Actual favorites built; live character layout |
| A10 | Personal task dashboard | Candidate | #154 | Actual Today dashboard built; live relevance/navigation |
| A11 | Share safe settings profiles | Candidate | #143 | Reviewed private settings profile import; live character isolation |
| A12 | Contextual walkthroughs | Candidate | #161/#167 | Addon and helper walkthroughs built; live layout/packaged helper |
| B01 | Final combined delivery preview | Candidate | #117 | Live unsent-mail draft validation |
| B02 | Advisory delivery claims between officers | Candidate | #158; protocol review follow-up | Advisory claims built; cross-guild/replay fix active; two-client gates |
| B03 | Stock freshness at Request/Approve/Fill | Candidate | #117 | Live open-bank versus bank-alt evidence |
| B04 | Visible fulfilment queue and recovery | Candidate | #165 | Actual recipient queue/recovery built; native mail/failure gates |
| B05 | Explain excluded recipes and categories | Candidate | #137/#147 | Actual exclusion controls built; live unknown item metadata |
| B06 | Explain donation and reservation arithmetic | Candidate | #129/#149 | Actual item ledger built; live reconciled totals |
| B07 | Recheck vault permissions and tab changes | Candidate | #131 | Vault permission rechecks built; native tab/access gates |
| B08 | Handle item variants and output ambiguity | Candidate | #148 | Variant ambiguity warnings built; real variant/mail gates |
| B09 | Optional Syndicator inventory adapter | Candidate | #174 | Verified optional personal inventory review; snapshot age stays unknown; live addon gates |
| B10 | Reusable guild kit builder | Building | Native kit builder | Reviewed pending batch creation and independent tracking controls/tests active |
| B11 | Missing-recipe wishlists and verified sources | Candidate | #170 | Private wishlist and guarded native source review; historical completion still unavailable |
| B12 | Suggested restock targets | Building | Bank safety chat | Officer-editable evidence-based restock proposals; B10 optional consumer to complete |
| C01 | Explicit WoW calendar-copy status | Candidate | #117 | Live native calendar |
| C02 | Organizer/viewer time-zone preview | Candidate | #124 | Live host timezone semantics/layout |
| C03 | Inline signup-source conflicts | Candidate | #124 | Live attendee snapshots |
| C04 | Calendar edit/cancellation difference review | Candidate | #124 | Live calendar-copy review |
| C05 | Clearer waitlist and role changes | Candidate | #133 | Role/waitlist/card parity built; live role/card gates |
| C06 | Actionable personal event preparation | Candidate | #138/#149 | Actual personal preparation evidence/navigation built; native data gates |
| C07 | Relevant reminders with event snooze | Candidate | #152 | Actual event snooze/relevant reminders built; real clock/presentation gates |
| C08 | Guide coverage and uncertainty labels | Candidate | #130 | Coverage/uncertainty labels built; catalog unchanged; live guide layout |
| C09 | Optional Questie/Attune readiness adapters | Blocked runtime adapter | #141 research | No verified historical Questie/Attune completion API and Forever ID mapping; no guessed adapter |
| C10 | Mentor/learner matching | Candidate | #173; protocol review follow-up | Explicit mentor consent built; equal-revision withdrawal/fork review active; live transport gates |
| C11 | Event-time availability polls | Candidate | #153/#162 | Explicit availability poll and canonical activity built; mixed old clients strip proof: rollout gate |
| C12 | Casual-session planner | Candidate | #175 | Actual private session planner built; live destination/relevance gates |
| D01 | Distinguish market demand from personal sales | Candidate | #118 | Live tooltip/layout |
| D02 | Evidence and freshness per metric | Candidate | #121 | Live market/source tooltip |
| D03 | Export/back up permanent gold summaries | Candidate | #122 plus #132 recovery | CSV summaries and private whole-saved-data backup/rehearsal built; live large copy/recovery gates |
| D04 | Historical navigation in gold graphs | Candidate | #151/#164 | Actual coarse-history navigation built; live chart/hover gates |
| D05 | Profit sensitivity and spending scenarios | Candidate | #125/#139 | Actual explicit scenario controls built; live market/ingredient metadata |
| D06 | Explain profitability recipe coverage | Candidate | #144 | Recipe coverage/unknown scan explanations built; live profession gates |
| D07 | Avoid inaccessible gathering locations | Candidate | #128 | Actual skip/avoid/rejoin controls built; live route/zone gates |
| D08 | Use measured session yield and travel time | Candidate | #136 | Opt-in observed session yield/travel built; no guaranteed profit; live observation gates |
| D09 | Optional personal-sale evidence adapter | Candidate | #159/#163/#168 | Verified optional explicit personal sales comparison built; live Journalator/source gates |
| D10 | Gathering data and route interoperability | Partial candidate | #145; route chat follow-up | Provenance built; verified Routes exchange contract still unavailable; reviewed EPU route exchange active |
| D11 | Optional training-cost planner | Candidate | #166 | Observed trainer quotes/verified optional estimate planner built; live training API gates |
| D12 | Guild supply contracts | Building | Activity chat follow-up | Opt-in quantity/deadline contract model after B12 evidence contract; actual verified-delivery consumer required |
| E01 | Actionable helper update failures | Candidate | #117 | Host packaged-executable checks |
| E02 | End-to-end sync progress | Partial candidate | #119/#176; #178 follow-up | Local outcomes built; signed per-action observation receipt and private timeline active; no physical-completion inference |
| E03 | Versioned saved-data backups and restore rehearsal | Candidate | #120/#132 | Private backup/rehearsal UI built; host/client recovery gates |
| E04 | Reload advice tied to pending work | Candidate | #160 | Recorded pending-work advice built; manual save/reload only; live prompt gate |
| E05 | Versioned optional-addon capability contracts | Candidate | #123 | All optional consumers wired; live addon capability checks |
| E06 | Recorded live-client smoke-test checklist | Partial candidate | live-client-smoke-tests.md | Checklist prepared; actual client executions NOT RUN |
| E07 | Concurrent/delayed multi-helper delivery tests | Candidate | #127 | Delayed/concurrent fixture tests built; actual provider roundtrip gates |
| E08 | Current support and release instructions | Candidate | #157 | Current support/release documentation built; final package link verification |
| E09 | Organizer helper-fleet overview | Partial candidate | #134; helper chat follow-up | Opt-in probe/receipt evidence built; practical organizer CLI/report active; unobserved health unknown |
| E10 | Volunteer connection setup wizard | Candidate | #146 | Preview/confirm connection wizard built; private live operation gates |
| E11 | Opt-in pilot release channel | Candidate | #156/#171/#172 | Opt-in update and guarded retained-artifact promotion source built; workflow/package/E06 live gates NOT RUN |
| E12 | Evaluate an always-on bot host | Candidate | #169 | Current hosting/failover evaluation complete; no hosting purchased or deployed |

Latest composed source `1684147aa5422d10bbb43e4106a49dfbf8db5895`: 5,044 checks passed, with one additional readability bounded-font-count assertion failing. This is **not a full passing run**. The separate 31-check actual launcher callback run passes after that source. Prior fully passing composition `620dcbc9309dea2b50db1bade5ddf6915f19406e`: 4,463 checks in 79 seconds. Root is resolving the composed failure before any candidate promotion. Individual green PRs do not substitute for combined regressions.

# Full roadmap implementation status

Updated 2026-12-10 during the user-authorized continuous parallel build. This ledger covers all 60 items so independent chats do not silently duplicate or forget work. Root owns integration and the launcher. Five user-authorized app chats and isolated native worktrees supplied source candidates and independent consumer/release reviews.

**Stable remains 0.43.3. Opt-in pilots 0.44.0, 0.45.0 and 0.45.1 have been published; the 0.46.0 quest-evidence source candidate is unreleased.** Candidate means code exists with the stated tests; it does not mean live-client acceptance or rollout. Building means active or assigned implementation, not a completion claim. Partial candidates explicitly retain missing acceptance work. Planned items remain unbuilt. Follow the source/proof details in build-progress-2026-12.md and each build-lane/contract document; query exact GitHub heads before promotion.

No stable merge, release promotion or guild-wide deployment until recorded live gates. External integrations also need current API/license/source verification where applicable. Missing host/client access is an explicit acceptance limitation, not a simulated pass. No automatic reloads, live destructive tests or unsolicited Discord sends.

| ID | Item | State | Candidate / owner | Remaining work or gate |
|---|---|---|---|---|
| A01 | Confirm destructive history clearing | Candidate | #117 | Live disposable-history check |
| A02 | Refine and explain recipe eligibility | Candidate | #117 | Live real-item/localization check |
| A03 | Generalize toolbar wrapping | Candidate | #117 | Live narrow/large-font layout |
| A04 | Remember character/page filter choices | Candidate | #124 | Live reload/two-character filters |
| A05 | Consolidate and explain notifications | Candidate | #140 | Live routing/dedup/quiet-hour checks |
| A06 | Profile refresh cost and redraw changed sections | Candidate | #142 | Measured bank refresh optimization; live frame-time gates |
| A07 | Readable text and color-independent status | Candidate | #150/#164/#188 | Actual main/gold text, scoped contrast and textual statuses built; live visual/glyph/layout gates |
| A08 | Full-name, locale and time-zone regression coverage | Candidate | #126 | Live localized profession scan |
| A09 | Personal favorite tools | Candidate | #135 | Actual favorites built; live character layout |
| A10 | Personal task dashboard | Candidate | #154 | Actual Today dashboard built; live relevance/navigation |
| A11 | Share safe settings profiles | Candidate | #143 | Reviewed private settings profile import; live character isolation |
| A12 | Contextual walkthroughs | Candidate | #161/#167 | Addon and helper walkthroughs built; live layout/packaged helper |
| B01 | Final combined delivery preview | Candidate | #117 | Live unsent-mail draft validation |
| B02 | Advisory delivery claims between officers | Candidate | #158/#181 | Advisory claims built; cross-guild/replay guards integrated; two-client gates |
| B03 | Stock freshness at Request/Approve/Fill | Candidate | #117 | Live open-bank versus bank-alt evidence |
| B04 | Visible fulfilment queue and recovery | Candidate | #165 | Actual recipient queue/recovery built; native mail/failure gates |
| B05 | Explain excluded recipes and categories | Candidate | #137/#147 | Actual exclusion controls built; live unknown item metadata |
| B06 | Explain donation and reservation arithmetic | Candidate | #129/#149/#203 | Paired crafter/output material ledger and explicit unknown demand built; live reconciled totals |
| B07 | Recheck vault permissions and tab changes | Candidate | #131 | Vault permission rechecks built; native tab/access gates |
| B08 | Handle item variants and output ambiguity | Candidate | #148 | Variant ambiguity warnings built; real variant/mail gates |
| B09 | Optional Syndicator inventory adapter | Candidate | #174 | Verified optional personal inventory review; snapshot age stays unknown; live addon gates |
| B10 | Reusable guild kit builder | Candidate | #184/#194/#203 | Partial-mail/original-child cycle guards and paired output-to-craft material calculation integrated; native mail gates |
| B11 | Missing-recipe wishlists and verified sources | Candidate | #170 | Private wishlist and guarded native source review; historical completion still unavailable |
| B12 | Suggested restock targets | Candidate | #185/#194/#203/#205 | Kit/in-transit and partial known-demand labels integrated; actual consumption unknown; live restock gates |
| C01 | Explicit WoW calendar-copy status | Candidate | #117 | Live native calendar |
| C02 | Organizer/viewer time-zone preview | Candidate | #124 | Live host timezone semantics/layout |
| C03 | Inline signup-source conflicts | Candidate | #124 | Live attendee snapshots |
| C04 | Calendar edit/cancellation difference review | Candidate | #124 | Live calendar-copy review |
| C05 | Clearer waitlist and role changes | Candidate | #133 | Role/waitlist/card parity built; live role/card gates |
| C06 | Actionable personal event preparation | Candidate | #138/#149 | Actual personal preparation evidence/navigation built; native data gates |
| C07 | Relevant reminders with event snooze | Candidate | #152 | Actual event snooze/relevant reminders built; real clock/presentation gates |
| C08 | Guide coverage and uncertainty labels | Candidate | #130 | Coverage/uncertainty labels built; catalog unchanged; live guide layout |
| C09 | Optional Questie/Attune readiness adapters | Partial source candidate; live NOT RUN | 0.46.0 quest evidence | Native completion/session Questie evidence and explicit current-character Attune 16001-51 snapshot; automatic readiness and Forever chain mappings remain excluded |
| C10 | Mentor/learner matching | Candidate | #173/#181/#183 | Consent/replay/character-context guards built; live transport/contact gates |
| C11 | Event-time availability polls | Candidate | #153/#162 | Explicit availability poll and canonical activity built; mixed old clients strip proof: rollout gate |
| C12 | Casual-session planner | Candidate | #175/#183 | Private session planner/relevance and actual event-preparation routing built; live destination gates |
| D01 | Distinguish market demand from personal sales | Candidate | #118 | Live tooltip/layout |
| D02 | Evidence and freshness per metric | Candidate | #121 | Live market/source tooltip |
| D03 | Export/back up permanent gold summaries | Candidate | #122 plus #132 recovery | CSV summaries and private whole-saved-data backup/rehearsal built; live large copy/recovery gates |
| D04 | Historical navigation in gold graphs | Candidate | #151/#164 | Actual coarse-history navigation built; live chart/hover gates |
| D05 | Profit sensitivity and spending scenarios | Candidate | #125/#139 | Actual explicit scenario controls built; live market/ingredient metadata |
| D06 | Explain profitability recipe coverage | Candidate | #144 | Recipe coverage/unknown scan explanations built; live profession gates |
| D07 | Avoid inaccessible gathering locations | Candidate | #128 | Actual skip/avoid/rejoin controls built; live route/zone gates |
| D08 | Use measured session yield and travel time | Candidate | #136 | Opt-in observed session yield/travel built; no guaranteed profit; live observation gates |
| D09 | Optional personal-sale evidence adapter | Candidate | #159/#163/#168 | Verified optional explicit personal sales comparison built; live Journalator/source gates |
| D10 | Gathering data and route interoperability | Partial candidate | #145/#180/#186/#192 | EPU-owned export/review/save/explicit route start built; third-party Routes/avoid-exchange contract unsupported |
| D11 | Optional training-cost planner | Candidate | #166 | Observed trainer quotes/verified optional estimate planner built; live training API gates |
| D12 | Guild supply contracts | Candidate | #196/#201 | Contracts, reviewed donation evidence, bounded repair and reason-specific unknown-demand controls integrated; two-client/live donation gates |
| E01 | Actionable helper update failures | Candidate | #117 | Host packaged-executable checks |
| E02 | End-to-end sync progress | Candidate | #119/#176/#178/#190 | Local outcomes, signed observation receipts and private loaded timeline built; real provider/game end-to-end gates |
| E03 | Versioned saved-data backups and restore rehearsal | Candidate | #120/#132 | Private backup/rehearsal UI built; host/client recovery gates |
| E04 | Reload advice tied to pending work | Candidate | #160 | Recorded pending-work advice built; manual save/reload only; live prompt gate |
| E05 | Versioned optional-addon capability contracts | Candidate | #123 | All optional consumers wired; live addon capability checks |
| E06 | Recorded live-client smoke-test checklist | Partial candidate | live-client-smoke-tests.md | Checklist prepared; actual client executions NOT RUN |
| E07 | Concurrent/delayed multi-helper delivery tests | Candidate | #127 | Delayed/concurrent fixture tests built; actual provider roundtrip gates |
| E08 | Current support and release instructions | Candidate | #157 | Current support/release documentation built; final package link verification |
| E09 | Organizer helper-fleet overview | Candidate | #134/#197 | Signed opt-in observations/withdrawal and organizer CLI integrated; actual provider/host evidence gates |
| E10 | Volunteer connection setup wizard | Candidate | #146 | Preview/confirm connection wizard built; private live operation gates |
| E11 | Opt-in pilot release channel | Candidate | #171/#172/#189/#191/#193 | Exact-artifact/profile/allowlist tooling and malformed release API guards integrated; live dispatch NOT RUN |
| E12 | Evaluate an always-on bot host | Candidate | #169 | Current hosting/failover evaluation complete; no hosting purchased or deployed |

Latest verified combined source: `04a0fc2a3b656d6cfbed15b5dee5f90a9fd88b4f`, **6,187 checks passed in 111 seconds**, with all six exact-head parent PR155 GitHub checks SUCCESS. Generated guide catalog matches; diff checks pass. Addon, bot, updater and helper-source audit archives passed their package checks. See [final build report](roadmap-build-report-2026-12-10.md) for artifact hashes and exact limits. This is automated/fixture/source evidence; no stable release, installation or live acceptance occurred. Earlier failures and corrections remain in build-lane-integration.md.

## Source completion versus release acceptance

Of the 60 roadmap entries, **57 have source candidates**. D10 has the implemented EPU-owned route exchange/navigation scope, with its external Routes adapter blocked by an unverified contract. E06 has prepared tooling/checklists but actual live execution remains NOT RUN. C09 now adds a narrower read-only quest evidence source candidate in 0.46.0; automatic readiness and authoritative Forever chain mappings remain excluded. The original 57 source candidates therefore remain distinct from this partial C09 implementation. This is not a claim that 60 items are production-ready.

All feasible scoped source work is composed, including bounded interactive queue priority, and final combined automated verification/source-audit packaging passed. Remaining work is the explicitly blocked external adapter contracts and actual live acceptance. No source test or inaccessible third-party page can substitute for native client/provider/host acceptance.

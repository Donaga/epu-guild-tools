# Roadmap status — current release and remaining work

Updated **December 12, 2026**. Current stable: **[0.47.2](https://github.com/Donaga/epu-guild-tools/releases/tag/v0.47.2)**. The tested implementation stack was merged through [PR214](https://github.com/Donaga/epu-guild-tools/pull/214) at `ad3d0dca03aa30c802553800e1cae1f31b914d25`; retained release packages are from `3ca94a4a119710029687b0bbc4d222e4c880b4fc`.

## Read these statuses correctly

- **Released** means the scoped code or documentation is included in 0.47.2. It does not mean every manual scenario passed.
- **Partial** names the implemented scope and the part intentionally not implemented.
- **Observed / reported** describes only the recorded subcase. Broad user confirmation is not converted into 68 individual passes.
- **Pending live** requires a real client, provider, peer, locale or controlled fixture. Offline simulations remain automated evidence.
- **Follow-up candidate** is work after 0.47.2; it is not installed or included in the retained release ZIP.

All **60 entries** remain listed below. The originally scoped work for 57 entries exists as released code or a completed research/documentation deliverable. C09 and D10 have explicitly partial product scopes; E06 has test tooling and partial actual execution, with acceptance still incomplete. None of those three is silently called fully complete.

## Confirmed release and recent corrections

- 0.47.2 is stable on GitHub. Promotion workflow [48795471439](https://github.com/Donaga/epu-guild-tools/actions/runs/48795471439) accepted the same addon ZIP for CurseForge, file `10216660`. On December 12 the live public file page was verified as **EPU Guild Tools 0.47.2**, `EPUGuild-0.47.2.zip`, file `10216660`, Release / Forever / 1.60.1, with Download and Install Via App controls. The project is marked Unlisted, so share its direct link rather than assuming search discovery.
- Runtime candidate: **6,586 automated checks**; final promotion source: **6,616 checks** and all six exact-head hosted checks passed. Six official release assets and their source/checksums stayed unchanged.
- Recent shipped changes include camping coverage for 26 blueprints, dungeon/boss names and skill corrections; Attune duplicate-step handling; readable gold charts; private XP and reputation histories.
- Real helper 0.47.2 startup and managed launcher/window passed after earlier Avast terminations, with protection settings unchanged. This does not establish a formal Avast verdict on every PC.
- Owner-reported reputation gain/reload persistence, XP source/period observations, and Attune screenshots are preserved as partial evidence.
- Stable publication used an explicit **one-time owner exception**, not fabricated acceptance: [approval](release-evidence/v0.47.2-approval.md), [immutable release evidence](release-evidence/v0.47.2.json). Future requirements remain unchanged.

## What to finish next, in priority order

1. **P1 / T06 — volunteer sync roundtrip.** Fresh bot output is present, but the read-only fleet report does not prove incoming helper uploads, game imports or matching probe replies. Use the signed cloud test, then a consented game save and bot receipt.
2. **P1 / T03 — unsent mail.** Verify exact requested quantities, combined item drafts, the selected alt, postage and safe return/reopen. Never Send for the test.
3. **P1 / T04–T05 — paired officer/calendar behavior.** Use consenting upgraded peers and approved disposable records; compare competing claims, roles, timezone views, signup sources and cancellation differences.
4. **P2 / T01, T02, T07, T08 — remaining single-player checks.** Fonts/locales, filter persistence, real item/profession sources, safe routes, profiler evidence and offline recovery.
5. **P2 / external contracts.** Rechecked December 12: Routes v1.9.1 / Import-Export v1.0.15 and Questie 12.19.1 have not supplied the missing contracts. Details and reopening criteria: [current follow-up](roadmap-follow-up-2026-12-12.md). No guessed provider writes or bundled third-party databases.
6. **P3 / hosting decision.** E12 is an evaluation, not a hosted deployment. No subscription or new host is authorized or required by this roadmap.

User chose **prepare the live steps, not test now**. The [checkoff sessions](remaining-live-checks-0472.md) give concrete steps, expected results, stop conditions and evidence to record.

## Five-area ledger

Every row links to a session in the test plan. The last column keeps the remaining verification boundary, even for shipped work.

| ID | Item | Implementation | Recorded evidence | Next work |
|---|---|---|---|---|
| A01 | Confirm destructive history clearing | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T07: Live disposable-history check |
| A02 | Refine and explain recipe eligibility | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T01: Live real-item/localization check |
| A03 | Generalize toolbar wrapping | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T01: Live narrow/large-font layout |
| A04 | Remember character/page filter choices | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T01: Live reload/two-character filters |
| A05 | Consolidate and explain notifications | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T05: Live routing/dedup/quiet-hour checks |
| A06 | Profile refresh cost and redraw changed sections | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T08: Measured bank refresh optimization; live frame-time gates |
| A07 | Readable text and color-independent status | Released in 0.47.2 | Normal-scale gold chart and legend interaction observed; larger fonts/locales still pending. | T01: Actual main/gold text, scoped contrast and textual statuses built; live visual/glyph/layout gates |
| A08 | Full-name, locale and time-zone regression coverage | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T01: Live localized profession scan |
| A09 | Personal favorite tools | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T01: Actual favorites built; live character layout |
| A10 | Personal task dashboard | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T01: Actual Today dashboard built; live relevance/navigation |
| A11 | Share safe settings profiles | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T01: Reviewed private settings profile import; live character isolation |
| A12 | Contextual walkthroughs | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T01: Addon and helper walkthroughs built; live layout/packaged helper |
| B01 | Final combined delivery preview | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T03: Live unsent-mail draft validation |
| B02 | Advisory delivery claims between officers | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T04: Advisory claims built; cross-guild/replay guards integrated; two-client gates |
| B03 | Stock freshness at Request/Approve/Fill | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T02: Live open-bank versus bank-alt evidence |
| B04 | Visible fulfilment queue and recovery | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T03: Actual recipient queue/recovery built; native mail/failure gates |
| B05 | Explain excluded recipes and categories | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T01: Actual exclusion controls built; live unknown item metadata |
| B06 | Explain donation and reservation arithmetic | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T02: Paired crafter/output material ledger and explicit unknown demand built; live reconciled totals |
| B07 | Recheck vault permissions and tab changes | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T08: Vault permission rechecks built; native tab/access gates |
| B08 | Handle item variants and output ambiguity | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T03: Variant ambiguity warnings built; real variant/mail gates |
| B09 | Optional Syndicator inventory adapter | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T02: Verified optional personal inventory review; snapshot age stays unknown; live addon gates |
| B10 | Reusable guild kit builder | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T03: Partial-mail/original-child cycle guards and paired output-to-craft material calculation integrated; native mail gates |
| B11 | Missing-recipe wishlists and verified sources | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T02: Private wishlist and guarded native source review; historical completion still unavailable |
| B12 | Suggested restock targets | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T02: Kit/in-transit and partial known-demand labels integrated; actual consumption unknown; live restock gates |
| C01 | Explicit WoW calendar-copy status | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T05: Live native calendar |
| C02 | Organizer/viewer time-zone preview | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T05: Live host timezone semantics/layout |
| C03 | Inline signup-source conflicts | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T05: Live attendee snapshots |
| C04 | Calendar edit/cancellation difference review | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T05: Live calendar-copy review |
| C05 | Clearer waitlist and role changes | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T04: Role/waitlist/card parity built; live role/card gates |
| C06 | Actionable personal event preparation | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T05: Actual personal preparation evidence/navigation built; native data gates |
| C07 | Relevant reminders with event snooze | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T05: Actual event snooze/relevant reminders built; real clock/presentation gates |
| C08 | Guide coverage and uncertainty labels | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T01: Coverage/uncertainty labels built; catalog unchanged; live guide layout |
| C09 | Optional Questie/Attune readiness adapters | Partial: read-only quest/Attune evidence released; automatic readiness/mappings not implemented | Questie callback rows observed; Attune 16001-51 progress displayed after duplicate-key fix; automatic readiness is excluded. | T01: Finish read-only evidence cases; external automatic readiness stays excluded until verified Forever mappings exist. |
| C10 | Mentor/learner matching | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T04: Consent/replay/character-context guards built; live transport/contact gates |
| C11 | Event-time availability polls | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T04: Explicit availability poll and canonical activity built; mixed old clients strip proof: rollout gate |
| C12 | Casual-session planner | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T01: Private session planner/relevance and actual event-preparation routing built; live destination gates |
| D01 | Distinguish market demand from personal sales | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T02: Live tooltip/layout |
| D02 | Evidence and freshness per metric | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T02: Live market/source tooltip |
| D03 | Export/back up permanent gold summaries | Released in 0.47.2 | Six offline saved-data copies were snapshotted, verified and rehearsed; no active saves were restored. | T07: CSV summaries and private whole-saved-data backup/rehearsal built; live large copy/recovery gates |
| D04 | Historical navigation in gold graphs | Released in 0.47.2 | Gold/XP period navigation, source totals and retained click details observed; full archive-boundary coverage pending. | T07: Actual coarse-history navigation built; live chart/hover gates |
| D05 | Profit sensitivity and spending scenarios | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T02: Actual explicit scenario controls built; live market/ingredient metadata |
| D06 | Explain profitability recipe coverage | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T02: Recipe coverage/unknown scan explanations built; live profession gates |
| D07 | Avoid inaccessible gathering locations | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T08: Actual skip/avoid/rejoin controls built; live route/zone gates |
| D08 | Use measured session yield and travel time | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T08: Opt-in observed session yield/travel built; no guaranteed profit; live observation gates |
| D09 | Optional personal-sale evidence adapter | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T08: Verified optional explicit personal sales comparison built; live Journalator/source gates |
| D10 | Gathering data and route interoperability | Partial: EPU-owned route exchange/navigation released; external Routes adapter not implemented | Automated/source coverage exists; full per-case live acceptance not recorded. | T08: Live EPU-route cases; reopen external integration only with verified exchange/lifecycle/avoid semantics and compatible release. |
| D11 | Optional training-cost planner | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T02: Observed trainer quotes/verified optional estimate planner built; live training API gates |
| D12 | Guild supply contracts | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T04: Contracts, reviewed donation evidence, bounded repair and reason-specific unknown-demand controls integrated; two-client/live donation gates |
| E01 | Actionable helper update failures | Released in 0.47.2 | Official 0.47.2 health check and real managed launcher/window passed with Avast unchanged; formal verdict remains unknown. | T06: Host packaged-executable checks |
| E02 | End-to-end sync progress | Released in 0.47.2 | Read-only organizer report on Dec 12: 3 enabled connections have fresh signed outbound feeds; no verified upload/probe reply in this report. | T06: Local outcomes, signed observation receipts and private loaded timeline built; real provider/game end-to-end gates |
| E03 | Versioned saved-data backups and restore rehearsal | Released in 0.47.2 | Offline backup/verification/rehearsal passed on 6 copies; active restore and large-save cases not claimed. | T07: Private backup/rehearsal UI built; host/client recovery gates |
| E04 | Reload advice tied to pending work | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T06: Recorded pending-work advice built; manual save/reload only; live prompt gate |
| E05 | Versioned optional-addon capability contracts | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T02: All optional consumers wired; live addon capability checks |
| E06 | Recorded live-client smoke-test checklist | Checklists/tooling implemented; actual acceptance partly executed | Some real checks and owner reports exist; full 68-case acceptance is incomplete, not wholly untested. | All sessions: Collect explicit results from the sessions; keep missing scenarios NOT RUN. |
| E07 | Concurrent/delayed multi-helper delivery tests | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T06: Delayed/concurrent fixture tests built; actual provider roundtrip gates |
| E08 | Current support and release instructions | Released in 0.47.2 | Current docs reconciled and public CurseForge file/version/download controls verified; clean volunteer walkthrough pending. | T07: Current support/release documentation built; final package link verification |
| E09 | Organizer helper-fleet overview | Released in 0.47.2 | Redacted read-only fleet CLI runs; helper versions/online/game imports remain UNKNOWN for the 3 observed connections. | T06: Signed opt-in observations/withdrawal and organizer CLI integrated; actual provider/host evidence gates |
| E10 | Volunteer connection setup wizard | Released in 0.47.2 | Automated/source coverage exists; full per-case live acceptance not recorded. | T06: Preview/confirm connection wizard built; private live operation gates |
| E11 | Opt-in pilot release channel | Released in 0.47.2 | Real pilot packaging and stable promotion succeeded with all 6 retained assets unchanged; opt-in/rollback peer cases pending. | T06: Real release dispatch/identity checks done; retain remaining helper opt-in/rollback checks. |
| E12 | Evaluate an always-on bot host | Evaluation documented; hosting not deployed | Hosting evaluation exists; no always-on service was purchased or deployed. | Owner hosting decision: Current hosting/failover evaluation complete; no hosting purchased or deployed |

## Post-release candidate work

- **A07/C09 readability:** show common Attune caveats once per page while retaining every chain-specific unknown/ambiguous-count warning. This follow-up has focused automated UI checks; live layout is pending. It is not in the 0.47.2 package.
- **E08 docs:** correct stale asset versions and candidate-only wording in current support/quest/recovery instructions. Older reports remain historical rather than being rewritten as successful runs.

## Evidence preservation

The original committed ledger is archived byte-for-byte at [pre-0.47.2 ledger](archive/roadmap-status-before-0472.md), Git-blob SHA-256 `20f4e07fda599e5c1fbb7fcaa3a83b29fb1bc6e29b3a4162b8642adef86a11cd`. Its original Windows CRLF checkout hash was `c17185ec3a0917e021de691aca0074f3d23337538ae61fb473b087f297fa4e4b`, as retained in the archived profiles; the normalized text is identical. Published gate profiles and their old source SHA references are unchanged; their original ledger/matrix bytes remain in the retained source commit. The [matrix](live-client-roadmap-matrix.md) is a test definition/template, not a current results dashboard. The new ledger supersedes historical build-progress counts/status wording without turning unfinished checks green.

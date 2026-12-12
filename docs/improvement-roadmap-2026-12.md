# EPU Guild Tools: prioritized review and full build plan

> This is the original proposal, estimates and priority order. For what is shipped, partially implemented and still awaiting verification, use the [current status ledger](roadmap-status-2026-12.md) and [checkoff test sessions](remaining-live-checks-0472.md).


Prepared **2026-12-10**. Reviewed baseline: **0.43.3**, main commit `00a34c965bdc84e96671e377848f958903517415`.

Implementation started with user authorization on **2026-12-10**. See [current build progress and validation state](build-progress-2026-12.md); the item descriptions below remain a plan, not a claim of shipped completion.

## Scope and recommendation

**60 distinct items in five areas, 12 in each: 40 improvements to existing features and 20 additions.** Finish workflow reliability and explainability first, then add optional integrations. This document is a proposal; it does not authorize or claim implementation of the backlog.

Review covered current source, tests, companion/helper behavior, repository docs and the primary addon project pages linked below. No live WoW playtest or external-addon installation was performed. Observed means directly visible in source/docs; observed limitation/gap is a current behavior, not necessarily a defect; inspection risk needs reproduction; proposal is a product improvement; integration candidate needs API, license and Forever validation.

Existing stack-splitting safeguards, reagent-bag scanning, scroll clamping, recipe category/level/usability filters, minimap controls, notification presets, combined mail, confidence tags, graph periods and permanent daily summaries are baseline. Recommendations extend these instead of counting them again as missing features.

## Ratings, estimates and schedule

**Usefulness:** 5/5 = broad or high-impact benefit; 4/5 = frequent practical benefit; 3/5 = narrower benefit. **Priority:** P0 protects irreplaceable data; P1 covers ranks 2-12; P2 ranks 13-36; P3 ranks 37-60. I means improvement, including candidate fixes; N means new addition. All 60 items start as Proposed.

Base effort totals **148-254 engineering days**. One day means about six focused hours including item-level tests. Add **25%** for combined integration, documentation, live-client validation and staged release: **185-318 engineering days**. These are planning estimates, not claims about AI response speed or unattended throughput. Re-estimate after the first phase. External APIs, provider access and live testing can extend the schedule.

Timelines are relative to an agreed Week 1, not the document date. Ship small batches; this is too much work for one release. The first 2-4 completed and verified items can ship before a whole phase finishes.

| Team | Actual feature concurrency | Full-backlog elapsed estimate | Practical constraint |
|---|---:|---|---|
| One builder chat | 1 | 37-64 working weeks | Lowest coordination cost. |
| Two builders plus integration owner | 2 | 24-46 working weeks | Shared UI/schema work still serializes. |
| Three builders plus integration owner | 3 | 17-36 working weeks | Recommended routine maximum; combined testing/merging limits speed. |

These scenarios use effective speedups of 1.4-1.6x for two builders and 1.8-2.2x for three, not perfect linear scaling. The coordination owner is additional work, not a free fourth implementer. More chats can research/test fixtures concurrently, but cannot remove WoW API restrictions.

## Phased build-everything schedule

Each phase has 12 items. The conservative three-builder calendar below budgets the high estimate plus 25%, with only two effective builders to allow for UI contention and integration. All explicit dependencies are earlier in the ranked list; within a phase complete the prerequisite contract before starting its consumer.

| Phase | Focus | Priority ranks | Base effort | Three-builder target window | Parallel feature branches |
|---|---|---|---|---|---|
| F1 | Protect data and clarify existing workflows | 1-12 | 22-38 days | Weeks 1-5 | Up to 3; one shared-UI owner |
| F2 | Delivery and sync foundations | 13-24 | 27-48 days | Weeks 6-11 | Up to 3; one shared-UI owner |
| F3 | Workflow reliability and history tools | 25-36 | 25-44 days | Weeks 12-17 | Up to 3; one shared-UI owner |
| F4 | Optional integrations and member tools | 37-48 | 35-59 days | Weeks 18-25 | Up to 3; one shared-UI owner |
| F5 | Planning and operational resilience | 49-60 | 39-65 days | Weeks 26-34 | Up to 3; one shared-UI owner |

The conservative all-features phase plan spans **34 working weeks**. It is a cautious scenario inside the staffing ranges, not a deadline promise. Any scope cut should remove whole low-priority items rather than skip migration or live validation.

**First useful releases:** A01/E01 for data protection and actionable support; B01/B03 for delivery confidence; A02/A03/C01/C02 for UI/calendar clarity; E02/E03/E06 for sync transparency, recovery and live checks. Implement prerequisite pairs before expanding kits, forecasting or integrations.

## Detailed backlog: five areas

### A. Usability, accessibility and reliability

**12 items: eight improvements and four additions.** Main ownership: `UI.lua, WorkflowTools.lua, WidgetPool.lua, GoldTracker.lua`.

#### A01. Confirm destructive history clearing

**Rank 1/60 | P0 | Improvement | Usefulness 5/5**
**Effort:** 1-2 engineering days. **Target:** F1, weeks 1-5. **Depends on:** Baseline only.
**Basis:** Observed. **Reason / approach:** Clear History directly deletes all three history tiers. Preview the scope and require confirmation.
**Acceptance:** Cancel changes nothing; confirmation identifies transactions, hourly detail and permanent summaries.

#### A02. Refine and explain recipe eligibility

**Rank 5/60 | P1 | Improvement | Usefulness 5/5**
**Effort:** 2-4 engineering days. **Target:** F1, weeks 1-5. **Depends on:** Baseline only.
**Basis:** Inspection risk. **Reason / approach:** Usable now rejects any red non-title tooltip text. Check actual requirement lines and explain unknown/excluded items.
**Acceptance:** Tests separate real class/skill/level restrictions from unrelated red effects; unknown remains unknown.

#### A03. Generalize toolbar wrapping

**Rank 7/60 | P1 | Improvement | Usefulness 5/5**
**Effort:** 2-3 engineering days. **Target:** F1, weeks 1-5. **Depends on:** Baseline only.
**Basis:** Observed. **Reason / approach:** NewBar:Fit supports two rows. Added controls and long labels need measured row counts and reserved height.
**Acceptance:** Every page fits narrow/wide windows, enlarged text and an open details panel.

#### A04. Remember character/page filter choices

**Rank 15/60 | P2 | Improvement | Usefulness 4/5**
**Effort:** 1-2 engineering days. **Target:** F2, weeks 6-11. **Depends on:** A03.
**Basis:** Proposal. **Reason / approach:** Extend saved bank-view behavior to recipes, events and markets; make page resets consistent.
**Acceptance:** Characters retain their own filters after reload; Clear filters affects the intended scope.

#### A05. Consolidate and explain notifications

**Rank 22/60 | P2 | Improvement | Usefulness 4/5**
**Effort:** 2-3 engineering days. **Target:** F2, weeks 6-11. **Depends on:** E02.
**Basis:** Proposal. **Reason / approach:** Extend existing presets/quiet hours with cross-feature deduplication and a visible explanation of alert routing.
**Acceptance:** One event revision produces one actionable alert; muted alerts explain why.

#### A06. Profile refresh cost and redraw changed sections

**Rank 28/60 | P2 | Improvement | Usefulness 4/5**
**Effort:** 3-5 engineering days. **Target:** F3, weeks 12-17. **Depends on:** A03.
**Basis:** Inspection risk. **Reason / approach:** Measure repeated summaries, tooltip scans and large UI refreshes before adding features; retain widget pools.
**Acceptance:** Record before/after timings and bounded frame counts under repeated refresh.

#### A07. Readable text and color-independent status

**Rank 33/60 | P2 | Improvement | Usefulness 4/5**
**Effort:** 2-4 engineering days. **Target:** F3, weeks 12-17. **Depends on:** A03.
**Basis:** Proposal. **Reason / approach:** Extend scale controls with font sizing, contrast and text/icon alternatives to color-only states.
**Acceptance:** Key states and graphs remain understandable in grayscale and larger text.

#### A08. Full-name, locale and time-zone regression coverage

**Rank 40/60 | P3 | Improvement | Usefulness 4/5**
**Effort:** 2-4 engineering days. **Target:** F4, weeks 18-25. **Depends on:** C02.
**Basis:** Inspection risk. **Reason / approach:** Translated skills, long names and non-whole-hour time zones cross multiple workflows.
**Acceptance:** Accents, apostrophes, long names, DST and half-hour zones pass shared matching/display fixtures.

#### A09. Personal favorite tools

**Rank 38/60 | P3 | New addition | Usefulness 4/5**
**Effort:** 1-2 engineering days. **Target:** F4, weeks 18-25. **Depends on:** A04.
**Basis:** Proposal. **Reason / approach:** Add favorites to the existing searchable launcher so common tools need one click.
**Acceptance:** Pin/unpin persists after reload without filling the main navigation with extra pages.

#### A10. Personal task dashboard

**Rank 45/60 | P3 | New addition | Usefulness 5/5**
**Effort:** 3-5 engineering days. **Target:** F4, weeks 18-25. **Depends on:** A05, B03, C01.
**Basis:** Proposal. **Reason / approach:** Unify actionable requests, event preparation, materials and training into a short Today list.
**Acceptance:** Each card explains relevance, opens the real workflow and disappears when resolved.

#### A11. Share safe settings profiles

**Rank 50/60 | P3 | New addition | Usefulness 3/5**
**Effort:** 3-5 engineering days. **Target:** F5, weeks 26-34. **Depends on:** A04, E03.
**Basis:** Proposal. **Reason / approach:** Offer member/officer/helper UI profiles without private notes, account links, locations or connection secrets.
**Acceptance:** Preview changes and import only explicitly selected allowlisted settings.

#### A12. Contextual walkthroughs

**Rank 57/60 | P3 | New addition | Usefulness 4/5**
**Effort:** 2-4 engineering days. **Target:** F5, weeks 26-34. **Depends on:** A10, E02.
**Basis:** Proposal. **Reason / approach:** Extend onboarding with short lessons over real request, signup and helper-health workflows.
**Acceptance:** A new member completes a workflow without instructions about hidden menus.

### B. Guild bank, requests and crafting

**12 items: eight improvements and four additions.** Main ownership: `Bank.lua, MailSafety.lua, MemberMail.lua, GuildVault.lua, BankCatalog.lua, Planning.lua, UI.lua`.

#### B01. Final combined delivery preview

**Rank 4/60 | P1 | Improvement | Usefulness 5/5**
**Effort:** 2-3 engineering days. **Target:** F1, weeks 1-5. **Depends on:** Baseline only.
**Basis:** Proposal. **Reason / approach:** Extend exact-quantity mail safeguards with recipient, combined items, remaining quantities and postage preview.
**Acceptance:** Actual attachments match preview; changed recipient or inventory triggers revalidation.

#### B02. Advisory delivery claims between officers

**Rank 13/60 | P2 | Improvement | Usefulness 5/5**
**Effort:** 3-5 engineering days. **Target:** F2, weeks 6-11. **Depends on:** B01.
**Basis:** Inspection risk. **Reason / approach:** Add owner/expiry/revision checks to reduce two officers preparing the same request. Snapshots are not transactional reservations.
**Acceptance:** Competing officers see the claim; stale claims release safely; sending still rechecks current request state.

#### B03. Stock freshness at Request/Approve/Fill

**Rank 9/60 | P1 | Improvement | Usefulness 5/5**
**Effort:** 1-2 engineering days. **Target:** F1, weeks 1-5. **Depends on:** Baseline only.
**Basis:** Proposal. **Reason / approach:** Stock evidence exists; put holder, snapshot age and physical-versus-available count at each decision.
**Acceptance:** A stale alt snapshot cannot look like a live open-bank count.

#### B04. Visible fulfilment queue and recovery

**Rank 14/60 | P2 | Improvement | Usefulness 5/5**
**Effort:** 2-4 engineering days. **Target:** F2, weeks 6-11. **Depends on:** B01, B02.
**Basis:** Proposal. **Reason / approach:** Build on combined mail and blocker explanations with per-recipient queue, partial delivery and resume state.
**Acceptance:** Mailbox closure, full bags or send failure leaves requests open with a clear next step.

#### B05. Explain excluded recipes and categories

**Rank 19/60 | P2 | Improvement | Usefulness 4/5**
**Effort:** 2-3 engineering days. **Target:** F2, weeks 6-11. **Depends on:** A02.
**Basis:** Proposal. **Reason / approach:** Explain profession/category/level/BoP/offline/unknown exclusions and align counts with active filters.
**Acceptance:** Reveal unknown/excluded entries without losing the current search.

#### B06. Explain donation and reservation arithmetic

**Rank 25/60 | P2 | Improvement | Usefulness 4/5**
**Effort:** 2-3 engineering days. **Target:** F3, weeks 12-17. **Depends on:** B03.
**Basis:** Proposal. **Reason / approach:** Present existing stock/request/craft-material accounting as an item ledger.
**Acceptance:** Availability reconciles to specific requests, recorded deliveries and approved crafting materials.

#### B07. Recheck vault permissions and tab changes

**Rank 31/60 | P2 | Improvement | Usefulness 4/5**
**Effort:** 2-4 engineering days. **Target:** F3, weeks 12-17. **Depends on:** B03.
**Basis:** Inspection risk. **Reason / approach:** Extend existing live checks to changed tab names, withdrawal limits, locks and other bank-window updates.
**Acceptance:** Failed actions explain the blocker and never falsely mark delivery/deposit success.

#### B08. Handle item variants and output ambiguity

**Rank 39/60 | P3 | Improvement | Usefulness 4/5**
**Effort:** 3-5 engineering days. **Target:** F4, weeks 18-25. **Depends on:** B05.
**Basis:** Inspection risk. **Reason / approach:** Audit random-suffix equipment, recipe yields and service output keys before treating same-ID records as identical.
**Acceptance:** Tests show correct totals or explicit unsupported variants instead of false exact-item promises.

#### B09. Optional Syndicator inventory adapter

**Rank 41/60 | P3 | New addition | Usefulness 5/5**
**Effort:** 3-5 engineering days. **Target:** F4, weeks 18-25. **Depends on:** B03, E05.
**Basis:** Integration candidate. **Reason / approach:** Read supported alt inventory snapshots to reduce unnecessary guild requests and ingredient purchases.
**Acceptance:** Show source/age, deduplicate overlapping sources and work normally without Syndicator.

#### B10. Reusable guild kit builder

**Rank 44/60 | P3 | New addition | Usefulness 5/5**
**Effort:** 3-5 engineering days. **Target:** F4, weeks 18-25. **Depends on:** B04, B06.
**Basis:** Proposal. **Reason / approach:** Turn existing starter kits and preparation supplies into reusable bundles with one combined request.
**Acceptance:** Request only missing eligible stock, clearly name recipient and track partial kit delivery.

#### B11. Missing-recipe wishlists and verified sources

**Rank 48/60 | P3 | New addition | Usefulness 4/5**
**Effort:** 3-5 engineering days. **Target:** F4, weeks 18-25. **Depends on:** B05, C09.
**Basis:** Integration candidate. **Reason / approach:** Match wanted recipes to eligible crafters using verified trainer/vendor/drop sources.
**Acceptance:** Display source/version metadata; never substitute an unverified Classic loot table for Forever.

#### B12. Suggested restock targets

**Rank 56/60 | P3 | New addition | Usefulness 4/5**
**Effort:** 3-5 engineering days. **Target:** F5, weeks 26-34. **Depends on:** B06, B10, D03.
**Basis:** Proposal. **Reason / approach:** Recommend minimum/target stock from actual consumption and upcoming kits, subject to officer approval.
**Acceptance:** Show demand/history/confidence and let officers edit or reject every proposal.

### C. Guild events, leveling and helping members

**12 items: eight improvements and four additions.** Main ownership: `Community.lua, CommunityUI.lua, ActivityCalendar.lua, EventBridge.lua, GuildRuns.lua, Guides.lua, GuildProgress.lua`.

#### C01. Explicit WoW calendar-copy status

**Rank 6/60 | P1 | Improvement | Usefulness 5/5**
**Effort:** 1-2 engineering days. **Target:** F1, weeks 1-5. **Depends on:** Baseline only.
**Basis:** Observed limitation. **Reason / approach:** EPU and WoW copies are separate. Show Not published, Draft prepared, Linked and Needs review with organizer actions.
**Acceptance:** Opening the calendar never counts as proof the activity was published.

#### C02. Organizer/viewer time-zone preview

**Rank 11/60 | P1 | Improvement | Usefulness 5/5**
**Effort:** 2-3 engineering days. **Target:** F1, weeks 1-5. **Depends on:** Baseline only.
**Basis:** Proposal. **Reason / approach:** Extend the existing picker with conversion preview, DST ambiguity handling and clearly labelled server time.
**Acceptance:** Spring gaps/fall overlaps require explicit resolution; Discord and EPU store the same instant.

#### C03. Inline signup-source conflicts

**Rank 16/60 | P2 | Improvement | Usefulness 5/5**
**Effort:** 2-4 engineering days. **Target:** F2, weeks 6-11. **Depends on:** C01, E02.
**Basis:** Proposal. **Reason / approach:** Promote the existing source-review tool into the event card with native snapshot age/expiry.
**Acceptance:** One participant row explains source, disagreement and which response currently wins.

#### C04. Calendar edit/cancellation difference review

**Rank 23/60 | P2 | Improvement | Usefulness 5/5**
**Effort:** 2-4 engineering days. **Target:** F2, weeks 6-11. **Depends on:** C01, C03.
**Basis:** Observed limitation. **Reason / approach:** Offer a checklist for differences that still require separate manual changes to the native calendar.
**Acceptance:** Changed title/time/cancellation stays unresolved until the organizer reviews both copies.

#### C05. Clearer waitlist and role changes

**Rank 27/60 | P2 | Improvement | Usefulness 4/5**
**Effort:** 2-4 engineering days. **Target:** F3, weeks 12-17. **Depends on:** C03.
**Basis:** Proposal. **Reason / approach:** Extend confirmed places with deterministic queue order and explanations when changed roles release a place.
**Acceptance:** No silent overbooking; in-game and Discord cards use consistent confirmed/waitlisted meanings.

#### C06. Actionable personal event preparation

**Rank 32/60 | P2 | Improvement | Usefulness 4/5**
**Effort:** 2-4 engineering days. **Target:** F3, weeks 12-17. **Depends on:** B06, C01.
**Basis:** Proposal. **Reason / approach:** Existing levels/keys/lockouts/supplies become timestamped checklist steps that open the relevant task.
**Acceptance:** A missing requirement links to the matching quest, supply list or craft request.

#### C07. Relevant reminders with event snooze

**Rank 37/60 | P3 | Improvement | Usefulness 4/5**
**Effort:** 2-3 engineering days. **Target:** F4, weeks 18-25. **Depends on:** A05, C05.
**Basis:** Proposal. **Reason / approach:** Separate interest, confirmed-place and role-needed reminders; keep existing quiet-hours/follow controls.
**Acceptance:** Declined/cancelled events stop reminding; one-event snooze and deduplication work.

#### C08. Guide coverage and uncertainty labels

**Rank 34/60 | P2 | Improvement | Usefulness 4/5**
**Effort:** 2-3 engineering days. **Target:** F3, weeks 12-17. **Depends on:** A04.
**Basis:** Proposal. **Reason / approach:** Preserve character-only relevance while explaining missing spec/profession coverage and live versus uncertain sources.
**Acceptance:** No-fit cases explain the gap; bookmarks/notes survive catalog updates.

#### C09. Optional Questie/Attune readiness adapters

**Rank 43/60 | P3 | New addition | Usefulness 5/5**
**Effort:** 4-7 engineering days. **Target:** F4, weeks 18-25. **Depends on:** C06, E05.
**Basis:** Integration candidate. **Reason / approach:** Enhance existing quest/attunement preparation with supported read-only completion data after Forever validation.
**Acceptance:** Absent APIs fall back to EPU; unknown never becomes complete; external data does not author another player response.

#### C10. Mentor/learner matching

**Rank 51/60 | P3 | New addition | Usefulness 4/5**
**Effort:** 3-5 engineering days. **Target:** F5, weeks 26-34. **Depends on:** A05, C07.
**Basis:** Proposal. **Reason / approach:** Extend volunteer helpers with opt-in matches by class, profession, language and availability.
**Acceptance:** Explain the match; both parties opt in and can mute/expire it.

#### C11. Event-time availability polls

**Rank 53/60 | P3 | New addition | Usefulness 5/5**
**Effort:** 4-6 engineering days. **Target:** F5, weeks 26-34. **Depends on:** C02, C03, E02.
**Basis:** Proposal. **Reason / approach:** Let organizers propose several time slots before publishing a firm event.
**Acceptance:** Poll votes remain distinct from signups and produce one explicitly approved activity.

#### C12. Casual-session planner

**Rank 58/60 | P3 | New addition | Usefulness 4/5**
**Effort:** 3-5 engineering days. **Target:** F5, weeks 26-34. **Depends on:** A10, C06, D07.
**Basis:** Proposal. **Reason / approach:** Suggest a 20/45/90-minute plan using level, zone, guild help needs and upcoming activities.
**Acceptance:** Explain travel/time assumptions without guaranteeing completion or XP/hour.

### D. Gold, markets, professions and gathering

**12 items: eight improvements and four additions.** Main ownership: `GatheringMarket.lua, GatheringRoute.lua, GoldTracker.lua, NeededMats.lua, docs/gathering-market.md`.

#### D01. Distinguish market demand from personal sales

**Rank 10/60 | P1 | Improvement | Usefulness 5/5**
**Effort:** 2-3 engineering days. **Target:** F1, weeks 1-5. **Depends on:** Baseline only.
**Basis:** Observed. **Reason / approach:** Opportunity uses market volume. Clarify that units/day is not this player's expected personal sales and cap suggestions conservatively.
**Acceptance:** Do not imply the whole market is available to one crafter; show assumptions.

#### D02. Evidence and freshness per metric

**Rank 18/60 | P2 | Improvement | Usefulness 5/5**
**Effort:** 2-4 engineering days. **Target:** F2, weeks 6-11. **Depends on:** D01.
**Basis:** Proposal. **Reason / approach:** Extend existing confidence tags with separate price, volume, sell-through and ingredient timestamps/source scopes.
**Acceptance:** Unknown sell-through stays unavailable; regional estimates differ visibly from realm observations.

#### D03. Export/back up permanent gold summaries

**Rank 20/60 | P2 | Improvement | Usefulness 5/5**
**Effort:** 2-4 engineering days. **Target:** F2, weeks 6-11. **Depends on:** A01, E03.
**Basis:** Observed gap. **Reason / approach:** Permanent summaries live in SavedVariables and Clear History removes them. Add copyable CSV and verified companion-side backup/restore.
**Acceptance:** Export reconciles with All totals by character/category; restoring never duplicates transactions.

#### D04. Historical navigation in gold graphs

**Rank 36/60 | P2 | Improvement | Usefulness 4/5**
**Effort:** 2-4 engineering days. **Target:** F3, weeks 12-17. **Depends on:** D03.
**Basis:** Observed gap. **Reason / approach:** Current graph periods show the latest 24 hours/7 days/30 days. Add previous/next periods and comparisons.
**Acceptance:** Never repeat an archived daily value as invented hourly data; label coverage and precision.

#### D05. Profit sensitivity and spending scenarios

**Rank 24/60 | P2 | Improvement | Usefulness 5/5**
**Effort:** 3-5 engineering days. **Target:** F2, weeks 6-11. **Depends on:** D01, D02.
**Basis:** Proposal. **Reason / approach:** Extend ROI/budget/deposit inputs with break-even price, relist loss scenarios, vendor discounts and verified market-specific fees.
**Acceptance:** Show assumptions; distinguish owned-material opportunity cost from cash needed to buy missing items.

#### D06. Explain profitability recipe coverage

**Rank 26/60 | P2 | Improvement | Usefulness 4/5**
**Effort:** 2-3 engineering days. **Target:** F3, weeks 12-17. **Depends on:** B05, D02.
**Basis:** Observed limitation. **Reason / approach:** Fixed-output tradable recipes work; services, alternatives and variable outputs are excluded. Show counts/reasons near scanning.
**Acceptance:** Explain unsupported recipes and how to refresh learned data instead of showing a mysterious empty profession.

#### D07. Avoid inaccessible gathering locations

**Rank 30/60 | P2 | Improvement | Usefulness 4/5**
**Effort:** 3-5 engineering days. **Target:** F3, weeks 12-17. **Depends on:** E06.
**Basis:** Observed limitation. **Reason / approach:** Routes already have manual controls and nearest-point guidance. Add avoid areas, stuck detection and rejoin suggestions.
**Acceptance:** Skip/avoid an unreachable point without ending the route; never move the character automatically.

#### D08. Use measured session yield and travel time

**Rank 42/60 | P3 | Improvement | Usefulness 4/5**
**Effort:** 3-5 engineering days. **Target:** F4, weeks 18-25. **Depends on:** D02, D07.
**Basis:** Proposal. **Reason / approach:** Extend yield estimates with travel, bags-full interruption, contesting and sample confidence.
**Acceptance:** Separate observed/estimated gold/hour; sparse samples never become guaranteed rates.

#### D09. Optional personal-sale evidence adapter

**Rank 47/60 | P3 | New addition | Usefulness 5/5**
**Effort:** 4-7 engineering days. **Target:** F4, weeks 18-25. **Depends on:** D02, E05.
**Basis:** Integration candidate. **Reason / approach:** Compare supported Journalator data/export with AHledger/TSM estimates using actual sales and expirations.
**Acceptance:** Label personal rate by sample/window; do not substitute it for market-wide sell-through.

#### D10. Gathering data and route interoperability

**Rank 52/60 | P3 | New addition | Usefulness 4/5**
**Effort:** 3-6 engineering days. **Target:** F5, weeks 26-34. **Depends on:** D07, E05.
**Basis:** Integration candidate. **Reason / approach:** Improve GatherMate2 metadata use and prototype Routes/avoid-region exchange while retaining standalone EPU routes.
**Acceptance:** Tag source/map version; check data licenses; never promise detection of unseen live nodes.

#### D11. Optional training-cost planner

**Rank 55/60 | P3 | New addition | Usefulness 4/5**
**Effort:** 3-5 engineering days. **Target:** F5, weeks 26-34. **Depends on:** D03, C08, E05.
**Basis:** Integration candidate. **Reason / approach:** Connect verified class training/profession milestones to budgets, optionally using What's Training?.
**Acceptance:** Known spells are not budgeted twice; costs are source-labelled and the integration is optional.

#### D12. Guild supply contracts

**Rank 59/60 | P3 | New addition | Usefulness 4/5**
**Effort:** 4-6 engineering days. **Target:** F5, weeks 26-34. **Depends on:** B06, B12, C07.
**Basis:** Proposal. **Reason / approach:** Extend guild focus/projects with opt-in quantity/deadline commitments and actual delivery progress.
**Acceptance:** A commitment is not a reservation or automatic payment; officers verify completion.

### E. Discord, sync helpers, data safety and releases

**12 items: eight improvements and four additions.** Main ownership: `sync-helper/helper.py, app_update.py, epu-discord/shared_bridge.py, Sync.lua, .github/workflows`.

#### E01. Actionable helper update failures

**Rank 2/60 | P1 | Improvement | Usefulness 5/5**
**Effort:** 1-2 engineering days. **Target:** F1, weeks 1-5. **Depends on:** Baseline only.
**Basis:** Observed. **Reason / approach:** GUI update errors are generic and update_work retains only exception class. Preserve safe OS codes, stage and log location.
**Acceptance:** Access denied identifies the blocked stage and produces a redacted report; never disable antivirus.

#### E02. End-to-end sync progress

**Rank 3/60 | P1 | Improvement | Usefulness 5/5**
**Effort:** 3-5 engineering days. **Target:** F1, weeks 1-5. **Depends on:** Baseline only.
**Basis:** Observed limitation. **Reason / approach:** Extend existing diagnostics with Discord queued, cloud delivered, awaiting reload, game applied and return receipt timestamps.
**Acceptance:** Members can identify a stalled stage; never imply WoW imports changed files live during a session.

#### E03. Versioned saved-data backups and restore rehearsal

**Rank 8/60 | P1 | Improvement | Usefulness 5/5**
**Effort:** 3-5 engineering days. **Target:** F1, weeks 1-5. **Depends on:** Baseline only.
**Basis:** Proposal. **Reason / approach:** Protect gold summaries/preferences/bridge state with verified backups and dry-run restore, excluding secrets from public bundles.
**Acceptance:** A corrupt-save rehearsal restores the selected backup without overwriting active WoW files.

#### E04. Reload advice tied to pending work

**Rank 29/60 | P2 | Improvement | Usefulness 5/5**
**Effort:** 2-3 engineering days. **Target:** F3, weeks 12-17. **Depends on:** E02, A05.
**Basis:** Proposal. **Reason / approach:** Extend existing reminders using queue age, pending stage and game state, with snooze and per-session deduplication.
**Acceptance:** Never force reload or interrupt combat; explain exactly what reload would import/save.

#### E05. Versioned optional-addon capability contracts

**Rank 17/60 | P2 | Improvement | Usefulness 5/5**
**Effort:** 3-5 engineering days. **Target:** F2, weeks 6-11. **Depends on:** Baseline only.
**Basis:** Inspection risk. **Reason / approach:** Create a shared registry and adapter contract tests instead of scattered API assumptions.
**Acceptance:** Present/missing/changed APIs all pass; disable each failing integration independently.

#### E06. Recorded live-client smoke-test checklist

**Rank 12/60 | P1 | Improvement | Usefulness 5/5**
**Effort:** 2-4 engineering days. **Target:** F1, weeks 1-5. **Depends on:** Baseline only.
**Basis:** Observed coverage gap. **Reason / approach:** CI has simulations and Windows package checks; add reproducible in-game taint/mail/calendar/minimap/scaling validation.
**Acceptance:** Record actual client/build, tested workflows and unresolved limitations before promotion.

#### E07. Concurrent/delayed multi-helper delivery tests

**Rank 21/60 | P2 | Improvement | Usefulness 5/5**
**Effort:** 3-5 engineering days. **Target:** F2, weeks 6-11. **Depends on:** E02.
**Basis:** Proposal. **Reason / approach:** Exercise signatures/sequences/deduplication under two providers, multiple officers, delayed files and interrupted writes.
**Acceptance:** Replays never duplicate approvals, outcomes or activities; provider recovery is deterministic.

#### E08. Current support and release instructions

**Rank 35/60 | P2 | Improvement | Usefulness 4/5**
**Effort:** 1-2 engineering days. **Target:** F3, weeks 12-17. **Depends on:** E01, E06.
**Basis:** Observed documentation drift. **Reason / approach:** Align root docs, helper startup instructions, artifacts and test commands with the stable launcher and current release.
**Acceptance:** A clean volunteer install can follow one current guide with matching screenshots/controls.

#### E09. Organizer helper-fleet overview

**Rank 46/60 | P3 | New addition | Usefulness 5/5**
**Effort:** 4-6 engineering days. **Target:** F4, weeks 18-25. **Depends on:** E02, E07.
**Basis:** Proposal. **Reason / approach:** Show each helper's version, last probe, game save/import, receipt and pending age from opt-in health reports.
**Acceptance:** Exclude secrets/notes/locations and distinguish offline from unknown.

#### E10. Volunteer connection setup wizard

**Rank 49/60 | P3 | New addition | Usefulness 4/5**
**Effort:** 4-6 engineering days. **Target:** F5, weeks 26-34. **Depends on:** E03, E07.
**Basis:** Proposal. **Reason / approach:** Prepare individual provider folders, character scopes, rotation/revocation and tests without hand-editing secret JSON.
**Acceptance:** Revoke one helper independently; preview permissions; folder access grants no game officer rights.

#### E11. Opt-in pilot release channel

**Rank 54/60 | P3 | New addition | Usefulness 5/5**
**Effort:** 4-7 engineering days. **Target:** F5, weeks 26-34. **Depends on:** E05, E06, E08.
**Basis:** Proposal. **Reason / approach:** Promote verified artifacts from a small pilot group to stable, preserving existing helper rollback.
**Acceptance:** Stable excludes prereleases; promotion tests the same binaries rather than rebuilding silently.

#### E12. Evaluate an always-on bot host

**Rank 60/60 | P3 | New addition | Usefulness 4/5**
**Effort:** 3-5 engineering days. **Target:** F5, weeks 26-34. **Depends on:** E07, E09.
**Basis:** Proposal. **Reason / approach:** The central bot depends on one PC. Evaluate hosted/managed failover with explicit cost and a single active writer.
**Acceptance:** Document costs, secrets, restore/failover and locking; the login/reload import limitation remains.

## Global priority order

| Rank | ID | Item | Phase | Dependencies |
|---:|---|---|---|---|
| 1 | A01 | Confirm destructive history clearing | F1 | None |
| 2 | E01 | Actionable helper update failures | F1 | None |
| 3 | E02 | End-to-end sync progress | F1 | None |
| 4 | B01 | Final combined delivery preview | F1 | None |
| 5 | A02 | Refine and explain recipe eligibility | F1 | None |
| 6 | C01 | Explicit WoW calendar-copy status | F1 | None |
| 7 | A03 | Generalize toolbar wrapping | F1 | None |
| 8 | E03 | Versioned saved-data backups and restore rehearsal | F1 | None |
| 9 | B03 | Stock freshness at Request/Approve/Fill | F1 | None |
| 10 | D01 | Distinguish market demand from personal sales | F1 | None |
| 11 | C02 | Organizer/viewer time-zone preview | F1 | None |
| 12 | E06 | Recorded live-client smoke-test checklist | F1 | None |
| 13 | B02 | Advisory delivery claims between officers | F2 | B01 |
| 14 | B04 | Visible fulfilment queue and recovery | F2 | B01, B02 |
| 15 | A04 | Remember character/page filter choices | F2 | A03 |
| 16 | C03 | Inline signup-source conflicts | F2 | C01, E02 |
| 17 | E05 | Versioned optional-addon capability contracts | F2 | None |
| 18 | D02 | Evidence and freshness per metric | F2 | D01 |
| 19 | B05 | Explain excluded recipes and categories | F2 | A02 |
| 20 | D03 | Export/back up permanent gold summaries | F2 | A01, E03 |
| 21 | E07 | Concurrent/delayed multi-helper delivery tests | F2 | E02 |
| 22 | A05 | Consolidate and explain notifications | F2 | E02 |
| 23 | C04 | Calendar edit/cancellation difference review | F2 | C01, C03 |
| 24 | D05 | Profit sensitivity and spending scenarios | F2 | D01, D02 |
| 25 | B06 | Explain donation and reservation arithmetic | F3 | B03 |
| 26 | D06 | Explain profitability recipe coverage | F3 | B05, D02 |
| 27 | C05 | Clearer waitlist and role changes | F3 | C03 |
| 28 | A06 | Profile refresh cost and redraw changed sections | F3 | A03 |
| 29 | E04 | Reload advice tied to pending work | F3 | E02, A05 |
| 30 | D07 | Avoid inaccessible gathering locations | F3 | E06 |
| 31 | B07 | Recheck vault permissions and tab changes | F3 | B03 |
| 32 | C06 | Actionable personal event preparation | F3 | B06, C01 |
| 33 | A07 | Readable text and color-independent status | F3 | A03 |
| 34 | C08 | Guide coverage and uncertainty labels | F3 | A04 |
| 35 | E08 | Current support and release instructions | F3 | E01, E06 |
| 36 | D04 | Historical navigation in gold graphs | F3 | D03 |
| 37 | C07 | Relevant reminders with event snooze | F4 | A05, C05 |
| 38 | A09 | Personal favorite tools | F4 | A04 |
| 39 | B08 | Handle item variants and output ambiguity | F4 | B05 |
| 40 | A08 | Full-name, locale and time-zone regression coverage | F4 | C02 |
| 41 | B09 | Optional Syndicator inventory adapter | F4 | B03, E05 |
| 42 | D08 | Use measured session yield and travel time | F4 | D02, D07 |
| 43 | C09 | Optional Questie/Attune readiness adapters | F4 | C06, E05 |
| 44 | B10 | Reusable guild kit builder | F4 | B04, B06 |
| 45 | A10 | Personal task dashboard | F4 | A05, B03, C01 |
| 46 | E09 | Organizer helper-fleet overview | F4 | E02, E07 |
| 47 | D09 | Optional personal-sale evidence adapter | F4 | D02, E05 |
| 48 | B11 | Missing-recipe wishlists and verified sources | F4 | B05, C09 |
| 49 | E10 | Volunteer connection setup wizard | F5 | E03, E07 |
| 50 | A11 | Share safe settings profiles | F5 | A04, E03 |
| 51 | C10 | Mentor/learner matching | F5 | A05, C07 |
| 52 | D10 | Gathering data and route interoperability | F5 | D07, E05 |
| 53 | C11 | Event-time availability polls | F5 | C02, C03, E02 |
| 54 | E11 | Opt-in pilot release channel | F5 | E05, E06, E08 |
| 55 | D11 | Optional training-cost planner | F5 | D03, C08, E05 |
| 56 | B12 | Suggested restock targets | F5 | B06, B10, D03 |
| 57 | A12 | Contextual walkthroughs | F5 | A10, E02 |
| 58 | C12 | Casual-session planner | F5 | A10, C06, D07 |
| 59 | D12 | Guild supply contracts | F5 | B06, B12, C07 |
| 60 | E12 | Evaluate an always-on bot host | F5 | E07, E09 |

## Parallel-chat build plan

Use **four active chats normally: one integration owner plus three builders**. This is a workflow recommendation, not an account/product limit. At most **three isolated features** should be actively implemented simultaneously. Four or five independent research/documentation/fixture tasks are possible, but do not schedule five simultaneous feature merges.

| Chat | Ownership | Can run alongside | Must serialize |
|---|---|---|---|
| Integration / coordinator | Main, contracts, schema decisions, PR review, combined tests and publication | Review finished work while builders continue isolated tasks | Final merge order, live validation and release |
| Builder 1: UI and workflows | UI.lua, navigation, shared panels and presentation | Independent bank/market/Python services | All UI.lua edits; one owner across chats |
| Builder 2: game/data backend | Bank/mail/planning, gold/market/routes, data-only adapters | UI consuming an agreed narrow API; Python services | Overlapping Lua modules and saved-data schema changes |
| Builder 3: companion and adapters | Bot/helper, diagnostics, optional-adapter contracts and service integration | Separate UI and game backend | Same Python module/protocol changes; shared UI delivered through owner |

### How many can actually be parallel?

- Shared main-window changes: **one writer**, even if the tasks are in different feature areas. Backend chats expose functions and hand UI patches to the UI owner.
- Separate backends with committed contracts: **up to three builders**.
- Request protocol, record revisions, signing/sequences or history schema: **one contract/schema owner first**, then up to two consumers.
- Optional adapters after E05: **two adapter builders plus one UI/test owner**, with no shared-file overlap.
- Source research, documentation and independent fixtures: **three to five tasks**, subject to available chats and reviewer capacity.
- Combined live WoW tests and release promotion: **one integration owner**. No chat should publish while another is still changing the combined release state.

### Wave allocation when building everything

| Wave | UI/workflow chat | Data/backend chat | Companion/integration chat | Exit gate |
|---|---|---|---|---|
| F1 | A01, A02, A03; C01/C02 presentation | B01, B03, D01 data | E01, E02, E03, E06 | Safe clearing/restore and actionable sync/time/status; baseline workflows intact. |
| F2 | A04/A05, B05, C03/C04 presentation | B02, B04, D02/D03/D05 models | E05, E07 and diagnostic consumers | Two-officer/provider tests, versioned contracts and reconciled totals. |
| F3 | A06/A07, C05/C06/C08 UI | B06/B07, D06/D07/D04 | E04, E08 and integration preparation | Layout/performance/accessibility gates; reminder and calendar action boundaries preserved. |
| F4 | A08/A09/A10, C07, kit/source UI | B08/B10/B11, D08; B09 consumers | B09/C09/D09 adapters, E09 services | Opt-in guild pilot validates adapters without duplicating stock, signups or permissions. |
| F5 | A11/A12, C10/C11/C12 | B12, D10/D11/D12 | E10/E11/E12 and supported integration rollout | Restore/failover/replay rehearsal, live smoke checks and current member/officer/helper guides. |

Items shown as backend plus UI consumers remain one backlog item. The integration owner assigns file ownership before work starts. Same-wave dependencies must finish first: B04 follows B02, C04 follows C03, D05 follows D02, E04 follows A05 from F2, D08 follows D07, B11 follows C09, and D12 follows B12. Do not treat these as independent jobs.

### Branch, integration and release rules

1. Fetch origin, inspect instructions/working tree and start each chat from current main. Preserve unrelated work.
2. Give each builder a separate branch and worktree under `C:/Users/Owner/.codex/worktrees/<task>/epu-guild-tools`; link it to its chat. Never share one writable checkout between chats.
3. Assign backlog IDs, owned files, API/schema contracts, acceptance tests and handoff requirements before implementation. Reserve shared-file ownership in the integration chat.
4. Use one focused PR per item or closely coupled prerequisite pair. Include migration, backward compatibility and exact validation.
5. Merge prerequisites first. Rebase/merge current main before handoff, resolving only the builder's own changes. The integration owner reviews the combined result.
6. Run relevant local tests and full CI; run recorded live-client smoke checks for changed game APIs. A simulator cannot certify taint/protected-action behavior. Never bypass platform or security restrictions to obtain a green result.
7. Release small verified batches. Validate archives, manifest versions, empty shipped inbox stub and CurseForge submission; upload acceptance is not public approval.
8. Validate bot/helper mixed-version behavior, rollback and private configuration preservation before distribution. Respect existing volunteer startup/privacy settings.

### Builder handoff template

```text
Backlog IDs and current status:
Base commit / branch / worktree:
Owned files; files reserved by other chats:
Function/protocol contracts and dependencies:
Schema migration and backward compatibility:
Acceptance criteria:
Local tests; live tests still required:
PR and exact head SHA:
Risks, optional dependencies and rollback:
```

## Addon research and recommended boundaries

Researched **2026-12-10** from publisher project pages. A Forever file/support statement demonstrates packaging intent, not a tested EPU API integration. No external addon was installed during this review. Keep adapters optional, test the exact version, and check data/code licenses. Do not copy whole databases or rebuild complete specialist addons.

| Addon/source | Verified capability/status | EPU recommendation | IDs |
|---|---|---|---|
| [Baganator](https://www.curseforge.com/wow/addons/baganator) | Publisher lists Forever, categories/search/inventory tooltips and required Syndicator dependency. | Improve EPU request/stock overlays and compatible searches; leave general bag UI to Baganator. | A04, B03, B09 |
| [Syndicator](https://www.curseforge.com/wow/addons/syndicator) | Tracks items across bags, banks, mail, auctions and guilds; publisher explicitly includes Forever. | Optional read-only stock input, with snapshot age and deduplication. | B09 |
| [Auctionator](https://www.curseforge.com/wow/addons/auctionator) | Publisher documents price tooltips, filtered shopping lists and crafting/reagent views. EPU already supports it. | Extend existing missing-material shopping lists, not a second AH interface or invented sale metrics. | D02, D05, D06 |
| [Journalator](https://www.curseforge.com/wow/addons/journalator) | Forever file listed; description covers personal transactions, sale rates, failed auctions and CSV export. | Prototype supported personal-sale evidence separately from market averages. | D03, D09 |
| [GatherMate2](https://www.curseforge.com/wow/addons/gathermate2) / [Data](https://www.curseforge.com/wow/addons/gathermate2_data) | Publisher explicitly includes Forever and distinguishes vanilla node-name data. | Improve existing metadata/map validation; keep EPU routes functional alone. Historical points are not live node detection. | D07, D08, D10 |
| [Routes](https://www.curseforge.com/wow/addons/routes) | Documents clustering, taboo/avoid regions and GatherMate2/TomTom compatibility. Exact Forever adapter support was not verified here. | Borrow avoid-area workflow; prototype exchange after E05 rather than promise compatibility. | D07, D10 |
| [Questie](https://www.curseforge.com/wow/addons/questie) | Quest/objective/history tooling; current installation instructions require QuestieDB when installed manually. Exact adapter contract needs validation. | Enhance existing quest/preparation workflows through optional supported data, not a copied quest database. | C06, C09 |
| [Attune](https://www.curseforge.com/wow/addons/attune) | Forever file listed; visual attunement quest chains and guild surveys. | Optional input to existing readiness, with timestamps and unknown states. | C09 |
| [What's Training?](https://www.curseforge.com/wow/addons/whats-training) | Description includes Forever, available trainer spells and training costs. | Optional training-cost input; retain existing EPU spell-rank workflow. | D11 |
| [DBM](https://www.curseforge.com/wow/addons/deadly-boss-mods) | Publisher lists Forever support and separate encounter modules. | Optional preparation links/module detection. Do not rebuild boss timers or combat automation in EPU. | C06, E05 |
| [AtlasLootClassic](https://www.curseforge.com/wow/addons/atlaslootclassic) | Loot browser reviewed, but Forever flavor was not confirmed on the reviewed project page. | Research-only wishlist candidate; do not treat its tables as verified Forever loot. | B11 |

## Evidence and constraints from the current implementation

- [GoldTracker.lua](../EPUGuild/GoldTracker.lua): Clear History directly empties entries/hourly/daily. Permanent daily summaries do not expire automatically. Graph controls show current rolling periods, so historical navigation/export are genuinely additional work.
- [UI.lua](../EPUGuild/UI.lua): recipe eligibility currently treats any red non-title line as rejection. This is a confirmed broad rule, but false exclusion of a particular item is an inspection risk until reproduced. NewBar:Fit positions controls on two rows.
- [GatheringMarket.lua](../EPUGuild/GatheringMarket.lua) and [market documentation](gathering-market.md): ROI sorts, confidence, deposit/capital inputs, supply tags and guild scope already exist. Opportunity uses market volume, not verified personal sellable quantity.
- [GatheringRoute.lua](../EPUGuild/GatheringRoute.lua): recorded-point/arrival-radius guidance covers herbs and mining, with manual controls. It is not terrain pathfinding, autonomous movement or a way to discover invisible live nodes.
- [Helper](../sync-helper/helper.py): update error display is generic; update_work keeps the exception class. Existing diagnostics, signed probes, stable launcher and rollback are foundations to extend.
- [Calendar behavior](activities-calendar.md): native snapshots are session-local and expire after three minutes; publication and edit/cancellation handling have manual limitations. UX can explain these; an integration must not claim unrestricted background synchronization.
- [Invite/helper behavior](guild-invites.md): actual game invite permission controls invites. Shared-folder/whitelist approval does not grant officer powers. Presence of non-guild characters is not universally knowable.
- [Tests workflow](../.github/workflows/test.yml): simulation, updater and packaged Windows helper tests exist; they cannot alone establish live-client taint/secret/protected-action compatibility.

## Acceptance gates for the complete build

- Data: migrations preserve existing history/notes; restore/clear scope is explicit; replay/concurrent work cannot double count.
- UI: narrow/wide windows, large text, long names, empty states, scroll limits and pooled tooltips pass.
- Guild actions: verify quantities/recipient/permissions at the action; do not bypass protected operations or auto-send chat/mail.
- Events: test UTC instants, local/server conversion, DST, source conflicts and mismatched cancellations.
- Markets: preserve unknown/stale evidence and sample limitations; distinguish expected from realized profit.
- Privacy: no tokens, connection secrets, private bookmarks, officer-only records or location history in public diagnostics/member snapshots.
- Operations: distinguish bot offline, cloud paused, unknown receipt and reload pending; rehearse rollback without disabling security software.
- Release: focused PRs, all CI checks, actual live smoke checks, verified assets/migration and an opt-in guild pilot.

## Tracking status and future revisions

All 60 items are **Proposed** at creation. Track Ready (contract/dependencies agreed), Building (single assigned owner), Pilot (merged plus CI/live validation), and Done (verified rollout). Keep IDs/ranks stable when adding progress; record changed evidence and revised estimates. Do not mark proposals as confirmed bugs or whole areas complete because one component shipped.

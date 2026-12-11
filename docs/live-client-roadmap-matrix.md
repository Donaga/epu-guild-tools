# Expanded roadmap validation matrix

Prepared 2026-12-10. **Every result below is NOT RUN.** This is a manual acceptance plan, not execution evidence or a release approval. Keep the [foundation safety steps and environment record](live-client-smoke-tests.md), [source status ledger](roadmap-status-2026-12.md), and each feature contract. Record exact source SHA, artifact hashes, client/helper/bot/optional-addon versions, roles, locale/time zones, actual observations and paired rollback. Use only disposable/consenting fixtures for actions; reading a row or passing CI cannot mark it PASS.

A source/documentary-only item may need human review rather than a game action; record that evidence explicitly. Automatic C09 readiness mapping and the third-party Routes contract stay excluded. The 0.46.0 read-only C09 evidence scope needs its own live result. Missing permissions, hardware, locale, provider or live peer stay NOT RUN, never guessed PASS. Never use real history, send mail, publish an event or contact a player merely to satisfy a test plan.

| ID | Acceptance area | Initial result | Required observation / boundary |
|---|---|---|---|
| A01 | Confirm destructive history clearing | NOT RUN | Run foundation disposable clear/cancel/stale/restore cases; compare every retained history tier and preserved budget. |
| A02 | Refine and explain recipe eligibility | NOT RUN | Compare verified actual item requirements and ambiguous red effects against character skill/class/level; retain unknown. |
| A03 | Generalize toolbar wrapping | NOT RUN | Resize touched pages with details open, long localized names and larger text; inspect all rows, controls and hit targets. |
| A04 | Remember character/page filter choices | NOT RUN | Change filters on two characters, reload each, then clear only one page; verify isolation and current result counts. |
| A05 | Consolidate and explain notifications | NOT RUN | Observe one consenting event revision through relevant channels; verify one actionable alert and quiet/mute explanation. |
| A06 | Profile refresh cost and redraw changed sections | NOT RUN | Record exact client profiler/tool, before/after workload and bounded widget counts; fixture timings alone are insufficient. |
| A07 | Readable text and color-independent status | NOT RUN | Inspect actual glyphs, larger text, grayscale states, chart-label linkage and participating contrast/reset behavior. |
| A08 | Full-name, locale and time-zone regression coverage | NOT RUN | Use actual full names with spaces, a supported alternate locale and differing organizer/viewer zones; record unavailable locales separately. |
| A09 | Personal favorite tools | NOT RUN | Pin/unpin tools, reopen/reload, change character, exercise favorite limit and search; verify actual destination. |
| A10 | Personal task dashboard | NOT RUN | Compare Today cards to current own requests/events/material/rank state; stale callbacks open current evidence. |
| A11 | Share safe settings profiles | NOT RUN | Preview/import only explicitly selected safe settings on a disposable character; preserve bookmarks, permissions and future schema. |
| A12 | Contextual walkthroughs | NOT RUN | Open each walkthrough from its real context; follow instructions manually; opening/page changes must perform no game action. |
| B01 | Final combined delivery preview | NOT RUN | Run foundation multi-item unsent-mail preview/draft cases; verify exact full recipient, remaining quantities and native postage. |
| B02 | Advisory delivery claims between officers | NOT RUN | Use two consenting officers on the candidate; exercise competing/expired/replayed claims and guild change; no exclusivity/delivery claim. |
| B03 | Stock freshness at Request/Approve/Fill | NOT RUN | Compare open-bank counts with bank-alt snapshots and unknown ages; real versus recorded evidence must remain distinct. |
| B04 | Visible fulfilment queue and recovery | NOT RUN | Use disposable requests and unsent drafts; close/reopen mailbox, inspect partial remaining, stale recipient and natural failure recovery. |
| B05 | Explain excluded recipes and categories | NOT RUN | Combine real category/search/usability filters, show excluded, and inspect cached/uncached item reasons and counts. |
| B06 | Explain donation and reservation arithmetic | NOT RUN | Reconcile one known item across each holder, earlier active requests, delivered quantities and unknown evidence; no double counting. Distinguish requested output units from ceil fresh craft operations using paired crafter/profession/client-context evidence; unknown material demand must remain visibly unknown in stock and ledger consumers. |
| B07 | Recheck vault permissions and tab changes | NOT RUN | Observe native permissions/tab metadata changes and refreshed counts; do not change live rank permissions for testing. |
| B08 | Handle item variants and output ambiguity | NOT RUN | Inspect actual random-stat/variant/equipment stacks and draft warnings; never send a mismatched variant. |
| B09 | Optional Syndicator inventory adapter | NOT RUN | Record supported Syndicator version; explicit own-item review must exclude current bags/equipment, hidden/other-realm and guild stock. |
| B10 | Reusable guild kit builder | NOT RUN | Preview a small disposable kit, confirm exact toon/Have values, create only with consent; all children pending, progress uses real remaining. Review multi-output kit materials and partial output delivery; stale request/funder/crafter/evidence callbacks must not prepare ingredient mail or credit outputs. |
| B11 | Missing-recipe wishlists and verified sources | NOT RUN | Capture native source/known-recipe evidence only with own profession open; compare output identity and unknown-source states. |
| B12 | Suggested restock targets | NOT RUN | Inspect/edit/reject restock proposals using retained delivery proxy, unknown consumption and real kit-child demand without duplication. Verify unknown/variable/mismatched recipe evidence blocks exact restock/ingredient quantities; source-client context is reported observation, not independent server-build proof. |
| C01 | Explicit WoW calendar-copy status | NOT RUN | Run foundation native calendar-copy evidence cases; draft is not publication and attendee snapshot expiry remains visible. |
| C02 | Organizer/viewer time-zone preview | NOT RUN | Compare same instant in local/server/organizer views across two time zones including a known DST boundary; record OS/client offsets. |
| C03 | Inline signup-source conflicts | NOT RUN | Compare explicitly refreshed native attendees with EPU/Discord response sources; conflicting or expired evidence remains visible. |
| C04 | Calendar edit/cancellation difference review | NOT RUN | On an approved disposable event compare title/date/cancel differences; review does not publish/edit the native copy. |
| C05 | Clearer waitlist and role changes | NOT RUN | Observe slots/roles/going/tentative/waitlist in list and detail cards after real responses; no duplicate participant. |
| C06 | Actionable personal event preparation | NOT RUN | Open preparation from actual event; missing/unknown/carried and recorded-bank evidence open the right existing tools. |
| C07 | Relevant reminders with event snooze | NOT RUN | Inspect one relevant upcoming event, snooze/pause and change character; verify quiet-hour routing and no repeated revision alert. |
| C08 | Guide coverage and uncertainty labels | NOT RUN | Open class/spec/level/profession-relevant guides and private bookmarks; coverage and source uncertainty stay visible. |
| C09 | Optional Questie/Attune readiness adapters | NOT RUN | 0.46.0: execute docs/quest-evidence-live-checks.md for native/Questie evidence and pinned Attune read-only current-character reports; no automatic readiness or inferred chain mapping. |
| C10 | Mentor/learner matching | NOT RUN | Use two consenting test profiles; explicit mentor/learner opt-in, withdrawal, expiry and language/topic matching; no automatic contact. |
| C11 | Event-time availability polls | NOT RUN | Use upgraded consenting peers; availability stays separate from signup, explicit finalization one canonical event; test mixed versions as unsupported. |
| C12 | Casual-session planner | NOT RUN | Choose each time budget and actual card destination; private relevance must match toon state, with no claimed guaranteed XP/gold/timing. |
| D01 | Distinguish market demand from personal sales | NOT RUN | Compare market demand labels with personal-sales records; no market-wide sell-through inferred from estimated daily units. |
| D02 | Evidence and freshness per metric | NOT RUN | Record optional source versions and per-metric age/basis; unknown numerator/window remains unknown. |
| D03 | Export/back up permanent gold summaries | NOT RUN | Export known summaries, inspect CSV scope/precision, preserve originals; recovery uses separate verified private backup rehearsal. |
| D04 | Historical navigation in gold graphs | NOT RUN | Navigate daily/weekly/monthly archive boundaries; hover/click known amounts; coarse summaries never imply raw transaction precision. |
| D05 | Profit sensitivity and spending scenarios | NOT RUN | Review ingredient basis, auction cut and explicit scenario assumptions; adjust price/cost/demand without executing purchase. |
| D06 | Explain profitability recipe coverage | NOT RUN | Open each actual profession scan and inspect missing-output/unknown-price/recipe-count explanations; no false complete coverage. |
| D07 | Avoid inaccessible gathering locations | NOT RUN | Opt into a short safe route; skip/avoid/rejoin/stop; never guide across unsupported maps or inaccessible excluded coordinates. |
| D08 | Use measured session yield and travel time | NOT RUN | Observe opt-in real gathering session, pauses/travel/loot/source age; actual observations separate from forecast and no promised gold/hour. |
| D09 | Optional personal-sale evidence adapter | NOT RUN | Record supported Journalator version; explicit read only; personal sample/window/posting uncertainty must not become market sell-through. |
| D10 | Gathering data and route interoperability | NOT RUN | Review own EPU route export/import context and explicit apply where implemented; Routes adapter stays unsupported until verified contract. |
| D11 | Optional training-cost planner | NOT RUN | Observe trainer quotes on own character and supported optional estimate version; known/inactive/pet/unknown rows and totals remain accurate. |
| D12 | Guild supply contracts | NOT RUN | Use consenting disposable opt-in commitments; quantity/deadline changes do not reserve stock/pay automatically; completion needs officer evidence. With unknown craft ingredients, show no numeric supply suggestion, preserve typed quantities and explain the unresolved source; variable/optional recipes require manual crafter review. |
| E01 | Actionable helper update failures | NOT RUN | Run foundation exact packaged helper update/details/report/failure cases without bypassing security or running blocked binaries. |
| E02 | End-to-end sync progress | NOT RUN | Observe queued/staged/local-import/saved-export/upload/signed bot receipt as separate stages across chosen reloads; rejection is not success. |
| E03 | Versioned saved-data backups and restore rehearsal | NOT RUN | Quit disposable game normally; backup/verify/rehearse into new offline folder, preserve private paths and original files; no live restore. |
| E04 | Reload advice tied to pending work | NOT RUN | Observe pending work advice, snooze/pause and manual reload instructions; no forced reload and no suggestion that rereads disk live. |
| E05 | Versioned optional-addon capability contracts | NOT RUN | Record optional addon/version/contract readiness, absent/failing/quarantined case; missing adapter must leave standalone tools usable. |
| E06 | Recorded live-client smoke-test checklist | NOT RUN | Attach this exact candidate/package/environment result ledger with actual PASS/FAIL/NOT RUN and paired rollback evidence. |
| E07 | Concurrent/delayed multi-helper delivery tests | NOT RUN | Use isolated provider test folders and consenting helper accounts; record delayed/replayed/partial writes, recovery and duplicate prevention. |
| E08 | Current support and release instructions | NOT RUN | Follow packaged member/officer/helper instructions from a clean disposable install; links/control labels and provider instructions match. |
| E09 | Organizer helper-fleet overview | NOT RUN | Run explicit organizer report against approved evidence; unknown versions/offline/game imports remain unknown; no names/keys/paths in public output. |
| E10 | Volunteer connection setup wizard | NOT RUN | Preview an isolated connection, explicitly create/rotate/revoke only that disposable scope; folder access never grants officer rights. |
| E11 | Opt-in pilot release channel | NOT RUN | Use exact retained pilot package hashes, explicit local opt-in and verified rollback; stable must exclude prerelease and promotion must not rebuild. |
| E12 | Evaluate an always-on bot host | NOT RUN | Review current sourced costs/OS/provider/OAuth/single-writer/restore assumptions; this is documentary review, not a hosting deployment. |

## Recording and stopping

One row per tested environment and subcase is required when coverage differs. Attach private screenshot/log references after redaction; no account paths, tokens, character location history or helper keys in public evidence. A newly observed Lua/secret-value/protected-action failure, wrong quantity/recipient, unexpected stock/gold mutation or false success is FAIL and stops that path. Preserve the fixture and use the foundation rollback instructions. Do not work around a protection or security block to turn a row green.

The release owner must select an explicitly versioned required-check profile for the actual source modules and bind the reviewed record to exact pilot artifacts. A foundation-only profile is not evidence that later roadmap features passed. A checklist document, simulated GUI and source review alone cannot satisfy live gates.

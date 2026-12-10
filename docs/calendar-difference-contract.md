# C04 calendar difference-review backend contract

Candidate backend only; the shared UI owner must render its checklist and explicit review button before C04 is complete. No native calendar write API, publication, invitation or cancellation is added.

## API

`ns.EventCalendarDifferences(eventID)` returns a fresh read-only report, or nil for an unknown EPU event. `fields` contains title, server date/time (using the current observed realm offset), copied details and, for cancelled EPU events, a separate cancellation task. Each field contains `label`, `expected`, `observed`, and `state` (`matches`, `different`, `unverified`, or `manual`). The report includes `outstanding`, `needsReview`, `reviewed`, `canReview`, `sessionOnly`, last native-observation `at`/`ageSeconds`, `openObserved`, `action` and `limitation`.

The last observed native fields are retained only in this client session. A matching saved guild calendar event must identify the correct creator and retain this event's EPU marker. Create-mode drafts, unmarked events and other creators provide no review evidence. Closing a native event preserves its old observation; it does not prove the event still exists. Missing realm time makes that field unverified rather than inventing a conversion.

`ns.AcknowledgeCalendarReview(eventID)` succeeds only for the organizing character while the marked saved native event is open. The UI must call it only after an explicit user action. It records a local fingerprint of the expected and observed fields, not a shared event flag. Subsequent EPU edits or changed observed native fields invalidate the receipt. Once a difference has been observed, merely rereading corrected fields does not replace explicit review.

Acknowledgement does not eliminate outstanding field differences. In particular, EPU cancellation never proves WoW cancellation; its checklist remains a manual task even after review. A missing/deleted native event cannot be verified from silence. The API does not provide an automatic override claiming cancellation succeeded.

## UI integration

The event-calendar details pane can show `action`, each field label/state and its expected/observed values, local observation age, then an enabled **I reviewed both copies** action only when `canReview` is true. After acknowledgement, label it **Reviewed; differences remain** when `outstanding > 0`; do not display a success/publication/cancellation checkmark. Offer the existing Open WoW calendar and copy-field controls for manual corrections. Keep the realm-current-offset limitation visible.

## Verification

`tests/test_calendar_differences.py` covers actionable title/time/details changes, unknown/draft/wrong-creator/unmarked evidence, line endings, receipt invalidation, explicit review requirement, session privacy, closed-event observation age, unavailable realm clocks, cancellation separation and zero native writes. Existing calendar/copy-status/signup/workflow tests are required. These are isolated fixtures; live WoW verification is not performed.

## Integrated comparison view (2026-12-10 candidate)

The dedicated WoW-calendar pane now renders the field checklist, expected/observed differences, manual cancellation task, local review status and organizer-only explicit review button. Actual button tests verify that acknowledgement does not clear real differences and never invokes native write APIs. Live calendar behavior and reading layout remain pending.

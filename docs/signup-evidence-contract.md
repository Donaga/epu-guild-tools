# C03 signup evidence backend contract

This candidate prepares participant-level explanations for the shared event UI owner. It does not change response precedence, calendar refresh permissions, bridge imports or shared schemas. UI integration and live checks are required before C03 is complete.

## Read-only APIs

`ns.CalendarSignupEvidence(eventID)` returns session-local `state` (`missing`, `fresh`, `expired`, `mismatch`), `at`, `ageSeconds`, `expiresAfterSeconds` (180), `expiresInSeconds`, `signatureMatches`, `sessionOnly`, and copies of observed native rows. `at` uses `GetTime`, not a portable wall timestamp. An expired/mismatched record grants no current attendance authority. Mutating returned rows cannot mutate the actual snapshot.

`ns.SignupReconciliation(eventID)` preserves its first two return values (rows, fresh snapshot) and adds evidence as the third. Each participant row now includes `effectiveState`, `effectiveSource`, `nativeStatus`, `nativeAgeSeconds`, `nativeExpiresInSeconds` and `roleSource`. A fresh WoW response still wins over the current imported/in-game response; EPU role and note still carry through. `conflict` describes a current disagreement. Expired native history appears in `lastCalendar` and `observedConflict`; it is never counted as a current response. A native snapshot whose title/start signature changed does not contribute old native-only participants.

`ns.SignupEvidenceText(row)` produces one participant explanation stating which response wins, any disagreement, native snapshot age/expiry or reason it is unavailable, retained EPU role/note provenance, and a staged response awaiting import. The caller should render this directly below the existing participant row in the event card. It can also use the same text in the source-review screen. Recompute on refresh; these labels are not a live network poll.

Locally staged Discord imports remain visible only to officers/approved helpers. Newest pending selection uses timestamp, revision and ID for deterministic tie-breaking instead of inbox order. A staged entry never becomes the effective response until the existing importer accepts it. Data still on Discord and not staged locally remains unknown.

## Verification and limits

`tests/test_signup_evidence.py` covers actual linked native snapshot capture, precedence parity, conflict, role/note source, exact 180-second expiry, historical-only native rows, changed-event invalidation, defensive copies, non-mutation of shared records, staged import ordering/handled/stale/foreign-guild filters and ordinary-member privacy. Existing activity/calendar/workflow/event regressions remain required.

No actual WoW calendar or internet Discord queue was read. This adds UI-facing evidence to existing snapshots; it does not complete the full E02 end-to-end sync timeline or add new central Discord receipts.

## Integrated participant view (2026-12-10 candidate)

The normal event pane now renders per-participant winner/source evidence and warns when the native attendee snapshot expired or refers to changed event details. Simulation tests cover actual rendered participant text and ordinary-member pending-import privacy. Live WoW/native-calendar validation remains pending.

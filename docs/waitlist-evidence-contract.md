# C05 waitlist evidence and ordering

This candidate gives EPU's existing manual confirmation model a deterministic queue and participant explanations. It does not add auto-promotion, change confirmation permissions, or introduce timestamps/fields into the shared response schema.

`ns.EventWaitlistEvidence(eventID)` returns EPU/imported participant evidence for events with explicit Tank/Healer/DPS place counts. `ns.EventWaitlistText(row)` formats a participant explanation. Rows include confirmation/waitlist state, global `position`, per-role `rolePosition`, current response timestamp, source, role capacity/confirmed count/open slots, and the reason a previous confirmation no longer applies.

Queue policy is **current EPU response timestamp, then full character name**. Existing data has no immutable initial-signup timestamp. Updating a response may move its queue position; the UI and Discord card say so. Position is an ordering aid, not a reservation. Open slots do not automatically confirm anyone. Only the existing organizing-character confirmation action assigns a place, with existing per-role capacity validation.

A confirmation matches one exact response timestamp and role. Changing roles releases that confirmation and requires organizer confirmation of the new role. Updating the same-role response also requires reconfirmation, matching the existing model. Declined/tentative responses do not have waitlist positions. Stale confirmation records are not counted as current occupied slots by evidence; existing confirmation actions prune them before validating capacity.

Python `event_sync.waitlist_evidence(event, responses)` and `waitlist_text(row)` implement the same model. Discord cards now show queue position/reasons and the ordering policy. The existing card footer continues to state that native WoW attendee snapshots are not included. Pending internet/helper responses are not silently queued or confirmed.

UI owner: index `ns.EventWaitlistEvidence(key)` by participant name and render `ns.EventWaitlistText(row)` under existing EPU response/place rows. Label it **EPU place**; do not imply it overrides a fresh native calendar decline. Keep C03 source evidence visible. Native-only signups have no EPU reserved place and require an EPU response before organizer confirmation.

`tests/test_event_waitlist.py` checks actual organizer confirmation/overbooking rejection, deterministic ties/per-role queues, role changes, response edits, no promotion, Lua/Python exact field/text parity, read-only records and actual Discord card content. Existing event and community/calendar/workflow suites remain required. No live Discord messages or client calendar actions are sent by these tests.

## Player UI integration

The event participant pane now renders `EPU place:` evidence below response-source evidence. Unknown/zero-capacity roles show their blocker. This does not let an EPU place override fresh native-calendar attendance. Three additional actual-rendering checks pass. Live WoW/card visual verification remains NOT RUN.

## Shared UI validation

Root integrated the participant evidence and actual controls. Full combined suite: **3,239 checks passed in 148 seconds**. EPU place labels, zero-capacity blockers and retained response-source text are exercised through the real event pane. Live tests remain NOT RUN; nothing sent to Discord or the native calendar.

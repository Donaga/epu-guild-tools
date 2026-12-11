# C02 time conversion backend contract

This candidate adds conversion/preview APIs. The shared UI owner must wire the event form before C02 is considered complete. No live client or Discord command deployment has been performed.

## Addon APIs

- `ns.EventLocalChoices(text)` returns a status and sorted epoch choices. Status is `unique`, `ambiguous`, `gap`, or `invalid`. Input remains the computer's local wall time (`YYYY-MM-DD HH:MM`). The implementation observes nearby host timezone offsets and validates every candidate by formatting it back to the supplied wall clock. It does not bundle timezone rules or guess realm DST.
- `ns.ParseEventLocal(text, occurrence)` preserves its single epoch/nil return. Unique times work as before. A repeated clock time requires explicit `earlier` or `later`; missing/unknown choices return nil. Nonexistent times remain rejected.
- `ns.EventTimePreview(epoch)` returns `instant`, `viewerLocal`, `utc`, `server`, `serverBasis`, and optional `serverOffset`. Realm time uses the current realm-offset observation and is explicitly not a promise about the offset at a future date.

Form integration: get choices before save, show gap/invalid explanations, and offer both overlap occurrences labelled with UTC. Reset the choice when the wall-clock text changes. An existing event may retain its known occurrence when its exact stored epoch matches a choice; a new event must not receive an automatic overlap choice. The date picker itself must not substitute a normalized instant for a nonexistent wall time.

## Companion APIs

- Existing `event_start(text, named_zone, occurrence='')` retains gap/overlap rejection by default. Explicit `earlier`/`later` choices resolve overlaps. Explicit numeric-offset input remains available.
- `event_time_preview(instant, organizer_zone, viewer_zone, server_offset=None)` derives organizer/viewer clocks, their effective offsets, UTC, and an optional current-offset realm preview from the same instant. Named zones must be valid IANA names. No event fields, bridge protocol, server copies or signup data are mutated.

The Discord command currently uses its existing named-zone conversion and explicit-offset overlap workflow. This backend does not add a second Discord confirmation interaction or claim it does.

## Verification

`tests/test_event_time_preview.py` uses real IANA rules through isolated Python adapters for the Lua time/date APIs, independent of the host PC timezone. It covers US spring gaps/fall overlaps, explicit choices, Lord Howe half-hour DST, Kathmandu quarter-hour offsets, viewer date boundaries, exact Discord/addon epoch parity, unknown zones, invalid instants and observed realm-offset validation. These are conversion fixtures, not live WoW API verification.

Existing community and Discord event suites remain required. Live checks must confirm the actual client exposes matching local `time`/`date` semantics, the form visibly resolves overlap choices, no other calendar copy changes its instant, and narrow-window/large-font previews remain readable.

## Integrated form (2026-12-10 candidate)

The EPU event form now shows viewer-local, UTC and observed-offset server previews. Repeated times show both UTC options and require explicit Earlier/Later selection. Editing the start clears that selection; editing an existing event retains an exact matching stored occurrence. Nonexistent local times explain the clock-change gap and cannot save. Actual button/form simulation tests pass. Live host/client timezone and layout validation remain pending.

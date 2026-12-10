# Relevant event reminders and per-event snooze (C07 candidate)

**Implemented candidate, not released.** Event details now include private
Snooze 5m/10m/30m and Cancel snooze controls. They affect only this character's
reminders for that event, not signups, followed updates, other events, guild
permissions or Discord. The controls update their own status without repainting
or discarding an unfinished signup note.

## What a reminder can honestly say

Starting-soon reminders use currently recorded EPU responses and C05 place
evidence:

- **Interest:** followed event, Tentative/Going without a confirmed EPU place,
  or a full/unsupported-role EPU waitlist. Interest is not a reservation.
- **Confirmed EPU place:** the organiser's confirmation matches this exact EPU
  response timestamp and role. It does not imply a confirmed WoW calendar place.
- **Role needs review:** the organiser sees actual unconfirmed EPU role slots;
  a waitlisted participant can see an open slot for their requested role while
  remaining unconfirmed. No automatic promotion, invitation or role selection.

Declined EPU responses suppress reminders even if the event is still followed.
A fresh matching native calendar decline also suppresses a reminder; an expired
or absent native snapshot is not treated as current evidence. Cancelled, started,
invalid-time and organiser-left events stop reminding. Unfollowed events without
an own Going/Tentative EPU response do not remind. These checks apply again to
queued reminders, not just the periodic reminder scan.

Queued text is refreshed from current EPU evidence before display, so an edited
response cannot leave a queued message falsely claiming a current confirmed
place. A queued reminder for an older event start is dropped instead of being
relabelled as the new time's reminder phase. Already displayed/historical notices
are observations from their delivery time; this does not erase prior digest data.

## Snooze, quiet hours and delivery identity

- The ordinary starting-soon revision remains `reminder:<event.starts>`, shared
  with A05 deduplication. It is delivered at most once per retained starting-soon
  marker; generic dedup history trimming does not replay it.
- A snooze **before** the first reminder delays that ordinary revision. It does
  not invent an extra reminder or automatically follow the event.
- Explicitly snoozing **after** a handled reminder requests one later reminder,
  with a stable, user-created `reminder:<starts>:snooze:<serial>:<until>` phase.
  It does not repeat every timer tick. Cancelling that snooze cancels the extra
  reminder and does not replay the original already-handled reminder.
- Snoozes for an old start time are discarded after rescheduling. A genuinely
  new, unhandled start has its own ordinary phase. Returning to a previously
  handled start does not promise another automatic alert; explicit snooze can
  request one while it is still future.
- No reminder fires after event start, even if the snooze deadline is later.
  Cancellation/decline removes pending snoozes. Periodic checks run on the existing
  roughly 30-second cadence, not an exact alarm guarantee.
- Post/category/global Off and the addon popup switch do not consume an initial
  reminder marker. Quiet hours route an eligible reminder to Catch-up. Ending
  quiet hours does not turn that already-digested revision into a new popup.
- Only `reminders` + `event` contexts use this pause. Followed-event update alerts
  and future non-event reload-advice contexts keep their own policies.

## Extension APIs

- `EventReminderEvidence(eventID, now)` returns eligibility/reason, an EPU-only
  interest/confirmation/role explanation, starting-soon revision, and snooze state.
- `SnoozeEventReminder(eventID, minutes)` accepts an integer 1–120 for a future
  scheduled event; it changes private per-character/guild reminder state only.
- `CancelEventReminderSnooze(eventID)` removes that event's pause.
- `EventReminderStatus(eventID)` supplies the short inline control label.
- `CheckEventReminders()` replaces the old implementation through the existing
  dynamic timer hook. It does not publish shared records or change responses.

Personal snooze/serial fields live in the existing character/guild community
preferences. No shared schema or companion protocol is changed. The reminder
policy wrapper preserves A05 permission/mute precedence and supplies fixed safe
snooze/inactive explanations to its payload-free session audit. C05 backend
commits are prerequisites; native calendar attendee state is not reclassified as
an EPU reserved place.

## Validation

30 new simulation checks exercise actual notices/digest, interest/confirmed/role
labels, decline/cancel/past/native decline, follow/mute/popup controls, initial and
post-delivery snoozes, quiet-hour resume, rescheduling, queued state changes,
actual event controls, preserved signup draft, private state and no guild actions.
Existing A05 notification, C05 waitlist, community and UI regressions remain
required. No live WoW layout, sounds or native calendar action was exercised.

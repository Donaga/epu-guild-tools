# Reload advice from recorded work only (E04 candidate)

**Implemented candidate, not released.** `/epu reloadadvice`, or **Sync save/reload
advice** in notification settings/Why alerts go here, opens a read-only summary.
It never calls ReloadUI, retries an import, sends a guild message or changes a
connection. The page provides the literal `/reload` text for manual copying.

## Observable stages and limits

WoW cannot inspect a newly written Inbox.lua while already logged in. This
candidate therefore does **not** announce new files/actions on disk, know whether
the helper/bot is running, or verify cloud/Discord delivery.

It can explain two existing in-memory observations:

- **Save observed memory:** selected bridge-relevant guild records were observed
  in local delta publications or actually changed before/after an accepted merge,
  or a loaded inbox handling receipt changed. A local publication attempt is not
  delivery proof and is not a disk comparison. Reload/logout would save the
  current SavedVariables; the companion's need/read/receipt remains unknown.
- **Loaded inbox waiting:** eligible entries are **already loaded** into game
  memory but not handled. The message explicitly recommends reviewing Discord
  tools first: item information, bank catalog, guild sync or permissions can be
  blockers. Reload retries startup processing but is not a guaranteed fix.

Handled receipts can represent discarded/stale/rejected actions, not successful
application. They are not labelled completed requests or Discord delivery.
Unknown/unsupported kinds and stale/wrong-guild helper entries are not advertised
as pending imports. A helper-only character is not prompted to import officer-only
actions. A disabled inbox addon gets setup guidance rather than a reload nag.

The observer covers requests, donations, bank snapshots, needs/policy, news,
projects, activities, events/responses, run requests/interest, invite
requests/outcomes and Discord-link claims. It does not track every addon setting
or all guild data. Outgoing full-sync/relay retransmissions, ephemeral messages,
private UI preference changes and unchanged incoming merges do not count as new
observations. Tracking is bounded to 1,000 distinct records/receipts, with
additional observations explicitly labelled uncounted. No whole guild database
snapshot is generated on each timer check.

## Advice eligibility and timing

Only a current officer or approved sync helper with a **loaded local bridge
source** receives proactive advice. A normal member gets no local queue counts
or private advice content. Approval alone, without any loaded local inbox
source, is not proof that a companion connection exists or runs on this PC.

Advice waits for at least five minutes of **observed pending age**, checked on a
roughly 30-second timer. This is not the original post's age, file modification
age or time since the last disk save. At most one advice revision is routed per
guild/session unless the user explicitly requests another through snooze/resume.

- No fresh advice is submitted during combat. Advice queued before combat is
  quietly retained in Catch-up instead of becoming a popup/sound interruption.
- Global/category modes, post mutes, quiet hours and the addon popup switch apply.
  Quiet/Digest delivery is not replayed as a popup when quiet hours end.
- **Snooze advice 10m/30m** requests one later check for the same still-known work;
  it replaces a session pause. **Pause for session** stops advice. **Resume
  advice** clears that pause/snooze and uses normal age/routing rules.
- Snooze, pause, observations and advisory delivery markers are session-local.
  No shared data, saved helper configuration, permissions or user presets change.
  Reload starts a new session; it does not prove a companion imported/exported
  anything successfully.

The only command shown is `/reload`. The user chooses when to type it or log out
normally. This candidate does not force a reload, auto-send chat, promise a safe
moment to interrupt gameplay, or invoke the existing legacy Officer-page reload
button.

## Extension contract

`ReloadAdviceSnapshot()` returns counts, observed age, current stage, session
snooze/pause/delivery state, a stable advisory revision and `unseenDisk='unknown'`.
It exposes no action IDs, message bodies, player names, connection secrets or file
paths. The snapshot is suitable for read-only inline status; it is not an end-to-
end transfer receipt.

`CheckReloadAdvice()` performs the guarded advisory check.
`SnoozeReloadAdvice(minutes)` accepts 1–120 integer minutes for an eligible local
bridge context. `PauseReloadAdvice(true/false)` changes session advice only.
The notification category is `reload`, kind `reloadadvice`, key `current`; A05's
canonical identity handles duplicates. The opener only opens the advice page.

The observer delegates the original Send/Merge/ProcessInbox functions and does
not change their payloads, trust/validation, import policy or return behavior.
No shared schema or companion protocol is introduced.

## Validation

32 new simulation checks drive real local-publication/merge/inbox handling,
retransmission exclusion, threshold/dedup, combat/quiet behavior, snooze/resume,
actual UI controls, role-safe counts/content, stale/wrong-guild entries, receipt
uncertainty and zero reload/guild actions from the checker. Existing notification,
community and shared-bridge regressions pass. No live gameplay, installed helper,
private files, Discord send or actual reload was exercised.

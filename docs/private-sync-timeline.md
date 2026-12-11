# E02 private in-game timeline

Stacked on signed receipt candidate `d56acc7` / PR178. Open `/epu timeline`, call `ns.OpenSyncTimeline()`, or choose **Private sync timeline** from notification routing / save-reload advice details. The independent window does not alter the shared main UI. Root can add a small Sync-page launcher by calling `ns.OpenSyncTimeline`; no settings or action dispatch is needed.

The window shows only the current officer/helper character's guild-scoped private observations: local EPU record application, helper-reported local upload, helper-reported bot observation receipt, and explicitly unknown external completion. Five rows per page reuse a fixed widget pool; scanning is bounded to 400 saved rows / 200 displayed records. Refresh rereads loaded memory only. Guild/roster and debounced data changes refresh an open window so permission loss clears private rows. Buttons never reload, import, mail, invite, publish a calendar event or send anything. No public guild health, source note, name, ID, path, signing key or digest appears in the window.

## What is known and when

Local application comes directly from the private importer recorder in the current SavedVariables memory. It means only that EPU data changed; no-change/rejected/pending/partial/unknown remain distinct. The two companion phases require exact observation correlation from separately loaded metadata. Missing metadata, legacy writers, a different character/guild, expired/future data, secret values, unknown fields, duplicate reports or a changed observation all leave those phases unknown.

The helper validates the current signed bot feed, matches a bot receipt against its exact prior submitted bundle and approved scope, then writes a bounded sanitized **non-action** `EPUGuildInboxDrop.importEvidence` metadata object. Its v1 shape is `{v,guild,character,written,upload_sequence,submitted,actions}`; actions carry the fixed observation fields and optional `bot_received`. Officer-only observations are omitted without the current signed officer connection scope. Source notes and arbitrary private fields are projected away.

The addon's Lua environment does **not** have the helper signing key and cannot independently verify the source signature. Therefore the window says **helper reports** a local upload / bot receipt, never independently authenticated or tamper-proof. A local-file editor can forge a report; these phases are advisory and never confer permission or become action-processing receipts. The cryptographic connection verification happened in the helper before it wrote the carrier. Physical mail, invitation, native calendar publication and Discord delivery remain unknown.

WoW reads this carrier only when the inbox addon loads at startup/reload. Writing the file while WoW runs does not update the window. There is no file watcher, force reload or invented indication of new unseen disk data. After an upload and bot round trip, another normal helper staging pass writes the report; a later player-chosen startup/reload makes it visible. The report timestamp is distinct from the local importer observation timestamp. Raw metadata is not copied into shared guild sync or persisted as a new history store; the existing private local history retains its own 200-record/30-day limits.

## Compatibility and overwrite behavior

`epu_core.inbox_drop_text` / `write_inbox_files` take an optional `import_evidence` argument. Existing callers retain their old action/chat behavior; `read_inbox_drop` still returns entries only. The helper writes metadata outside the action array, so it cannot be imported or acknowledged as an action. The older legacy Inbox.lua fallback receives actions/chat as before and no companion evidence: its timeline phases stay unknown. Another bot/helper writer that lacks this metadata may overwrite it; the result is conservative unknown on the next load, not a copied-forward stale claim. This is a loaded report, not a durable cross-client receipt archive.

Unsupported/future private observation schema versions are preserved unchanged; the optional recorder stays unavailable rather than replacing them, and original inbox processing continues.

New addon TOC files require a full game restart when eventually deployed. This candidate does not update installed files or live helper folders.

## Validation

`tests/test_sync_timeline.py` exercises real slash/window/navigation/refresh callbacks, fixed frame reuse, permission-loss redaction, actual importer data, exact companion matching, wrong character/guild/state/future/unknown/secret report rejection, source bounds, non-action carrier serialization, no running-memory change from disk writes, explicit simulated startup loading, invalid/missing/disabled metadata and no reload/chat sends. Existing inbox-addon and signed-receipt regression suites pass with the carrier change. Live visual layout, actual current-client roster timing and volunteer/game/Discord end-to-end testing remain NOT RUN; passing fixtures are not a live deployment gate.

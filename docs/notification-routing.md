# Notification routing and cross-feature deduplication (A05 candidate)

**Implemented candidate, not released.** Notification settings and presets now
link to **Why alerts go here**. The read-only details show current per-category
routing, permission/mute/quiet-hour reasons, the separate popup/sound switches,
and the last ten decisions from a bounded, session-only audit.

The existing personal settings remain character/guild scoped. No shared schema,
companion protocol, Discord message, automatic invite or reload is introduced.
No settings are migrated on login.

## Routing precedence

1. Guild-invite notices require the game's invite permission, including when an
   internal producer labels the notice under a different category.
2. An explicit post mute suppresses that post.
3. Global Off, then category Off, suppress delivery.
4. Global Digest, category Digest, local quiet hours and catch-up sync route to
   the personal Catch-up digest, in that explanation order.
5. Otherwise the policy allows instant delivery. The separate addon popup switch
   can still disable popup/chat delivery, and sound can be independently muted.
   Persistent bubbles and explicit News reading retain their own controls.

The existing visible Organiser preset promised digest except instant event
notices, but global Digest prevented its instant category override from working.
**Explicitly choosing Organiser** now uses global Instant with existing
categories set to Digest except events/reminders. Quiet hours, post mutes,
bookmarks and sharing preferences remain intact. Quiet/Social keep their existing
behavior. Previously saved selections are not silently rewritten.

## One accepted item revision, one actionable alert

Producers pass a stable `kind`, `key` and `revision` to `ns.Notify` or
`ns.QueueCommunityNotice`. Deduplication uses all three, independent of category,
so an event update reported by both the activity and followed-event features
cannot produce two actionable toasts/digest entries. A replay of an older
revision after a newer one is also suppressed while retained in dedup history.

The existing `seen` map remains bounded to 500 records; digest entries remain
bounded to 100. Old category-prefixed dedup records are recognized without a
migration. Digest keys remain compatible with existing Catch-up UI. This is
bounded deduplication, not an indefinite exactly-once delivery guarantee.
An Off category does not consume another producer's eligible revision.
Distinct event responses or reminder phases must use distinct revisions.
The existing separate event-start reminder marker still protects reminders when
generic history is trimmed.

Muted/off notices are not stored as digest content. The new session audit holds
at most 30 fixed routing records (category, policy, reason and time), with **no
message/title, person name, item/post key or connection data**. It is neither
saved nor shared. Historical digest entries created before a later mute remain
subject to existing Catch-up handling; this candidate does not purge history.

## APIs and extension hooks

- `NotificationPolicy(category, key, kind)` keeps its original string return.
- `NotificationPolicyDetails(category, key, kind)` returns policy, stable reason,
  human-readable message, category, toastEnabled and sound. Read it to explain
  preferences; it does not send an alert or reserve a revision.
- `NotificationRoutingHistory()` returns detached, payload-free records for this
  session/guild. Decisions blocked before personal routing may not appear.
- `RoutePersonalNotice` remains the routing gate used by Notify. Its return is
  whether instant delivery may proceed. `replay` is reserved for existing internal
  queue deferral; feature producers must not use it to bypass deduplication.

**E04 reload advice:** derive a stable revision from the pending import/export
batch and connection stage, not the current time. Use the same kind/key/revision
across producers for the same advice. Check combat, snooze and pending-work
validity before submitting the notice. Provide an explicit safe opener; the
existing generic opener does not know a new `reload` kind. Routing is not
permission to force ReloadUI or to claim a batch was applied.

**C07 event reminders:** use kind `event`, key equal to the event ID, and reuse
`"reminder:" .. event.starts` for the current starting-soon reminder so it
coordinates with the existing producer. A genuinely different reminder phase
needs an explicit stable phase revision. Do not encode each check's current time
as a new revision. The ordinary event opener already handles an event context.

## Validation and limits

28 new Lua simulation checks cover actual Notify delivery, cross-source and late
revision suppression, distinct reminders, digest behavior, category/post/global
precedence, quiet hours, catch-up, malformed preferences, explicit preset versus
login behavior, actual UI navigation, legacy dedup, forced overflow deferral,
permission-safe audit content and zero guild actions. Existing community (63)
and workflow (38) suites pass.

No live WoW layout or client alert/sound behavior has been validated. This does
not detect unseen game/Discord updates, automatically follow posts, change guild
permissions, send external messages or provide an end-to-end sync receipt.

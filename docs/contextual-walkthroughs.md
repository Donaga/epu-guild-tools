# Contextual walkthroughs (A12 candidate)

Open `/epu walkthrough`, or use **Request walkthrough**, **Recipient walkthrough**, **Signup walkthrough** or **Delivery walkthrough** inside the existing relevant details pane. The guide is a small movable window: drag it beside the main addon while using the real controls.

The current candidate provides three lessons:

- **Request and recipient:** choose a requestable Bank item, inspect quantity and the full Mail to character, explicitly acknowledge that review, create the request using the real Request button, then inspect its saved status. Existing/late historical requests are not mistaken for new submissions.
- **Event signup:** open the actual event, choose role/response with its real controls, and optionally inspect the linked native calendar. Only a fresh matching native attendee observation satisfies that optional check; an EPU signup does not prove Discord/native state agrees.
- **Bank delivery review:** available only to current bank managers, for approved bank requests. Review the real request and combined preview, use the real Prepare draft control manually, then explicitly review actual recipient/quantities/postage in the existing draft pane. The guide never prepares attachments or sends mail.

## What progress means

The window observes real panels and existing records once a second while visible, or when **Refresh evidence** is clicked. Observed/reviewed means the specific displayed evidence exists; it does not claim an item was delivered, received, imported from Discord, or published to a calendar. Opening a panel alone does not create a request, sign up, prepare mail or mark delivery complete.

Recipient and actual-draft review require explicit **I checked this** actions while the corresponding real controls are present. Those acknowledgements are bound to the current recipient/quantity/draft evidence and revert when it changes. Native attendee evidence expires normally and does not remain marked observed after expiry.

**Skip** marks an explanation skipped without inventing a successful outcome. **Dismiss guide** closes it. Private character SavedVariables remember only static guide/step IDs and dismissed/skipped flags; they contain no request/event IDs, participant names, item selections, notes, account links or helper secrets. Actual context/evidence remains session-local and must be checked again. Unknown future progress formats are preserved; skipping can still be session-local.

## Boundaries

Actions are fixed navigation choices bound to the current character, guild, visible guide and real source context. Cancelled/ended/changed requests or events, revoked bank permissions, changed characters/recipients and stale or hidden callbacks cannot continue the old action. No arbitrary command or supplied target is executed from public report tables.

The guide never clicks Request, Going, Prepare draft, Send, Invite or Reload for the player. No guild/Discord messages, shared schema changes or helper connection edits are added. It reuses four fixed UI rows; repeated evidence refresh does not allocate more widgets.

The helper limitation stays visible: internet Discord updates are not live game data and may require a helper login or `/reload`, followed by guild sync. Reload is never forced. This candidate does **not** provide a standalone companion-program health walkthrough or complete the remaining E02 end-to-end receipt work; it does not invent a cloud/import success signal.

## Validation

`tests/test_walkthroughs.py` uses actual composer/alt-recipient/Request, event Going/native refresh, and combined draft preparation/review callbacks as separate player actions. It checks proof distinctions, stale/cancelled/permission/character/hidden contexts, private progress exclusion, native expiry, future-format preservation, zero automated sends, and zero widget growth after 30 refreshes. Existing Today/community/workflow suites remain required.

Live WoW visuals, client taint/native-calendar behavior and large fonts are unverified. Two new TOC files require a full game restart after eventual installation. No release or deployment is performed.

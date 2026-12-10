# Today dashboard (A10 candidate)

Open `/epu today` for a short list of current-character work. The window shows six cards per page, at most 24 cards, and an honest total when more tasks exist. One card from each available workflow is kept visible before remaining places are filled, so a large request backlog cannot hide every upcoming event or personal material target.

Each card explains **why it is relevant**, **where its evidence came from/how old it is**, and an **Open** action. Open always rechecks current records and permissions; it navigates to the existing workflow rather than taking the action for you.

## Included evidence

- **Requests:** active, undelivered requests made by this character, addressed to this character, or assigned to this character as crafter. Authorized bank managers also see bank review work. Other craft assignments do not become generic officer tasks. Cards omit request notes and use the existing stock-provenance helper.
- **Upcoming events:** organized or joined Going/Tentative activities starting within 24 hours, or still in progress. The current response uses the existing combined/native-source logic. Native calendar copy status remains this client's local observation, not publication proof. Known supported dungeons open the existing preparation checklist; unsupported or missing preparation modules open the real event instead of a placeholder checklist.
- **Personal materials:** quantified remaining targets from this character's needed-mats record. Progress means tracked gains since adding, not a live inventory/bank total. Completed, removed and unquantified targets do not create deficit cards.
- **After-training spell ranks:** an actual current action-bar/spellbook comparison through the existing rank checker. Intentionally kept downranks are excluded. These cards do not invent unlearned trainer spells or claim trainer availability.

Requests disappear when cancelled/rejected/filled or their remaining quantity reaches zero. Material cards disappear when resolved or removed. Signed-up event cards disappear when declined, cancelled or ended; merely opening a checklist is not proof that preparation is complete. Rank cards disappear when the actual bars are updated or the lower rank is deliberately kept.

## Action and privacy boundaries

Public cards contain only ID, title, relevance and evidence text. Their action receipts are private weak-key session records bound to character, guild, exact source revision/remaining state and current permission. Forged/mutated cards, changed requests, revoked bank permissions, switched characters and resolved tasks cannot use stale callbacks. Successful handles are one-shot navigation actions.

Opening a card never sends/approves a request, prepares/sends mail, confirms event places, trains/crafts, changes spell buttons, sends Discord/guild messages, or reloads WoW. Cards are not added to shared schemas, saved queues or helper payloads. Missing optional evidence produces no invented task; the empty state explicitly says available records may be incomplete.

The independent window reuses six fixed card controls; manual refresh and paging do not create more widgets after initialization. It adds no shared UI page or automatic recurring polling. Launcher integration can add the built-in `today` command.

## Verification and limits

`tests/test_today_tasks.py` covers member/bank-manager/crafter/recipient relevance, private-note exclusion, resolved and stale actions, forged/mutated handles, changed permissions/characters/revisions, actual request/event/preparation/material/rank navigation, missing optional preparation, actual learned-rank comparisons, no protected rank changes, actual paging, category visibility under a request backlog, no widget growth after 30 refreshes and no shared-record/message changes from building cards.

Live client visuals, large fonts, optional addon combinations and native calendar behavior have not been verified. New TOC files require a full WoW restart after eventual release. No deployment or release is performed by this candidate.

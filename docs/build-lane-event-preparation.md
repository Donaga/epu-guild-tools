# C06 personal event-preparation lane — 2026-12-10

Status: backend and navigation-hook candidate. Root-owned UI rendering and live checks remain outstanding. No schema/protocol changes, release, merge, deployment, or live actions.

- Base: `7098bf7`, branch `feat/roadmap-foundation`.
- Branch/worktree: `feat/event-preparation-evidence`, `C:/Users/Owner/.codex/worktrees/roadmap-event-preparation/epu-guild-tools`.
- Implementation head: `71bfe690d5d0f4b492fe5f866aa900a253d3b012` (later commits document validation and publication).
- Draft PR: [#138](https://github.com/Donaga/epu-guild-tools/pull/138), base `feat/roadmap-foundation`.
- B06 dependency: optional `BankItemLedger` contract from draft [#129](https://github.com/Donaga/epu-guild-tools/pull/129), head `12f3d6f83bd4839d284857e289d9dc151ac84e6e`; all six exact-head GitHub checks passed. Root must integrate B06 for supply stock breakdown. C06 without B06 deliberately omits bank availability.

## API and integration hooks for root

`ns.EventPreparation(eventID)` builds current-character steps for a scheduled event with an exact supported `DUNGEON_READINESS` match. Result: `event`, `eventRevision`, `who`, `generatedAt`, `supported`, `dungeon`, `steps`. Each step has stable `id`, `title`, textual `state`, `text`, `source`, optional `observedAt`, and `actions`. No saved preparation flags or revisions are added.

At the existing event Preparation/runprep surface, root should render these personal steps alongside any retained group overview. Display source and observation timestamp (or explicitly unknown), not just generation time. Retain caveats and show labels independent of color. Wrap/scroll long text and many request links. Do not turn a `recorded` state into a verified readiness checkmark.

On an explicit button click call `ns.OpenEventPreparationAction(eventID, step.id, action.id)`. It rebuilds current evidence and resolves only presently offered actions, returning false if obsolete. It opens existing item/recipe/request/quest details, personal tracker tabs, Readiness, or a catalog quest-giver waypoint. Cancelled/deleted events, completed requests, and an old dungeon's quest keys are rejected. No request is created, approved, sent, fulfilled or deducted. Waypoints are navigation hints, not movement automation. The Readiness action opens its existing dungeon tab; root may separately enhance that API to preselect the matched dungeon.

Supply rows expose `held`, `target`, `missing`, plus optional B06 `bank={physical,available,requested,reconciled,evidence}`. Display both carried shortage and bank provenance. The bank total is not an allocation, withdrawal permission, or current-character stock. Existing matching active bank/craft requests use the exact recipient; another alt's request is not treated as this character's. Recipe actions are offered only for an existing recipe index entry.

## Evidence limits

- Scope follows the existing exact dungeon catalog, not every raid/activity. Unsupported events remain unknown and link to activity details.
- Level range is suggested, not proof of eligibility. Key counts are current carried inventory; a historical readiness mark never overrides an absent current key. Shortcut/party key requirements retain their catalog text.
- Custom attunement records may have been manually marked. Absence is unknown; recorded marks show their original timestamp and do not establish verified completion.
- Quest catalog names often lack IDs or combine quests. Only one exact current log title match links to quest details. Complete log objectives mean ready to turn in, not completed attunement. Absent, ambiguous, unavailable, or unmatched entries remain unknown. Existing catalog giver waypoints remain available without inventing a quest ID or completion. Opposing-faction entries are excluded when player faction is known.
- Lockouts retain snapshot observation time and matching unexpired reset times. No matching record does not prove unsaved. The UI must show those times against the event start; this module does not declare compatibility across instance IDs/difficulties.
- Supply targets are existing personal consumable targets, not an invented event-specific kit. Inventory API failures, invalid values and secret values remain unknown. Current callbacks can open supply/craft workflows but never auto-request a shortage.

## Validation

- New C06 synthetic Lua 5.1 regressions: **32 PASS**. Includes evidence provenance, unavailable/secret inventory, unknown and ambiguous quests, stale readiness, recipient-filtered request links, absent B06, injected B06 contract, read-only snapshots, actual navigation callbacks and stale-action rejection.
- Additional actual-module composition smoke: loaded B06 implementation from its isolated worktree into a C06 simulator; physical 20 minus request remaining 5 produced available 15. **PASS**. Synthetic data only; not live UI validation.
- Guide registry check: **PASS**.
- Full regression suite: **3,100 checks PASS in 114 seconds**, including all 32 new C06 checks. Run with isolated official Python 3.12.8/Lua 5.1, UTF-8, and permission to create disposable Git fixtures. No private live data used. GitHub checks must be verified at the current head.
- Live WoW, native quest/lockout APIs, actual guild supplies, final rendered checklist and complete end-user workflow: **NOT RUN**.

C06 remains incomplete as a live user workflow until root integrates the renderer/actions and records client validation. Shared UI.lua, CommunityUI.lua, WorkflowTools.lua and navigation were not edited.

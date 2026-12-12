# C09 optional readiness adapters: source review and integration gates

> **Historical report.** Current released/partial/pending status is in the [December 12 ledger](roadmap-status-2026-12.md) and [follow-up](roadmap-follow-up-2026-12-12.md). Earlier candidate, unreleased, blocked and NOT RUN statements below describe their original inspection date, not the complete current product.


> Historical research snapshot. The later 0.46.0 candidate implements a narrower, explicitly requested read-only evidence viewer using Questie public callbacks and a version-pinned Attune internal-table adapter. See [current behavior and live checks](quest-evidence-live-checks.md). Automatic dungeon readiness mapping remains excluded; the public-contract-only decision below describes the earlier research scope.

Reviewed 2026-12-10. **Research-only candidate; no runtime adapter implemented.** C09 remains blocked on a supported completion contract/verified quest identity mapping and actual Forever validation. No external addon was installed, no private live data was read, and no catalog review date was changed.

## Dependencies inspected

- C06: `feat/event-preparation-evidence`, `1166b8f4b5099a4ba869b543bb8e28bb982d8e3a`, [PR #138](https://github.com/Donaga/epu-guild-tools/pull/138). `EventPreparation` is current-character, read-only evidence. Its catalog quest entries have names, sometimes broad instructions or combined quests; there is no verified quest-ID mapping. It only links a unique exact current quest-log match. Objectives done means ready to turn in, not attunement completed.
- E05: `feat/optional-market-contracts`, `95a9f3a2268ac57cc4bc34b940c96ca3a2bee895`, [PR #123](https://github.com/Donaga/epu-guild-tools/pull/123). `OptionalAddons.lua` has fixed, versioned contracts with guarded invocation, independent quarantine and deferred-failure handling. No Questie or Attune contract exists. Callable shape alone is not live compatibility.
- Research branch base: foundation `ebe06b9e28863b3e058a6b855b07ff331b51bd8c`. These dependency candidates were inspected in place, not copied/cherry-picked or modified here.

## Questie: what the primary source establishes

Pinned source: [Questie 7c7c3afea4e8b6f174b2b49254927664aef52c03](https://github.com/Questie/Questie/tree/7c7c3afea4e8b6f174b2b49254927664aef52c03), release [bundle/v12.19.1+v1.1.13](https://github.com/Questie/Questie/releases/tag/bundle/v12.19.1%2Bv1.1.13). The release identifies Questie 12.19.1 and QuestieDB 1.1.13. Its [Forever TOC](https://github.com/Questie/Questie/blob/7c7c3afea4e8b6f174b2b49254927664aef52c03/Questie_Forever.toc) declares interface 16001 and loads the public API files. This is source/package evidence only; execution on Forever was NOT RUN.

The [public API documentation](https://github.com/Questie/Questie/blob/7c7c3afea4e8b6f174b2b49254927664aef52c03/Public/README.md) identifies `Questie.API` as the supported surface. It requires the addon to be loaded and `Questie.API.isReady` to be true before data use.

| Verified surface | Contract observed | Limit for C09 |
|---|---|---|
| [RegisterOnReady](https://github.com/Questie/Questie/blob/7c7c3afea4e8b6f174b2b49254927664aef52c03/Public/RegisterOnReady.lua) | Static `Questie.API.RegisterOnReady(callback)`; callback has no arguments and may run immediately when already ready. | Lifecycle signal, not completion evidence. |
| [RegisterForQuestUpdates](https://github.com/Questie/Questie/blob/7c7c3afea4e8b6f174b2b49254927664aef52c03/Public/RegisterForQuestUpdates.lua) | Static `Questie.API.RegisterForQuestUpdates(callback)`; callback receives `questId`, optional `objectiveIndex`, `triggerReason`. | Reports later updates; does not return historical completion. No unregister method appears in this public module. |
| [Enums](https://github.com/Questie/Questie/blob/7c7c3afea4e8b6f174b2b49254927664aef52c03/Public/Enums.lua) | `Questie.API.Enums.QuestUpdateTriggerReason`: ACCEPTED=1, UPDATED=2, TURNED_IN=3, ABANDONED=4 (full member names use `QUEST_`). | Only turn-in has completion meaning. Updated objectives must not count as turned in. Use named enum members in any future adapter. |
| [GetQuestObjectiveIconForUnit](https://github.com/Questie/Questie/blob/7c7c3afea4e8b6f174b2b49254927664aef52c03/Public/GetQuestObjectiveIconForUnit.lua) | NPC GUID input; icon path or nil. | An icon is not a quest-completion query. Do not infer readiness from it. |

The [quest event implementation](https://github.com/Questie/Questie/blob/7c7c3afea4e8b6f174b2b49254927664aef52c03/Modules/EventHandler/QuestEventHandler.lua) emits TURNED_IN from its player quest-turn-in handling. It also has a Forever-specific reconciliation path for delayed/missing turn-in events that can synthesize the notification after checking the completion flag. Accordingly, a future observer must label this **Questie-reported turn-in**, not a raw Blizzard event or completed attunement. It cannot recover earlier completions from registration alone, and a repeatable quest's turn-in is not proof that a fresh objective or entire chain is complete.

The inspected [Public directory](https://github.com/Questie/Questie/tree/7c7c3afea4e8b6f174b2b49254927664aef52c03/Public) contains the functions above and tests, not a historical quest/attunement completion lookup. Internal `Questie.db.char.complete`, loader imports and database helpers are not promoted here into supported public contracts. This finding is scoped to the pinned source, not a claim that future versions cannot expose one.

### License evidence

The pinned [LICENSE.md](https://github.com/Questie/Questie/blob/7c7c3afea4e8b6f174b2b49254927664aef52c03/LICENSE.md) describes mixed historical contributor permissions, file/subdirectory precedence, an all-rights-reserved fallback when uncertain, and GPLv3 consent for listed contributions. The publisher's simpler GPL label is insufficient to establish blanket copying rights. This candidate copies no Questie implementation, database, artwork or quest chains. An independent future public-API caller should retain attribution and review applicable permissions if scope later includes redistribution.

## Attune: verified release, unverified API

The publisher's [Attune project](https://www.curseforge.com/wow/addons/attune) and [Forever file 10110821](https://www.curseforge.com/wow/addons/attune/files/10110821) list `Attune-Forever-v16001-51.zip`, uploaded December 7, 2026, for game version 1.60.1. The [license page](https://www.curseforge.com/wow/addons/attune/license) states All Rights Reserved unless otherwise explicitly stated.

The publisher describes attunement progress and guild surveys but the inspected project/release/license pages expose no supported Lua completion-query signature, result schema, current-character identity binding or timestamp contract. Search did surface an unrelated 3.3.5 port; it was not accepted as evidence for this publisher's Forever release. No archive was installed or executed, and no supported completion API was verified. This is an explicit source limitation, not proof that no such API can exist. Do not invent `Attune.API`, read guessed saved-variable layouts, survey guild members or copy chain data.

## Candidate decision and concrete blockers

No runtime contracts are added in this candidate. The verified Questie callbacks could support a future session-only observation prototype, but they do not solve C09's historical/current readiness mapping; adding callbacks without verified quest identities would not enhance C06. Attune remains blocked on a documented publisher-supported completion contract. Neither a file's Forever label nor successful shape checks satisfy the roadmap's live validation gate.

To unblock implementation:

1. Obtain/verify a supported current-character completion lookup, or explicitly scope a later candidate to session-only Questie observations with unknown pre-session history. Confirm callback lifetime, duplicate delivery, repeated quests, loading and reconnection behavior on the exact Forever version.
2. Establish authoritative Forever quest IDs and chain/terminal requirements for each supported C06 entry. Names, translated labels, Classic IDs and broad catalog instructions cannot supply identity. Keep missing/ambiguous mappings unknown; do not add speculative catalog rows.
3. For Attune, verify the exact public accessor, identity, freshness and result semantics with primary publisher evidence. If unavailable, leave that provider unsupported and retain EPU.
4. Once a contract is verified, add only that specific static API to E05; handle synchronous and deferred exceptions independently, return safe fixed errors and never force-load another addon. Preserve the absent-provider fallback.
5. Compose the personal evidence into C06 through a separately attributed field/step keyed by verified quest ID. Never overwrite manual readiness, event attendance, another player's response or shared progress. Include source version, observed timestamp and whether evidence is a query or session observation; timestamps from receipt do not establish upstream snapshot freshness.

## Required future regressions and live gates (NOT RUN)

Absent/not-ready/wrong-version/malformed APIs; secret and invalid values; failed initial or deferred callbacks; duplicate registration; old callbacks after provider replacement; identity changes; lost session history; unknown/false/true distinctions; objective-ready versus turned-in; repeatable quests; unmatched/ambiguous quest IDs; current-character-only evidence; immutable EPU fallback and shared guild state. Actual Forever checks must verify the accessor/callback and displayed evidence on a disposable setup, including unloaded providers and UI fallback. Simulated callbacks alone cannot satisfy these gates.

## Validation of this research candidate

Primary source/API/license review and local dependency inspection completed. Git diff/changed-path checks are recorded in the lane handoff. Runtime regression tests are not applicable to this documentation-only diff and were not run; no adapter tests or full-workflow completion are claimed. C08 remains untouched on its own branch/PR. Shared UI, navigation, game installations, helper/bot configurations and volunteer folders remain unchanged.

## Bounded completion recheck during final integration

A second primary-source check on 2026-12-10 did not establish a supported runtime completion adapter. Questie's current release remains [bundle/v12.19.1+v1.1.13](https://github.com/Questie/Questie/releases/tag/bundle/v12.19.1%2Bv1.1.13), with the same pinned public API source. The additional [QuestieDB API](https://github.com/Questie/QuestieDB/blob/fd2269f554a8a27947ac252c1de539eca3b07946/docs/api.md) and [Forever documentation](https://github.com/Questie/QuestieDB/blob/fd2269f554a8a27947ac252c1de539eca3b07946/docs/forever.md) provide reference-entity queries, not a verified player historical-completion lookup or complete terminal-readiness mapping for C06.

[Attune's official Forever file10110821](https://www.curseforge.com/wow/addons/attune/files/10110821) remains the inspected publisher release. Its page/changelog did not establish an integration accessor; one official archive-fetch attempt returned403. Archive/readme contents therefore remain unverified: this is an access limitation, not evidence the addon is dead or that no API exists. No guessed CDN path, private SavedVariables read, installation or execution was used. A directory check found no dedicated CurseForge connector that could resolve that evidence gap.

No runtime adapter or catalog review metadata was changed. Concrete unblock inputs remain a verifiable supported accessor/identity/freshness contract and authoritative Forever quest/chain identities; source or publisher documentation can be inspected without installing an addon. Existing EPU manual and current-log evidence remains available.

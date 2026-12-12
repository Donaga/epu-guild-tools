# Roadmap follow-up — December 12, 2026

This is current follow-up work after stable 0.47.2. It is not a new release or a claim that the archived full acceptance matrix passed. See the [60-item status ledger](roadmap-status-2026-12.md) and [prepared checkoff sessions](remaining-live-checks-0472.md).

## Completed work this pass

- [x] Fetched current main and checked stable publication. Main is `ad3d0dca03aa30c802553800e1cae1f31b914d25`, latest stable is v0.47.2; no newer main implementation was present at inspection.
- [x] Verified the live [CurseForge file page](https://www.curseforge.com/wow/addons/epu-guild-tools/files/10216660) in the browser: EPU Guild Tools 0.47.2, EPUGuild-0.47.2.zip, file 10216660, Release, Forever 1.60.1, Download and Install Via App controls. The plain page reader could not access it, but the normal browser worked. The project is Unlisted; this confirms direct-link availability, not search discovery or every updater's behavior.
- [x] Reconciled all 60 roadmap IDs into implementation, observed evidence and remaining work. Archived the original ledger byte-for-byte; no published gate profile or release-evidence result was rewritten.
- [x] Corrected stale current support/quest/recovery descriptions and linked historical build/research reports to current status.
- [x] Prepared eight live-test sessions with checkoffs, participants, safe stop conditions and per-subcase evidence. The owner chose not to run a live paired session now.
- [x] Ran the existing redacted organizer fleet report read-only: three enabled connections had fresh signed bot feeds; upload/probe reply, helper version and game import were unknown in this report. No probe, connection change, guild record, Discord message or game action was created.
- [x] Fixed a visible C09/A07 usability issue from the owner's screenshots: common Attune warnings no longer repeat under every chain. Shared caveats remain once per page; chain-specific unknown/duplicate/filtering warnings remain visible. This is a **post-0.47.2 source candidate**, not installed or released.

## C09: verified evidence versus automatic readiness

Rechecked the current official [Questie release](https://github.com/Questie/Questie/releases/tag/bundle/v12.19.1%2Bv1.1.13), still 12.19.1 at `7c7c3afea4e8b6f174b2b49254927664aef52c03`. The exact [public README](https://github.com/Questie/Questie/blob/7c7c3afea4e8b6f174b2b49254927664aef52c03/Public/README.md), callback modules and public-directory listing were inspected through GitHub's contents API. The web page reader could not open two source pages; GitHub API reads succeeded, so this is not treated as missing content.

The supported public surface still supplies readiness/update callbacks, not a historical character-completion query. EPU already uses those callbacks and native numeric quest completion checks. The installed Attune 16001-51 adapter is a deliberately pinned read-only internal-schema adapter, not a provider-supported API. Its reported percentage can include inferred/manual steps; the duplicate-ID fix preserves independent percentages and suppresses ambiguous counts.

**Decision:** retain the shipped evidence viewer and manual readiness workflow. Automatic dungeon readiness and authoritative Forever chain mapping remain **not implemented / contract-and-data blocked**. A callback, name match or 100% provider percentage cannot safely establish all dungeon prerequisites. To reopen, obtain a verified Forever prerequisite mapping and supported completion/identity semantics; test against a native client. Do not copy provider databases or infer server eligibility.

## D10: Routes interoperability

Rechecked official latest releases: [Routes v1.9.1](https://github.com/Nevcairiel/Routes/releases/tag/v1.9.1) and [Routes Import/Export v1.0.15](https://github.com/CallanWIT/Routes-Import-Export/releases/tag/v1.0.15). Neither release version has advanced since the prior bounded contract inspection. The core root listing and extension's tagged README were re-read through GitHub API. The extension documents player copy/paste through `/routes`; this is not a supported external integration API.

The prior [archive/contract inspection](build-lane-routes-contract-blocker.md) remains applicable. Internal SavedVariables assignments, local serializer functions and taboo-normalization code do not establish supported lifecycle or lossless interchange. Core Forever interface support does not prove the extension's compatibility, map revision, capture provenance or permission to redistribute route data.

**Decision:** EPU-owned route review/export/import/start remains implemented and released. Automatic third-party Routes import/export and avoid-region exchange remain **not implemented / contract blocked**. Use each addon's own UI as a manual alternative; no EPU coordinate/avoid semantics are silently converted. Reopen only for authoritative versioned API/schema and Forever/lifecycle/avoid/data-origin verification. Lack of accessible documentation is not proof no API exists.

## What cannot be completed without the live session

Volunteer cloud roundtrip/game import/export/receipt and two-helper recovery; competing officer claims; native mail quantities/recovery; native calendar/timezone/signups; supported optional-addon behavior; large-font/alternate-locale/profiler observations. Prepared sessions define the needed evidence. Existing automated tests and an organizer's local signed feed do not substitute for those observations.

E12 is a hosting evaluation, not a purchase/deployment. Automatic scheduled backups and new external hosting are not silently added to the shipped feature scope.

## Validation and delivery

All **6,622 automated checks passed** on this candidate, including 20 quest-progress UI checks and 58 Attune adapter checks. The generated guide catalog matches. All 60 roadmap IDs, live-session mappings, relative documentation links and exact committed ledger archival bytes were checked; published gate profiles/release-evidence files remain unchanged. Exact-head hosted checks are recorded in the PR. No installation, stable release, live game action or Discord post is authorized by this document alone. The requested work is delivered as a focused source/documentation follow-up; existing 0.47.2 assets stay unchanged.

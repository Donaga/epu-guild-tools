# Working through the remaining pilot blockers

This is a work plan, not a live PASS report. The installed pilot is 0.45.0 at source `a3a496de0b5de99f8597bf250d513b2db5a01a21`. Its published bytes and archived profiles are unchanged by these later documentation commits. Start with the [short checklist](pilot-0.45-checklist.md); use the [full manual matrix](live-client-roadmap-matrix.md) for later acceptance.

## Completed preparation

- [x] Built/published the opt-in pilot and verified all six official asset identities and manifest binding.
- [x] Installed the addon with private backup, package verification and inbox preservation. Game/saved variables/bot/helper configuration were not changed.
- [x] Prepared a private artifact-bound result template with all 66 gates and XP subcases **NOT RUN**, plus blank human-review fields. It cannot approve promotion.
- [x] Recorded read-only installed optional-addon TOC versions; availability is still not runtime compatibility.
- [x] Inspected the user's installed Attune/Questie public docs and targeted API glue without reading provider databases or SavedVariables. This removed the earlier archive-access limitation.

## Test order and what it can clear

| Stage | Test safely | Gates covered or narrowed |
|---|---|---|
|1|Fully restart; record actual loaded version/build/locale; verify navigation, source labels, filter results, fonts, tooltips and close/reopen.|A01 preview only;A02–A04,A07,A09–A12,B05,C08,C12,ui.large-font; XP underA10/E06.|
|2|Inspect existing bank/own profession/market/trainer/optional-addon evidence, then normal XP/gathering play; compare known and unknown totals.|A06,B03,B06–B09,B11,B12,D01–D11 except unconfigured provider cases;E05/adapters.exact-versions. No purchase/craft/withdrawal required.|
|3|Inspect a consenting existing calendar/activity copy and local/server times; use an unpublished draft for picker review.|A05,A08,C01–C07,calendar.native. Edit/cancel/publication needs a separate approved disposable event.|
|4|Authorized bank-manager disposable cheap-item requests: inspect multi-item recipient/remaining/postage and prepare an **unsent** draft; return attachments.|B01,B04,mail.unsent-drafts. No Send/COD/gold/deletion; status/shared-record mutation is not part of this basic check.|
|5|Two consenting upgraded peers and disposable fixtures: claims/expiry, explicit kits, mentor optin/withdrawal, polls and supply commitments.|B02,B10,C10,C11,D12,protocol.mixed-clients. These modify shared EPU state and remain NOT RUN until fixtures/roles are agreed.|
|6|Separately consenting helper +isolated assigned folder: setup preview, staged feed/game import/save/export/upload/receipt; controlled delay/replay/recovery and optout.|E01,E02,E04,E07,E09,E10,helper.provider-roundtrip/helper.packaged-startup. Cloud access and a second machine are actual requirements.|
|7|Disposable copied history/backup only: confirm/stale clear checks, verify private backup and offline rehearsal/paired rollback.|Remaining A01,E03,rollback. No real history deletion or live restore.|
|8|Human review binds every subcase to exact assets; documentary E12 review stays separate.|E06,E08,E11 plus E12 REVIEWED only when actually reviewed. No simulated or excluded scope becomes PASS.|

A single checkbox can narrow a gate without completing all its subcases. Missing peers, providers, locales, large-font displays or calendar permissions remain **NOT RUN**. Existing `/epu net`, helper update details and a redacted report can locate a stalled stage; a receipt still is not physical delivery.

## Questie/Attune: what changed and the remaining contract

Installed Questie 12.19.1 has `Public/README.md`, which explicitly identifies Questie.API as supported; reviewed public files still expose readiness/update callbacks and NPC lookup, not historical attunement completion. Installed Attune 16001-51 has no packaged public API documentation found in the bounded inspection. Its global `Attune_QuestFlaggedCompleted` wrapper delegates to native completion flags and collapses unavailable/error into false. It cannot establish a supported per-character identity/freshness/unknown contract merely because the global exists.

- [x] Remove archive-content access as the blocker by reviewing the installed distribution's docs/glue locally.
- [ ] Verify a publisher-supported accessor: arguments, exact version, current versus other character scope, completion versus unavailable result, timing/callback and how to recognize stale data.
- [ ] Verify authoritative Forever quest identities/prerequisite mappings. Do not copy provider datasets or infer completion from a quest's absence.
- [ ] Consider a separately reviewed limited native approach only for actually verified IDs/observed completions, with missing historical evidence left unknown. This is a possible implementation path, **not code included in this pilot**.
- [ ] Until then, compare the native quest journal/Attune UI manually for a relevant test character. Do not automatically convert an unavailable flag into not-ready or completed.

Prepared publisher questions (not sent): Is there a supported external read-only completion/attunement API for 16001-51/Forever? Does it return unknown distinctly? Which identity and version/freshness guarantees apply? Is there a documented stable mapping/licensing source for the prerequisite IDs? No external message was sent.

## Routes: keep the useful standalone path

- [x] EPU-owned route review/import/navigation is included and does not require Routes.
- [ ] Test the owned route's explicit start/stop/skip/avoid semantics during ordinary safe play.
- [ ] External Routes interoperability needs a documented versioned schema/API, map/data provenance, ownership lifecycle and lossless avoid semantics. The inspected extension writes internal state and clears taboo associations; that is not a safe substitute.

Do not install another addon or bundle a third-party route database just to turn a gate green. C09 and D10.Routes remain explicit exclusions. They do not prevent testing or eventual promotion of the supported scoped functionality.

## Stable release after actual results

- [ ] Resolve observed pilot failures using a new version; do not overwrite retained pilot assets.
- [ ] Record all required live subcases and separately review E12, with exact asset/profile binding and rollback evidence.
- [ ] Review and merge the promotion workflow/tooling/profile plus approved evidence to main through the normal review process. The main-only promotion workflow is not yet operational on the older main branch.
- [ ] Review stable-release protection/settings and use retained-byte promotion; verify stable assets and any CurseForge result separately.

No stable promotion, provider install, private connection change or fabricated evidence is authorized by this work plan.

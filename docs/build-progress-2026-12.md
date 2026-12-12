# Roadmap build progress - December 2026

> **Historical report.** Current released/partial/pending status is in the [December 12 ledger](roadmap-status-2026-12.md) and [follow-up](roadmap-follow-up-2026-12-12.md). Earlier candidate, unreleased, blocked and NOT RUN statements below describe their original inspection date, not the complete current product.


Current integration: `feat/roadmap-integration`, draft PR155. Final verified code/source snapshot `04a0fc2a3b656d6cfbed15b5dee5f90a9fd88b4f`: **6,187 checks pass in 111 seconds**, all six exact-head GitHub checks SUCCESS, guide catalog/diff/package checks pass. Five user-authorized app chats supplied implementation and independent reviews. All feasible scoped source is composed; external contract blockers and actual live gates remain. See [final report](roadmap-build-report-2026-12-10.md) and the 60-item status ledger. Historical sections below are retained as earlier snapshots. No stable rollout occurred.

Updated 2026-12-10. Baseline: main `d1e1cec05bdcb2bb4b4c819837f82566cd2fbb64` (addon 0.43.3 plus roadmap).

User authorized starting the recommended build plan and a morning report. This log distinguishes implemented candidates from verified rollout. **No foundation release has been published. The installed addon/bot/helper and volunteer shared folders have not been replaced.**

## Foundation batch (historical snapshot)

Integration branch: `feat/roadmap-foundation`. Candidate version: **0.44.0 (unreleased)**.
Integration checkout: `C:/Users/Owner/.codex/worktrees/roadmap-foundation/epu-guild-tools`.
Historical scheduling record (morning report completed; no ongoing work is implied by these dates): one-time heartbeat at **2026-12-10 08:00 America/Indianapolis**, automation `769815d4-6e00-486e-89c0-9eeb621c72a5`. Two bounded continuation sessions are scheduled at **04:00 and 06:00** the same morning, automation `b21bdc5d-4cbe-409c-b77a-ac61801d504d` (two executions, no indefinite recurrence).

| Roadmap ID | Implemented candidate | Status / remaining validation |
|---|---|---|
| A01 | Inline, pooled destructive-history scope/count preview with explicit Confirm clear / Cancel. New activity, closing the window and stale callbacks invalidate confirmation. Budgets/settings remain. | Automated tests passed; live disposable-history checks NOT RUN. |
| A02 | Requirement-aware filtering; known negative stats do not block use, ambiguous red activated effects remain unconfirmed. Show excluded explains reasons while retaining other filters. | Automated positive/negative/unknown and UI tests passed; real-item/localization checks NOT RUN. |
| A03 | Toolbar packing supports arbitrary measured rows and reserves actual height; sync filters move below wrapped controls. | Stress/layout and existing UI tests passed; actual narrow/large-font client check NOT RUN. |
| B01 | Snapshot-bound combined recipient/items/quantity preview; stale previews refuse preparation. Separate actual-draft recipient/remaining/postage review. | Automated mail and actual UI-button tests passed; real unsent-draft checks NOT RUN. Advisory review does not intercept/disable WoW Send. |
| B03 | Existing holder/snapshot-age evidence now appears beside item/request/delivery decisions, with physical versus available counts and no duplicate footer. | Automated provenance tests passed; live open-bank versus bank-alt checks NOT RUN. |
| C01 | Session-only Not verified / Draft prepared / Linked-last-verified / Needs review evidence, full copied-description comparison and separate attendee freshness. | Calendar regression tests passed; native calendar smoke checks NOT RUN. |
| E01 | Safe failed-stage and OS/HTTP code diagnostics, remedies, Update details / Copy update report and automatic failure backoff. | Updater/diagnostic/redaction/callback tests passed; local packaged-executable smoke NOT RUN. No antivirus bypass. |
| E06 | Reproducible role-aware [live-client checklist](live-client-smoke-tests.md), evidence template and rollback guidance. | Documentation prepared. E06 is NOT complete until actual checks are recorded. |

Seven implementation candidates are in this batch; the checklist is supporting work, not an eighth shipped feature. Other roadmap IDs remain unstarted unless this log is updated.

## Validation record

- Relevant individual suites were run during each builder task.
- Initial Windows full-suite attempt failed because subprocess output inherited CP1252 and could not print/read Unicode test output. No product failure was attributed to this environment issue.
- Reran with `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8`; found and corrected one old expected title after the intentional Delivery preview rename.
- Independent review caught an ambiguous red activated-effect false-positive path; fixed before publication and added regressions.
- Final combined full suite: **PASS, 3,068 checks in 58 seconds**, using the isolated Windows test environment with inherited UTF-8. All suites passed.
- Generated guide registry check: PASS.
- Windows staged updater/inbox-preservation/recovery checks: PASS (10 checks).
- GitHub: draft [PR #117](https://github.com/Donaga/epu-guild-tools/pull/117). Initial helper/updater jobs passed; the suite caught an exact changelog-heading mismatch after candidate version stamping. Corrected to the expected `## 0.44.0` heading with an explicit unreleased notice below it. All six checks passed on source head `a8f2548d7f1bd2f1abbfcc7c73e410590718f10e` (runs 48496239646 / 48496247436); morning reporting must still query the current head/checks, including any later documentation-only commit.
- Live WoW / native calendar / actual mail smoke: **NOT RUN**. Mock/stub successes are not live verification.
- Stable release / CurseForge / volunteer rollout: **NOT DONE**. Do not imply these candidates shipped merely because a PR exists.

## Integration and next steps

1. Finish full suite, inspect combined diff and publish one focused reviewable PR for this first batch.
2. Complete the live checklist on a backed-up disposable test setup before stable promotion, following the approved roadmap gate. Never clear real history as a test, auto-send mail, bypass antivirus or force a combat reload.
3. Address any client-specific findings, rerun affected regressions, then merge/release a small verified batch and verify actual assets/packaging.
4. Next recommended work: E02 end-to-end sync-stage visibility, E03 verified backups/restore, C02 timezone confirmation, D01 market-demand explanations. Avoid beginning cross-client delivery claims until B01 is validated.

## Parallel implementation records

Builders used separate branches/worktrees for history safeguards, helper diagnostics and mail preflight. Shared main UI remained owned by integration. Builder commits were cherry-picked; source checkouts and private live bot configuration were preserved.

- History A01: `ada9a861c96c95f1ec27a9ea704241e94634383a`.
- Helper E01: `73e191d8aa25fffb42712c91cd2740b956bf57c3`.
- Mail B01: `a0df2964d49f57a9c93ad1aabd3054620820a9ce`.
- Calendar C01: `8db00e2bdde88db822bcc6ac0e6ae0544f36dee6`.
- Checklist E06 documentation: `d71e1d1a8886e90b455834d260e235181090c344`.

See [the full prioritized roadmap](improvement-roadmap-2026-12.md) for dependencies, effort estimates and the complete build plan. Update this log with real observations; do not silently mark the backlog done.


## 04:00 continuation - D01 market-demand evidence

Executed at approximately 04:05-04:15 Eastern on 2026-12-10. PR #117 was still draft/open at `a8f2548d7f1bd2f1abbfcc7c73e410590718f10e`, with all six exact-head GitHub checks successful. Main remained `d1e1cec05bdcb2bb4b4c819837f82566cd2fbb64`; no correction to its code was required.

Completed one independent bounded slice, **D01**, in its own checkout/branch:

- Checkout: `C:/Users/Owner/.codex/worktrees/roadmap-market-demand/epu-guild-tools`.
- Branch: `feat/market-demand-evidence`, based on main rather than the pending foundation branch.
- Draft [PR #118](https://github.com/Donaga/epu-guild-tools/pull/118).
- Source head: `5b762fa` (query the exact current SHA before reporting).
- Market volume is explicitly whole-market source evidence, not the player's personal sales capacity. Demand ranking is labelled as a comparison score, not expected personal gold/day.
- Craft tooltips show selected output as a percentage of estimated market units/day and an explicit small-trial ceiling: **1% of positive reported volume, rounded down, at most three crafts**. This is a conservative risk policy, not measured personal capacity or a forecast. Zero means no whole craft fits; absent/zero/invalid volume stays unavailable.
- Existing batch input, purchase/craft actions, ranking formulas, and actual source metrics are unchanged. The ceiling is advisory; no automatic buying or crafting was added.
- Local validation: **18 new demand/input/actual-hover checks pass**, plus the existing personal market suite (70 checks) and guild market suite (33 checks). All six exact-head GitHub checks passed on `5b762fa586429a8924c40083f954fb825e5b736a` (runs 48511844018 / 48511856248). Verify the current head before the morning report.
- New tests cover unknown/invalid volume, whole-item quantities, normalized batches, ranking/input non-mutation, and the real tooltip callback.
- No live WoW smoke, merge, release, CurseForge upload, installed-addon update, bot configuration change or volunteer rollout occurred. Both PRs remain candidates pending recorded live validation.

This adds one implementation candidate to the seven in PR #117: **eight candidates across two draft PRs**, not eight shipped improvements. E06 remains checklist preparation only. The next bounded session may tackle E02 or E03, keeping changes independent and preserving the review gates.


## 06:00 continuation - E02 helper-side progress slice

Started approximately 06:01 Eastern on 2026-12-10. Latest main remained `d1e1cec05bdcb2bb4b4c819837f82566cd2fbb64`. PR #117 was draft/open at `0c754aa7f24c4936de157bc1e378131089d5fb42` and PR #118 at `5b762fa586429a8924c40083f954fb825e5b736a`; each had all six exact-head checks successful before new work began.

Completed a bounded **partial E02** slice:

- Checkout: `C:/Users/Owner/.codex/worktrees/roadmap-sync-progress/epu-guild-tools`.
- Branch: `feat/helper-sync-progress`.
- Draft [PR #119](https://github.com/Donaga/epu-guild-tools/pull/119), **stacked on `feat/roadmap-foundation` / PR #117**, not an independent merge against main.
- Final source head for this session: `02ddd69242ed9e18be85ae2e85c40ab57193a4d1`.
- New **Sync progress** button combines seven recorded stages: signed bot queue, feed verification, local staging, saved game handling, approved saved export, local upload and signed bot receipt. Shows UTC observation timestamps and ages; incomplete handling is WAIT/PARTIAL.
- Uses existing records only. The view does not write shared files, contact Discord, import data, reload the game, grant permissions or change the signed bridge protocol.
- Explicit proof limits: bot queues are feed snapshots; local writes do not prove cloud delivery; saved handling can include rejected/stale actions and is not proof of every revision/outcome; a bot upload receipt does not prove a Discord message edit.
- Local state must match the selected connection before the GUI uses old staging/upload receipts. Reports omit names, IDs, message contents, private paths and keys.
- **20 new isolated progress/signature/privacy/read-only/connection-binding checks pass**. Existing helper diagnostics, updater failure/redaction and actual display-free Tk callback tests pass; shared bridge regressions pass.
- Final-source GitHub runs: 48532450351 (push) / 48532462050 (pull request) both **SUCCESS** on `02ddd69242ed9e18be85ae2e85c40ab57193a4d1`; all six checks passed. The full suite reported **3,088 checks passed**. Check the current final head again before reporting.
- Live GUI/WoW/native cloud-provider checks NOT RUN. No merge, stable release, installed application update, private-config change or volunteer rollout.

**E02 is not complete**: this helper-side snapshot view does not add an in-game/guild-wide live timeline or new central Discord application receipts. Current total remains **eight implementation candidates plus one partial E02 slice across three draft PRs**; none is a shipped roadmap improvement. E06 remains checklist preparation only.

This is the second and final scheduled overnight build session. Do not extend the overnight schedule. The separate 08:00 report should verify all three PRs/current checks and explain remaining live gates before any stable promotion.

The completed two-run overnight build automation was deleted after the second session. The separate one-time 08:00 report automation remains scheduled; no more build sessions were created.

## Daytime continuation - full roadmap authorization

The user explicitly requested continued implementation until the roadmap is built, using at least five parallel chats. The bounded overnight schedule is finished; it is not a reason to stop independent development. Stable promotion still requires the recorded live-client gates. No recurring automation was created for this continuation.

Root remains shared UI/integration owner. Three in-chat builders continue timezone/event, market/recipe and capability/helper lanes. Five separate user-requested local builder chats were created and confirmed active:

| Lane | Chat ID | Exclusive scope |
|---|---|---|
| B06 bank ledger | 01a26043-5aaf-7ec0-8cee-ae6db1baceab | Item accounting module/tests; no shared UI |
| B07 vault permissions | 01a26043-a01f-7662-b131-4fa2b83f54e4 | GuildVault.lua/tests |
| C08 guide coverage | 01a26043-d9ad-7d80-a7f6-1e26ad0a3f0a | Guide-specific files; relevance/bookmark preservation |
| D07 gathering controls | 01a26043-fb63-75c3-afc3-e995a09f93ac | Route skip/avoid/rejoin; avoids external adapter block |
| E07 concurrent helper tests | 01a26044-1f14-7a91-8df7-ce22a943ddf6 | Deterministic private fixture tests |

New reviewable candidates:

- PR119 helper progress follow-up head `a265b186d9c006033bdff6e431d30a66a56a9df8`: first-unverified-stage advice and blocked/capability explanations. 36 progress tests pass; E02 remains partial.
- PR120 partial E03 private backup/rehearsal CLI, head `a109f6fb51b9a66de7e1f7eafbe96081ec42041b`: 26 focused checks; full local 3,094 checks pass; all six exact-head CI checks pass. Helper UI/inventory being developed separately. No live restore.
- PR121 D02 independent metric/ingredient provenance, head `b367f92120615df39d0089449ccedfdf6d82b04a`, stacked on PR118: 145 market checks; all six exact-head checks passed.
- PR122 partial D03 explicit CSV export preserving real transaction/hour/day precision, head `1e528a0d8180f777fe00b432d28b76c63fab70a6`: 103 gold checks; all six exact-head checks passed. No CSV import/restore; large live copy-window validation pending.
- PR123 E05 connected optional-addon contracts, head `95a9f3a2268ac57cc4bc34b940c96ca3a2bee895`, stacked on PR121: builder reports all six checks passed. Supports independently quarantined market/shopping/route/bag APIs; root review still pending.
- PR124 integrated A04/C02/C03/C04 player controls, head `b132b616691b890ae67d24890b7ec833a81036f5`, stacked on PR117: full local 3,206 checks passed. Exact-head CI must still be checked. Source changes include actual UI callbacks; live tests NOT RUN.

Further candidates remain in isolated branches: C05 waitlist source/card parity is being integrated by root; A08 locale/name/timezone tests and canonical modern profession-sharing fix; partial D05 scenario backend with explicit assumptions. Do not count these as shipped. Helper backup controls, recipe exclusions and favorites are in progress.

Installed addon/bot/helper, private configs and volunteer folders remain unchanged. None of these candidate PRs has been merged or released. The full 60-item roadmap is not complete.

## Continuous parallel implementation update

The current source-by-source ledger is [roadmap-status-2026-12.md](roadmap-status-2026-12.md); combined regression/conflict evidence is [build-lane-integration.md](build-lane-integration.md). These supersede earlier in-progress statements above. The user authorized continuing all feasible work and five parallel chats; no main merge/release/deployment has occurred. Last fully passing combined source: `620dcbc` (4,463 checks). Expanded composition `1684147` has 5,044 passing checks and one failing readability assertion under active repair; it must not be described as fully passing. Live gates remain NOT RUN.

## Passing expanded integration snapshot

Source `bf27d4e48644313e18de5d8f8ec9e4d6c5ca97e1`: **all 5,558 checks pass in 100 seconds**, with all six exact-head GitHub checks SUCCESS. This supersedes earlier failing snapshot summaries, whose failure history remains recorded. The expanded source has actual contrast/timeline/route navigation, reviewed release profile and allowlisted packaging. Kit-cycle/original-child corrections, private cached-draft isolation, supply contracts and optional helper health reporting continue in focused candidates. Stable remains0.43.3, main remainsunchanged; no live gate passed by inference.

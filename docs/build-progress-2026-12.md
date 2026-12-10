# Roadmap build progress - December 2026

Updated 2026-12-10. Baseline: main `d1e1cec05bdcb2bb4b4c819837f82566cd2fbb64` (addon 0.43.3 plus roadmap).

User authorized starting the recommended build plan and a morning report. This log distinguishes implemented candidates from verified rollout. **No foundation release has been published. The installed addon/bot/helper and volunteer shared folders have not been replaced.**

## Current batch

Integration branch: `feat/roadmap-foundation`. Candidate version: **0.44.0 (unreleased)**.
Integration checkout: `C:/Users/Owner/.codex/worktrees/roadmap-foundation/epu-guild-tools`.
Morning report: one-time heartbeat at **2026-12-10 08:00 America/Indianapolis**, automation `769815d4-6e00-486e-89c0-9eeb621c72a5`. Two bounded continuation sessions are scheduled at **04:00 and 06:00** the same morning, automation `b21bdc5d-4cbe-409c-b77a-ac61801d504d` (two executions, no indefinite recurrence).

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
- GitHub: draft [PR #117](https://github.com/Donaga/epu-guild-tools/pull/117). Initial helper/updater jobs passed; the suite caught an exact changelog-heading mismatch after candidate version stamping. Corrected to the expected `## 0.44.0` heading with an explicit unreleased notice below it; final checks pending this log revision. Query exact current checks before reporting.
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

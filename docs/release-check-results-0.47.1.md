# 0.47.1 release checks: observed results and next sessions

> **Historical report.** Current released/partial/pending status is in the [December 12 ledger](roadmap-status-2026-12.md) and [follow-up](roadmap-follow-up-2026-12-12.md). Earlier candidate, unreleased, blocked and NOT RUN statements below describe their original inspection date, not the complete current product.


This is a **partial results report**, not stable-release approval. Published pilot: `v0.47.1`, source `46d64371875e5e6c798bf87daebc7407a40e08eb`. Private records retain the detailed observations without publishing character history, connection settings, account paths or chat screenshots. The existing full live gates remain in force; the owner chose to keep the pilot until they pass.

## Completed available checks

| Check | Result / scope |
|---|---|
| Published pilot automation | 6,565 automated checks, all six exact-head CI checks and release packaging passed. These are not live-client passes. |
| Official package / local deployment identity | Six official asset digests/source/profile verified; 137 addon files verified, saved-data backup and sync inbox preservation recorded. |
| Actual Windows updater staging | Ten checks passed in disposable local folders: complete install, inbox preservation, obsolete file removal, retained previous install, released lock, incomplete-package refusal and parsing checks. |
| Actual offline backup/recovery | Six existing saved-data **copies** parsed, hashed, snapshotted, verified and rehearsed into a new offline directory. Source copies unchanged; no active save restored. |
| Running companion | Source aligned with the pilot; supervised process and fresh Discord login observed. This does not prove volunteer/cloud round trips. |
| Gold chart, current normal UI scale | After the tester chose `/reload`, the new ring/legend rendered cleanly. A legend click displayed the matching exact category amount/percentage. Gold-to-XP-and-back navigation worked without overlapping windows. |
| XP period UI / integer source amounts | Daily and monthly totals equal displayed integer source sums; clicking a monthly day shows matching tooltip and retained selection details. Old unknown-scope history stays separate; this-login session reset after reload. |
| Reputation user report | Gain matched the game and history survived reload, explicitly confirmed by the tester. Other reputation acceptance remains separate. |
| Questie user screenshot | Supported Questie 12.19.1 is listening; native and provider turn-in observations display together. This is partial C09 evidence. |

## Actual blockers found

1. **Attune:** its installed 16001-51 definitions contain duplicate step keys. The adapter rejected all progress. The source candidate now suppresses counts only for affected chains while preserving independently stored, clearly attributed percentages and unaffected chains. All duplicate rows still undergo validation; no provider writes or attunement inference were added. Its 58 focused tests pass. This fix is **not installed or published** yet and needs a live retest after a new patch is prepared.
2. **Helper startup on this PC:** the verified official EXE could not be launched: Windows returned **Access is denied**. It is unsigned; that observation does not establish why it was blocked. No health report was produced. Security settings were not changed and the block was not bypassed. The tester must inspect the relevant security/Windows notification before another attempt; do not run a blocked binary to force a PASS.
3. **Support-guide metadata:** the introduction still called an already published earlier pilot unreleased. It is corrected in this source candidate. Clean volunteer instruction-following remains untested.

## Remaining live sessions

These sessions group the technical cases; a session does not automatically pass every gate it touches.

| Order | Tester steps | Main coverage |
|---|---|---|
| 1 — personal preferences | Set a reputation goal, track it and save a note; reload and verify them. Check another character does not inherit them. Review recipe search/category/eligibility and clear filters. | reputation.native; A02/A04/A09/B05; character isolation |
| 2 — mailbox | With disposable cheap test requests, prepare a combined draft for the exact alt, check remaining quantities/postage, close/reopen and return attachments. Do not Send. | B01/B03/B04/B06/B08; mail.unsent-drafts |
| 3 — paired guild tools | Two consenting officers review claim competition/expiry; consenting peers exercise role/waitlist changes, mentor/poll/kit/supply workflows using disposable records. | B02/B10/B12; C05/C10/C11/D12; mixed clients |
| 4 — calendar | Organizer and another timezone compare one approved test event/copy, attendees, stale/conflicting signups, edits/cancellation differences and reminders. | C01–C07; calendar.native; timezone/notification cases |
| 5 — helper | Resolve the actual launch denial first. Then use an isolated assigned cloud connection with a consenting volunteer: startup/update, signed roundtrip, game import, save/export/upload, bot receipt, delayed/duplicate recovery. | E01/E02/E04/E07/E09/E10/E11; helper/protocol gates |
| 6 — ordinary profession play | Verify supported optional-source versions, profit/source uncertainty and recipe coverage; do a short opt-in safe gathering route and trainer review. | B07/B09/B11; D01/D02/D05–D11; adapters |
| 7 — final boundary review | Large fonts/narrow UI, another supported locale where available, profile private-setting isolation, profiler observations, owned walkthrough/dashboard destinations, disposable history-clear/rollback rehearsal and support review. | Remaining A/E gates; ui.large-font; rollback; E12 review |

The full authoritative requirements remain in [the 0.47.1 profile](release-gates/roadmap-reputation-0.47.1-v1.json). A missing peer, permission or provider remains NOT RUN. Full stable/CurseForge promotion has not occurred.

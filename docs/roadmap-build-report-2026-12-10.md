# EPU 0.44 roadmap build report - 2026-12-10

> **Historical report.** Current released/partial/pending status is in the [December 12 ledger](roadmap-status-2026-12.md) and [follow-up](roadmap-follow-up-2026-12-12.md). Earlier candidate, unreleased, blocked and NOT RUN statements below describe their original inspection date, not the complete current product.


All feasible scoped source work is composed in [draft PR155](https://github.com/Donaga/epu-guild-tools/pull/155). **Unreleased candidate, not production acceptance.** Stable remains [v0.43.3](https://github.com/Donaga/epu-guild-tools/releases/tag/v0.43.3); independently checked origin/main remains `d1e1cec05bdcb2bb4b4c819837f82566cd2fbb64`. No installed addon/bot/helper, private configuration or volunteer folders changed. No messages were posted/pinned.

## Verified source

Source `04a0fc2a3b656d6cfbed15b5dee5f90a9fd88b4f`: all **6,187 checks passed in 111 seconds**, generated guide catalog matched, `git diff --check` passed and all six exact-head PR155 GitHub checks succeeded. These include synthetic Lua/player/transport fixtures, Python/inert bot callbacks, source packaging and CI Windows updater/helper build checks. They do not establish real game/API/protected-action behavior, provider arrival or host executable acceptance. Subsequent report-only commits do not change runtime source; their own CI is checked separately.

Five user-authorized app chats covered readability/guides, bank/restock consumers, activity/supply consumers, routes and helper/release tooling; isolated native lanes covered material arithmetic, protocol/queue review and composed UI isolation. Root reviewed and combined the changes. The [60-item ledger](roadmap-status-2026-12.md) records every backlog ID.

## Source coverage

57 entries have source candidates. D10 additionally has implemented EPU-owned private route review/save/navigation, with the external Routes adapter still blocked. E06 has prepared test tooling/checklists but no actual live execution. C09 has bounded research only, without a runtime historical-completion adapter. These counts do not mean 60 production-ready features.

Final corrections include output items versus fresh craft counts, same-crafter/profession/client evidence, unknown-demand labels and refusal guidance, stale material-mail reviews, kit cycle/original-child credits, separate default-off signed helper observations/withdrawal, private UI context guards, and bounded queue priority that preserves the existing throttle and retries. Exact contracts and earlier failures are retained in the linked ledger/integration notes.

## Checked source-audit artifacts

Created from clean source `04a0fc2a3b656d6cfbed15b5dee5f90a9fd88b4f`, in a new local audit directory. **Not released, not pilot evidence, not installed.** Addon ZIP contains 131 files under EPUGuild only, including the empty Inbox stub and all loaded files. Only the archive's TOC gains X-CurseForge-Version metadata, matching release staging; source is unchanged. Bot/updater/helper-source archives pass exact public allowlist, dependency and documentation-link checks. Helper-source is Python audit source, **not the volunteer Windows executable**.

| Archive | Bytes | SHA-256 |
|---|---:|---|
| bot-0.44.0-SOURCE-AUDIT.zip | 119,781 | `da1d6884e79fc2c67b596cd72db12f8412368d47da0d74cfb10e61609c6108d9` |
| EPUGuild-0.44.0-SOURCE-AUDIT.zip | 1,332,466 | `1f66c145ef63696c5151231cf64d6ef271523548217a622b74921b0acf4932c0` |
| helper-source-0.44.0-SOURCE-AUDIT.zip | 75,398 | `66014ed8e6fe032b0cbebf18f823e65db3fd265796d54fba03e1ed21422215b0` |
| updater-0.44.0-SOURCE-AUDIT.zip | 6,205 | `0b6747433c59acd2bc02208ea8ab5fd56780928bd1991128b11f33e6036a81da` |

## Remaining actual gates

- **C09:** supported historical Questie/Attune completion and authoritative Forever readiness mappings remain unverified. Attune's archive returned403, an access limitation. See [readiness research](optional-readiness-research.md).
- **D10 external Routes:** supported exchange/lifecycle/map revision/avoid preservation and Forever compatibility remain unverified. No internal SavedVariables adapter or third-party database is bundled. See [exact release inspection](build-lane-routes-contract-blocker.md).
- **E06/live acceptance:** all [manual matrix](live-client-roadmap-matrix.md) results remain NOT RUN. Record exact client/optional-addon versions, large-font/glyph/layout checks, native mail/calendar/protected-action checks, two-client roles/replay and real provider/helper/host roundtrip before stable promotion. Simulated evidence cannot satisfy these gates.

The next batch is **live acceptance and fixes from observed failures**, beginning with read-only navigation/recipes/stock, then disposable unsent mail and calendar-copy review, then isolated consenting provider/helper roundtrip. Prepare an exact retained pilot asset set through the reviewed workflow only when its owner authorizes pilot operation. Record rollback and evidence against those actual bytes; do not substitute these audit ZIPs or fabricate PASS entries. No main merge/stable release/deployment is approved by this report.

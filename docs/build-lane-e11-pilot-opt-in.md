# E11 helper pilot opt-in lane

Date: 2026-12-10. Source candidate only; no live pilot or deployment.

- Branch: `feat/helper-pilot-opt-in`; base `feat/roadmap-foundation` at `ebe06b9e28863b3e058a6b855b07ff331b51bd8c`.
- Exact tested source head: `886b4081cf0d4839f127b5976ba38d18d7c02bda`. Later commits record validation/publication only.
- Engine commit: `f0d2cbd`; separate UI commit: `102e5e2ab7dec0b7d77367adcf78009644c2d4a2`.
- Checkout: `C:/Users/Owner/.codex/worktrees/roadmap-multi-helper-tests-channel/epu-guild-tools`.

## Delivered behavior

The local helper settings UI requires affirmative confirmation before storing pilot consent. Missing/invalid consent keeps the stable endpoint and prerelease exclusion. Opted-in installs select the highest newer numeric eligible release, require a checksum-verified pilot manifest bound to the helper asset ID/hash/size, and retain existing package, health, restart and rollback checks. Incomplete pilot publication is skipped. Opting out clears a pending candidate and does not downgrade an installed pilot. In-flight checks prevent a channel change. A declined prompt or failed settings write does not silently establish consent.

This is helper updater scope only: no addon, bot, connection protocol or shared organizer navigation change. Details and user control are documented in `sync-helper/README.md`.

## Verification

- Full `python tests/run_all.py`: **3,095 checks passed in 75 seconds** at the exact source head above.
- New deterministic coverage: **20 selection/manifest checks + 7 display-free actual GUI callback checks**.
- Existing auto-update and update-error suites pass, preserving checksum, package validation, failure reporting and rollback coverage.
- Synthetic temporary app homes, inert ZIP bytes, fixture release metadata, mocked network/health/processes only. No downloaded executable or actual private preferences used.
- `git diff --check`: PASS. Interpreter: temporary `epu-foundation-tests` Python environment; UTF-8 enabled.

## Integration hooks and remaining gates

Review/integrate the independent `feat/pilot-release-workflow` candidate for build-once prerelease attachment and manifest creation. The common manifest is release-artifact metadata, not a shared-folder game protocol change. The runtime tests do not establish that any real release has that manifest or that a pilot ran successfully.

Root must resolve its ongoing changes to `sync-helper/helper.py` when integrating the isolated UI hunk. No root-owned addon UI files were edited. Source review, protected deployment configuration, actual local user consent, packaged GUI behavior and E06 live evidence remain required. **Live E06, provider/Discord/WoW activity, workflow dispatch, release/promotion and deployment: NOT RUN.**

Draft PR: https://github.com/Donaga/epu-guild-tools/pull/171. Initial publication head: 95e2ffbb00df9cf68ba0360ab7aa988d5e6ec541. Publisher dependency: PR172. Final documentation-only publication head is available from git rev-parse HEAD and the PR head.


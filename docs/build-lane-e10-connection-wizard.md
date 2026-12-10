# E10 local connection wizard lane

Date: 2026-12-10. Source CLI candidate; live provider and game workflows remain unverified.

- Branch: `feat/helper-connection-wizard`.
- Checkout: `C:/Users/Owner/.codex/worktrees/roadmap-multi-helper-tests-wizard/epu-guild-tools`.
- Foundation base: `ebe06b9e28863b3e058a6b855b07ff331b51bd8c`.
- Exact implementation head: `9d262e48afcf83f75119fabd356e7cb947e010ed`; subsequent lane-record commits are documentation only. Query `git rev-parse HEAD` for publication head.
- Draft PR: https://github.com/Donaga/epu-guild-tools/pull/146 (base `feat/roadmap-foundation`).
- Prerequisites inspected: E03 PR132 `c6efc51e2ccf23df8dc4523c4645b5a1330f6c05` and E07 PR127 `1e6ab02b7337dd9421b22ee6f53b133ef65d934a`. Neither needed a cherry-pick. The wizard uses existing config/connection formats and private JSON backups; E03's game SavedVariables backup/rehearsal and helper UI remain untouched.

## Delivered contract and practical entry point

`python epu-discord/connection_wizard.py --config <explicit-private-config> create|rotate|revoke --helper <id>` is the real interactive CLI. Creation also requires repeated `--character` and `--folder` options. There is no config autodiscovery or silent confirmation flag. Read-only preparation produces a private preview; typing exactly `APPLY` confirms that preview.

`prepare(...)` returns an in-memory plan containing private originals/replacements, not a shareable artifact. `Plan.preview()` shows only selected IDs, scope and paths plus fixed explanations; no keys/tokens. `apply(plan, confirmation)` rechecks originals and folder isolation, creates and verifies a private backup beside the organizer config, replaces connection files before the config, and returns the private backup directory. `main(argv)` is exercised through actual subprocess tests.

Creation refuses nonempty/reused/overlapping provider folders and defaults new helpers to member-only. Rotation preserves scope and role, changes only the selected connection key and matching copies, and refuses re-enabling revoked entries. Revocation disables only the selected config entry and can operate when provider folders are absent; existing keys remain for the normal bot's signed-disable feed. Existing loader and publisher compatibility is tested. No new signed schema, GUI/navigation edit, helper.py edit, bot startup or network call is added.

See [operator instructions and exact example CLI paths](connection-setup-wizard.md) for preview, cancellation, provider prerequisites, key rotation, private backup recovery and signed probe follow-up.

## Validation

- `python tests/test_connection_wizard.py`: PASS, 42 checks on the exact implementation head.
- Initial full suite before the final junction hardening: PASS, 3,108 checks in 69 seconds.
- Final committed-source full suite: PASS, 3,110 checks in 82 seconds on `9d262e48afcf83f75119fabd356e7cb947e010ed`. Exact-source GitHub PR workflow 48568876675 also completed successfully.
- `git diff --cached --check`: PASS before implementation commit.
- Test environment: `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`; `C:/Users/Owner/AppData/Local/Temp/epu-foundation-tests/Scripts/python.exe`.
- Fixtures cover actual CLI preview/cancel/apply, member-only defaults, independent providers/helpers, key rotation, disabled-feed publication, helper loader compatibility, credential-safe stdout/stderr, changed config/connection bytes, folder-content changes, private backup preservation, normal/incomplete rollback, wizard lock and Windows junction/symlink rejection.
- Every development operation used synthetic config and disposable temporary directories. No real organizer configuration or volunteer folder was read or changed.

## Integration hooks and remaining limits

Root can integrate the three new implementation/test/operator-document files plus this lane record. `tests/run_all.py` discovers the new test automatically. No shared GUI integration is required to use the source CLI; packaged organizer distribution and any GUI entry point are separate work.

Provider sharing and permission removal must be configured externally. Key rotation does not remove a recipient's provider-folder access; anyone retaining that access can receive the new key. Signed-probe verification remains the existing helper's explicit opt-in flow. Local writes never establish cloud delivery. Scope changes to existing helpers and changing officer transport are intentionally not exposed by this candidate.

Pause the bot and affected helper before apply. The wizard lock serializes wizard instances only. Per-file replacements/config-last ordering plus rollback are not a cross-folder transaction and cannot guarantee recovery from a process/power loss. A failed rollback or stale lock requires private offline review using the retained backup; the operator document describes the limitation. Private backup files contain credentials and are never public bundles.

The normal bot must reload/restart its config before revocation takes effect centrally, and offline helpers cannot learn it immediately. Rotation requires helper config reload and fresh bot-signed feeds. Existing in-game whitelist changes still require officer import/review; game rank and protected permissions remain unchanged.

Live provider setup, real cloud permissions, live WoW, packaged GUI and actual Discord gates: **NOT RUN**. No merge, release, deployment, installed-addon replacement, game reload or private live operation occurred. E10 is a tested local CLI candidate, not verified full volunteer onboarding.

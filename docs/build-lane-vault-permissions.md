# B07 vault permission and tab rechecks

Date: 2026-12-10. Candidate only; no merge, deployment or release.
Base: `8f1ab9a` on `feat/roadmap-foundation`.
Branch: `feat/vault-permission-rechecks`.
Worktree: `C:/Users/Owner/.codex/worktrees/roadmap-vault-permissions/epu-guild-tools`.

## Implemented behavior

The actual vault click/drag/deposit handlers check the current bank visit, visible and loaded tab, tab name, withdrawal allowance or deposit permission, slot identity/count and lock state. The chosen destination is checked again after switching the current bank tab; an unsuccessful switch blocks the operation. A close/reopen invalidates previously rendered withdrawal entries. Changed or blocked stacks may fall back only to another unchanged eligible stack of the displayed item. Failures print a concrete blocker and request a refreshed view.

Unknown withdrawal allowances and unknown deposit permission fail closed. Negative withdrawal allowances retain the existing unlimited convention; this needs client validation. Deposit selection uses the existing category planner and spot selector; cursor quantities remain unknown and partial top-ups remain server-controlled. A successful function return means an API request was submitted, with a fourth `requested` result for deposits. No delivery status, history, or success receipt is written. Server rejections, bag capacity and post-request races cannot be proven complete by these local guards.

## Validation

- New `tests/test_vault_permissions.py`: 42 mocked checks PASS, including actual click/drag callbacks and tab-switch mutation fixtures.
- Existing `tests/test_guild_vault.py`: 50 checks PASS.
- Guide registry/catalog check: PASS.
- Full repository suite and final commit/PR evidence: recorded below after completion.
- Live WoW bank actions, permissions/rank changes, tab rename/removal, full bags, server rejection, lock events, Baganator coexistence and native bank UI: **NOT RUN**.

Initial embedded-interpreter test attempts needed explicit worktree imports. Its full-suite run passed 3,066 checks but failed bot self-update and timezone suites; validation is being repeated in the foundation test environment. No installed addon or private configuration was exercised.

## Integration hooks and remaining gates

Only GuildVault.lua, its dedicated tests and this document belong to this lane. Shared UI/navigation and shared progress log are untouched. Integrate onto the foundation branch and rerun combined checks. Existing WorkflowTools deposit hover remains advisory; the action handler independently recomputes and validates its destination using the same selector. Any future completion UI must consume observed server inventory changes or errors, never the boolean/requested return as proof of completion.

Before promotion, use a disposable backed-up client fixture to record all live checks above, verify unlimited and unknown permission API values on the target client, and confirm the blocker text and refresh behavior. B07 is an implemented/tested candidate, not a completed live workflow.

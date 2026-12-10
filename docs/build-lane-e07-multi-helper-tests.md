# E07 multi-helper delivery test lane

Date: 2026-12-10. Candidate only; live workflow acceptance remains unverified.

- Branch: `feat/multi-helper-delivery-tests`.
- Isolated checkout: `C:/Users/Owner/.codex/worktrees/roadmap-multi-helper-tests/epu-guild-tools`.
- Foundation base: `8f1ab9a65da0b68b6afd0bff9317decca5c1654a`.
- Exact tested implementation head: `d8fd6648e36d6c8ce8440c2e4fba9e9c8217ff84`. Subsequent lane-record commits change documentation only; obtain publication head with `git rev-parse HEAD`.
- Draft PR: https://github.com/Donaga/epu-guild-tools/pull/127 (base `feat/roadmap-foundation`).
- E02 reference inspected: `a265b186d9c006033bdff6e431d30a66a56a9df8`; its `epu-discord/shared_bridge.py` matches this foundation. No dependency cherry-pick or protocol change was needed.

## Implemented fixture coverage

`tests/test_multi_helper_delivery.py` uses two independent officer Lua clients, unique synthetic signing keys and two provider directories for each helper. Capability negotiation, SavedVariables export, signed uploads, feed staging, Lua inbox imports, snapshot merging and receipt reconciliation use production functions. The fixture clock is fixed; delivery order is explicit, without sleeps or a real provider.

The 25 checks cover duplicate approvals and activity imports, two independent invite-outcome witnesses, replayed receipts, newest-upload selection in both provider enumeration orders, stale-upload revision protection, delayed feed rejection, cross-helper signature rejection, partial incoming JSON, complete-file recovery, interrupted atomic replacement, orphan temporary-file exclusion, retry and independent revocation. Both witnesses legitimately have distinct reporter keys: replay must preserve two witnesses rather than collapse them or create additional records.

All data is synthetic and all filesystem writes made by the fixture are under an automatically cleaned TemporaryDirectory. No private configurations, installed addon, volunteer folders, live provider APIs, Discord messages or real game actions are used. No shared GUI files were edited.

## Validation

- Targeted command: `C:/Users/Owner/AppData/Local/Temp/epu-foundation-tests/Scripts/python.exe tests/test_multi_helper_delivery.py`: PASS, 25 checks.
- Full suite: `python tests/run_all.py`: PASS, 3,093 checks in 141 seconds (including the new 25 checks).
- UTF-8 environment: `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`.
- `git diff --check`: PASS before publication.

## Integration hooks and limits

- `tests/run_all.py` automatically discovers this test; no CI registration change is required.
- Integrator should apply this test and lane record to the current foundation, then run the combined suite. Foundation is advancing independently; validation here is for the exact base and implementation head above.
- No E02 UI wiring is required. Rerun these fixtures if bridge signatures, sequences, deduplication or export contracts change.
- This models concurrent outstanding work with deterministic interleavings. It does not test simultaneous OS threads writing the same target, real provider conflict-file behavior, process restart persistence, cloud latency or network convergence.
- Revocation coverage begins when the signed disable reaches the helper. A disconnected helper cannot learn revocation immediately; no stronger guarantee is asserted.
- Discord rendering/message deduplication remains covered by existing simulation suites, not by real Discord operations here.
- Live WoW, native cloud-provider, packaged GUI, real Discord, release and rollout gates: **NOT RUN**. No merge, release or deployment occurred. E07 has a regression candidate, not verified full live-workflow completion.


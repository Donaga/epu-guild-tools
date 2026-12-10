# E11 pilot-channel contract lane

Date: 2026-12-10. Verified design/local identity-check candidate; runtime pilot opt-in and promotion remain deferred.

- Branch: `docs/pilot-channel-contract`.
- Checkout: `C:/Users/Owner/.codex/worktrees/roadmap-multi-helper-tests-pilot/epu-guild-tools`.
- Foundation base: `ebe06b9e28863b3e058a6b855b07ff331b51bd8c`.
- Exact source/test head: `c8d2b3e246e9b4378ef177c576c3d995c872e3f4`. Subsequent lane-record commits change documentation only; query publication head with `git rev-parse HEAD`.
- Draft PR: https://github.com/Donaga/epu-guild-tools/pull/156 (base `feat/roadmap-foundation`).

## Scope decision and evidence

User explicitly allowed a verified design/contract when current release assets/tooling cannot support a safe pilot. Source inspection found `.github/workflows/release.yml` builds on publication with no prerelease guard for its configured CurseForge step, while `tools/curseforge_upload.py` uses `releaseType: release`. There is no same-byte promotion path. The helper has stable-only selection, numeric versions and no pilot preference/control. Adding only a runtime selector would leave release separation and promotion guarantees unresolved.

The [contract](pilot-channel-contract.md) specifies explicit local user opt-in, stable defaults, independent rollback, guarded pilot distribution, retained artifact identity, E06 evidence and byte-preserving promotion. It makes no claim that the runtime channel or publication workflow is implemented.

`tools/check_pilot_promotion.py` is a practical read-only CLI for comparing two distinct local artifact snapshots. It requires exactly the five existing release files for one numeric version and matching names, sizes and SHA-256, including release.json. It rejects rebuilt same-size bytes, missing/extra artifacts and altered metadata. It never downloads, extracts, executes, writes, publishes or promotes. Its report explicitly leaves live acceptance unestablished and publication unperformed. Local byte equality is not authenticity or safety proof.

## Validation

- `python tests/test_pilot_contract.py`: PASS, 18 checks at the exact source head.
- `python tests/test_helper_auto_update.py`: PASS, existing checksum/package/startup/rollback/privacy checks, using its established inert fixtures and mocked processes.
- Full suite: PASS, 3,086 checks in 74 seconds at exact source head `c8d2b3e246e9b4378ef177c576c3d995c872e3f4`.
- `git diff --cached --check`: PASS before source commit.
- Test interpreter: `C:/Users/Owner/AppData/Local/Temp/epu-foundation-tests/Scripts/python.exe`; `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`.
- New tests exercise the real comparator CLI and existing stable updater selection; prereleases never download or reach health execution. No real binaries were run.

## Integration and unresolved promotion prerequisites

The test runner discovers the new suite automatically. Root may integrate the contract, comparator and tests without changing updater/runtime behavior. E09's practical organizer CLI is independently delivered on PR134; no E09 code or report schema is mixed into this candidate.

Before enabling pilot updates, release ownership must implement guarded build-once distribution and promotion, an explicit persistent local opt-in control/selector, exact artifact provenance retention and post-publication identity checks. Current health/checksum/rollback protections must remain. A changed binary is a new candidate; neither identical source nor the same version is sufficient evidence. Do not rebuild under the claim that the pilot binary was promoted.

E06 live evidence, provider/WoW/packaged GUI/real Discord checks, actual pilot consent and release/promotion: **NOT RUN**. No private config, release secret or live provider was accessed; no merge, publishing, promotion or deployment occurred. E11 remains a contract candidate, not a completed pilot channel.

# E11 pilot release workflow lane

Date: 2026-12-10. Source implementation candidate; no publication or dispatch.

- Branch: `feat/pilot-release-workflow`; PR base `feat/roadmap-foundation` at `ebe06b9e28863b3e058a6b855b07ff331b51bd8c`.
- Dependency: initial design/comparator branch `docs/pilot-channel-contract`, PR156, head `c26d062ca6d241719c64e05250e53ab1c2eb02a5` is included. Do not duplicate its commits when integrating.
- Exact tested source head: `6de3be650c2e3d07db4c03786ee1ac437df28ea3`. Later lane-record commits are documentation only.
- Checkout: `C:/Users/Owner/.codex/worktrees/roadmap-multi-helper-tests-publish/epu-guild-tools`.

## Delivered implementation

Published releases build only when explicitly prerelease and nondraft, using a numeric tag matching source TOC/version/commit. Pilot jobs cannot upload to CurseForge. Attachment refuses existing assets, verifies five payload identities and records a manifest. Explicit main-branch promotion requires reviewed E06 evidence bound to the exact retained release/assets/source, advances stable versions only, downloads and verifies existing bytes, and changes release metadata without rebuilding. Global promotion concurrency prevents different pilot tags racing; per-tag concurrency also excludes a concurrent build. Source changelog and the retained addon ZIP feed CurseForge only after stable identity revalidation. The uploader independently requires the matching promotion receipt.

See `docs/pilot-release-workflow.md` for primary GitHub event/API/concurrency references, evidence fields and deployment prerequisites. No assumption about a promotion-triggered event is required. Direct stable publication deliberately no longer builds assets.

## Verification

- Full `python tests/run_all.py`: **3,119 checks passed in 65 seconds**, at exact source head above.
- New workflow/API guard suite: **33 checks**, all PASS. Existing comparator adds 18 checks inherited from PR156.
- Fixtures verify refusal of invalid/missing live evidence, changed asset bytes/IDs/source, backward stable promotion, duplicate attachment, pilot CurseForge delivery and execution outside workflow context; successful simulated promotion retains bytes/IDs and only patches metadata.
- Both workflow YAML files parse with temporary PyYAML. `git diff --check`: PASS.
- Test interpreter: temporary `epu-foundation-tests` Python environment, UTF-8 enabled. All API/process/payload evidence is synthetic; no publication adapter operated against GitHub.

## Integration hooks and hard remaining gates

- Integrate runtime/UI opt-in PR171 (`feat/helper-pilot-opt-in`) separately. Its selection expects this manifest; no bridge protocol/schema changes are introduced.
- Configure and review `stable-release` required reviewers and protected main/tags. Settings were not inspected/changed. Actual Contents permission and GitHub release mutability behavior need deployment review; API failures stop the path.
- Main must contain human-reviewed E06 evidence for the exact pilot assets before promotion; no valid evidence file is supplied here. Software validates bindings and required PASS values but cannot prove a human observation happened.
- Manual release edits outside these workflows are not serialized or prevented. A failure after metadata mutation stops later distribution and requires operator review, not an invented atomic rollback.
- **Live E06, provider/WoW/Discord, packaged execution, actual pilot, workflow dispatch, release/promotion, CurseForge upload and deployment: NOT RUN.** No private config, publisher secrets or blocked binaries were accessed/executed.

Draft PR: https://github.com/Donaga/epu-guild-tools/pull/172. Initial publication head: 881d9190e032e39dea7516044712682273b502f8. Runtime dependency: PR171. Final documentation-only publication head is available from git rev-parse HEAD and the PR head.


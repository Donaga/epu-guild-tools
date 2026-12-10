# E09 CLI handoff and E11 composed artifact review

Date: 2026-12-10. Review and fixture evidence only.

## E09 practical CLI verification

PR134 final head `9571e2fd093c051be3d1dff1a1fb2a20eb10e047` already includes actual source CLI implementation `e830fd9e8e0797707dc1d05055b1a06649169678`, beyond its original report contract. Use `python epu-discord/helper_fleet.py --config <absolute-private-config> [--json]`. The two fleet suites were rerun: **50 checks PASS**, using only temporary signed fixtures. The implementation validates/project-selects config, emits ordinal labels, and does not read private configs during tests or invent online/version/game-import/provider delivery evidence. Root integration initially contained only the earlier contract; integrate the CLI follow-up as well. `shared_bridge.py` was not edited.

## E11 composed review

The publisher and updater branches from PR172/PR171 compose without a source conflict in an isolated worktree. New `tests/test_pilot_artifact_contract.py` exercises the real attach/manifest, selection, stage and promotion functions together using an in-memory GitHub fixture and inert helper ZIP with mocked health. It checks publisher-produced manifest acceptance, default stable exclusion, staged identity, no activation, retained promoted bytes, no same-version reinstall and stable consumption of the exact tested helper.

- Initial composed tested commit: `3368ba3d2e13fec8d2d0b4cc4f59835cf1b67f6f`; full suite **3,154 checks PASS in 77 seconds**. This baseline composed only the two E11 candidates on foundation, not root's complete roadmap integration.
- Root then integrated both E11 branches at `1684147aa5422d10bbb43e4106a49dfbf8db5895`.
- Rebased test-only head: `ffcae15973ab1e1b4052a4bb57233e2660cb3fa6`; **all eight composed checks PASS again on root's actual integration source**. The full root suite is not claimed by that focused rerun.
- No new producer/consumer defect found in this review. The fixture uses simulated evidence required to exercise code; it is not an E06 live record and is never published as one.

The follow-up targets `feat/roadmap-integration` to show only the regression test and this record; it does not re-propose PR171/172 source. Root owns integration and shared UI. No protocol/schema, private configuration or provider-folder mutation. **E06/live-client/actual pilot consent, executable launch, workflow dispatch, publication, deployment and stable promotion remain NOT RUN.**

Draft PR: https://github.com/Donaga/epu-guild-tools/pull/179. Initial publication head: a16a33c4a6a92101d4fc6f2e88c72f6372f36eeb. At PR creation the remote integration base was still 620dcbc; until root pushes its local 1684147 integration (or descendant), GitHub also displays those inherited commits. The unique follow-up is test commit ffcae159 plus this record. Root's integration checkout and remote base were not altered by this review.


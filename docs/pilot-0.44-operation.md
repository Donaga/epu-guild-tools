# 0.44.0 pilot publication and live-test plan

Published 2026-12-10 at the user's request to deploy the completed build as an opt-in pilot. [Release](https://github.com/Donaga/epu-guild-tools/releases/tag/v0.44.0), [successful build](https://github.com/Donaga/epu-guild-tools/actions/runs/48633959059). Source `f788118cf18136a16211e1061f5f0f2530c24cf0`, release ID `477241678`. All six official assets were downloaded read-only and verified against official digest/size/IDs, the source tag and the bound manifest. Addon and bot/updater allowlist checks passed; helper ZIP has the exact three packaged files and matching metadata. No downloaded executable was run locally.

Stable/latest remains **0.43.3**. Main and installed addon/bot/helper/private configuration/volunteer folders are unchanged. No CurseForge publication, stable promotion or guild-wide automatic rollout occurred. **XP history is not included.** It is a separate unpublished 0.45 candidate. The 0.44 source, tag, assets, manifest and archived scope profile remain unchanged.

## First consenting tester

1. Make a private backup of EPU SavedVariables and retain the previous addon package. Fully quit WoW before replacing addon files; the pilot adds modules. Keep backups and personal paths out of shared helper feeds.
2. Install only `EPUGuild-0.44.0.zip` into the chosen WoW AddOns folder. Restart fully. Do not replace a bot/helper/private connection file merely to test addon navigation.
3. Record version/build/locale, role and source/package hash. Open Bank, Recipes, Member tools, favorites and Gold Tracker; inspect current known stock versus unknown evidence. Test relevant filters and close/reopen layout. Preserve any Lua error exactly.
4. Review a disposable multi-item request and recipient, then prepare an **unsent** mail draft. Check quantities, remaining values and existing attachments manually. Do not send/delete real items for a smoke test. Stop if the game reports a protected-action error.
5. Review an approved disposable activity's local/server dates and native calendar copy; no automatic publication is expected. Observe role/waitlist/preparation and source conflicts. Avoid a real event mutation merely for testing.
6. For helper testing, use one consenting volunteer and a separately authorized isolated test connection/folder. Existing stable helpers need a manual candidate bootstrap to expose new pilot controls; do not enable pilot updates or health observations on their behalf. Observe Discord request, staged feed, game login/reload, saved export, upload and organizer receipt as separate stages. A receipt is not proof of physical completion.
7. Record actual PASS/FAIL/NOT RUN in the [full matrix](live-client-roadmap-matrix.md), bound to these exact package hashes. Stop the failing path and provide redacted error/evidence. Fixes require a new candidate/version, not overwriting the retained pilot. Rollback compatibility and provider arrival remain live checks.

## Remaining unsupported integrations

Questie/Attune readiness stays manual until a supported completion API and authoritative Forever mapping are verified. External Routes exchange stays unavailable until a supported format preserves map provenance and avoid semantics. EPU-owned route exchange/navigation is included and can be tested independently. These excluded capabilities must never be marked live PASS to satisfy promotion.

## Official retained asset identities

| Asset | GitHub asset ID | SHA-256 |
|---|---:|---|
| EPU-Sync-Helper-0.44.0.zip | 862082671 | `ccaff4e1dda472eecb7353e34ce82595da0ae5bcbd2552b5fe42574ead876a1c` |
| EPU-Updater-0.44.0.zip | 862082676 | `35d95b4b19c774c52e331f7679781453349a486f621f8ac3262283241abd8e2c` |
| EPUGuild-0.44.0.zip | 862082672 | `e6601b21e67ec34a383f72402f9e1dfcdd89427c27ec22569e34630e914d60f9` |
| epu-discord-0.44.0.zip | 862082669 | `27daf71ff765bfa881e51217e123d62de77a0b27a97d2b78d6569b5ca95cb6a0` |
| pilot-manifest.json | 862082791 | `4e2976bdbf244ab5825fbf55808fed78874944fa94ca68a4ba3c49cdc9a1fd7f` |
| release.json | 862082670 | `7a489d26f53b8acba33d206a470d0beed1da1ff3caaf0a4e729de36f483c21c4` |

`pilot-manifest.json` binds the five payload identities, release ID, source commit and archived 0.44 gate profile. The source-audit ZIPs in the earlier build report are separate and cannot substitute for these retained pilot bytes. All actual live acceptance results remain **NOT RUN** until observed and recorded; this publication record supplies no promotion approval.

Some 0.44 packaged development-documentation links point to main, where the candidate documentation is not yet merged. Use the exact-source documentation URLs in the release notes until that documentation lands; the retained ZIPs are not overwritten to change links.

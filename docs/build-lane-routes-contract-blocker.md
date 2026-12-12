# Remaining Routes contract blocker: bounded release inspection

> **Historical report.** Current released/partial/pending status is in the [December 12 ledger](roadmap-status-2026-12.md) and [follow-up](roadmap-follow-up-2026-12-12.md). Earlier candidate, unreleased, blocked and NOT RUN statements below describe their original inspection date, not the complete current product.


Documentation-only lane `docs/routes-contract-blocker`, based on integration `ad8c8463260f0f606e7a035f136d18746b49395a`. This adds archive-level evidence, not a review-date/catalog refresh or a release. EPU-owned exchange/navigation remains separate and functional; no third-party adapter code is proposed.

## Exact primary artifacts inspected

| Official release artifact | Verified archive evidence |
|---|---|
| [Routes v1.9.1](https://github.com/Nevcairiel/Routes/releases/tag/v1.9.1), `Routes-v1.9.1.zip` | 275,043 bytes, 94 entries. SHA-256 `80d1dd3ff4ac5ecb9509552f64ee924f9a0d9401c99c37875e0d02afb7742430`. Annotated tag resolves to `5c96a32a4d1be93a8f54e3e5cde7b8cd2ac41626`. Packaged TOC declares v1.9.1, interface 16001 among other clients, and All Rights Reserved. Non-library documentation inventory contains CHANGELOG.md; no packaged README or integration API document was found. |
| [Routes Import/Export v1.0.15](https://github.com/CallanWIT/Routes-Import-Export/releases/tag/v1.0.15), `Routes-Import-Export_v1.0.15.zip` | 18,063 bytes, 20 entries. SHA-256 `20c4bb38903ad5d5d79be2d71449f2890330d9ac91c9efb51a5994618bc6e437`. Packaged TOCs declare interfaces 120105, 40400, 50504, 30403, 11509 and 20506; none declares 16001. The TBC TOC still labels v1.0.14 within this v1.0.15 archive. This does not establish exact Forever support. |

Archives were read in memory only: filenames, TOCs and selected implementation text. Nothing was extracted, installed, executed or copied into EPU; no provider database or route fixture dataset was read.

## Why the remaining blocker is substantive

- Core exposes internal operations such as `Routes:RecreateRoute(mapFile, routeName)`, `Routes:ApplyTabooToRoute(zone, taboo_data, route_data)` and `Routes:UnTabooRoute(zone, route_data)`. Their existence does not establish a supported external exchange schema or lifecycle. No versioned public route read/export/import signature was verified in the reviewed release/core/documentation.
- Extension source defines **local** `serialize(data)`, `deserialize(exportString)` and `importRouteData(data)`. Import assigns into `Routes.db.global.routes` and options/route-key structures; normalization clears both taboo association fields. Calling those internals or writing SavedVariables would not meet the requested supported contract and could lose avoid semantics.
- The [release README](https://github.com/CallanWIT/Routes-Import-Export/blob/v1.0.15/README.md) describes the player's copy/paste UI. The inspected serialized envelope carries project labels and RouteZone/internal RouteData, without a verified map-content revision, capture-age provenance or lossless avoid-region contract. Core client-interface support is not a data revision. EPU's destination-exclusion circles are not Routes polygon taboos.
- Both [Routes](https://www.curseforge.com/wow/addons/routes) and the [extension publisher](https://www.curseforge.com/wow/addons/routes-import-export) label their packages All Rights Reserved. No permission to bundle third-party route databases was verified. This does not itself prohibit calling a supported API; that API and data contract remain unverified independently.
- The publisher Wiki link redirects to the source repository; GitHub's core README endpoint returned 404. The [official WowAce project](https://www.wowace.com/projects/routes) returned **HTTP 403**. That is an access limit, not proof that inaccessible documentation is absent. No bypass or repeated scraping was attempted.

**Decision:** retain the Routes adapter/avoid-exchange blocker. To reopen: an authoritative versioned external signature or documented exchange format with ownership/lifecycle, map/client revision semantics, lossless avoid treatment and data-origin/license rules, plus verified Forever compatibility. Do not invent a contract from visible internals. No additional research loop, installation or code change is justified by these results.

Validation: source/artifact inspection and `git diff --check`; runtime tests are not applicable to this documentation-only change. Live/E06 gates remain **NOT RUN**. Draft PR and exact commit are reported in the handoff.

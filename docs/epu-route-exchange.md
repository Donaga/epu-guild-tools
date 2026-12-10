# EPU route exchange v1 (review only)

Open `/epu routexchange [itemID]`. Enter a known Herbalism or Mining item ID and choose **Export my points** to copy your personally recorded locations in the current zone. Copy manually; EPU sends nothing. Paste an EPU export and choose **Review pasted text** to inspect all coordinates and context. Opening the window reads no personal catalogue or optional-provider data. Editing the text invalidates the review; closing clears its text and snapshot.

This is an EPU-owned format, **not a Routes adapter**. Import means parsing into a transient review, not installing a route: no Save, Apply, Start, guild broadcast or automatic movement occurs. Existing route points, skips, avoids and measured sessions remain untouched. The candidate deliberately does not create a route execution or imported-catalogue workflow.

Only `cdb.herbSpots[currentMap][item]` (EPU personal recordings, including ores) is exported. Bundled, guild, GatherMate2 and Routes data are excluded. The source label on received text is an unauthenticated sender claim. Personal recordings lack observation timestamps; source age, map revision and data revision stay unknown. Copying/exporting does not refresh their age. Recording order is not an optimized itinerary; points do not prove live nodes, accessibility or safe paths.

## Exact format

The header contains 13 colon-separated fields, followed by one coordinate pair per line:

```
EPUROUTE:1:UiMapID:2:16001:37:unknown:unknown:unknown:personal-recordings:2447:2:none
20000,20000
50000,20000
```

The example is synthetic, not a route recommendation or a verified project identity for a particular installed client. Fields are marker, wire version, map namespace, WOW_PROJECT_ID, client interface, UiMapID, map revision, data revision, source age, declared source, item ID, point count and avoid format. Version 1 accepts only the literal unknown revision/age fields and `none` avoids. Coordinates are integer x/y on a 0-100000 grid, rounded to 0.00001 normalized precision on export. All points use the header map. No free text, executable code, compressed data or other serialization is accepted.

Bounds: 4096 input bytes; 1-200 unique points; coordinate endpoints inclusive. Oversized, invalid, duplicate or quantization-colliding personal records fail the whole export, with no truncation. Import rejects unsupported header fields, extra/blank records, mismatched count, invalid coordinates, markup, unknown gathering items and avoid payloads. CRLF and one terminal newline are accepted. No cross-version migration is attempted.

Import/export requires readable HereBeDragons player coordinates and a C_Map zone (`mapType=3`), with known project/interface IDs. The received project, interface and UiMapID must exactly match the current client and zone. Unknown/continent/other-map contexts fail closed. This intentionally limits review to the current outdoor zone; interface equality does not verify map content revision. These are defensive eligibility checks, not a live compatibility certificate.

## Integration

Load `RouteExchange.lua` then `RouteExchangeUI.lua` after UI and slash handlers. `ns.ShowEpuRouteExchange(itemID)` opens the independent window. Pure consumer entry points: `ExportPersonalEpuRoute(itemID)` returns text or nil/reason; `ReviewEpuRouteText(text)` returns a fresh review or nil/reason; `EpuRouteReviewLines(review)` renders a successful review. No protocol ID or shared UI change is needed. Do not pass the received review to route execution without a separately reviewed explicit-use design.

## Renewed Routes research: 2026-12-10

- [Routes core](https://github.com/Nevcairiel/Routes/blob/5c96a32a4d1be93a8f54e3e5cde7b8cd2ac41626/Routes.lua) and [TOC](https://github.com/Nevcairiel/Routes/blob/5c96a32a4d1be93a8f54e3e5cde7b8cd2ac41626/Routes.toc), current upstream HEAD checked again, still provide no verified supported versioned exchange API. [Publisher](https://www.curseforge.com/wow/addons/routes) lists v1.9.1/Forever and All Rights Reserved. The TOC includes interface 16001; that is not a data/map revision.
- A separate [Routes Import/Export extension](https://www.curseforge.com/wow/addons/routes-import-export) documents a user copy/paste workflow and marks its package All Rights Reserved. It is not a core public API. Reviewed [source at 3c6b075c332908528894b1d2768dcb9c90753c3d](https://github.com/CallanWIT/Routes-Import-Export/blob/3c6b075c332908528894b1d2768dcb9c90753c3d/RoutesImportExport.lua): local functions serialize internal RouteData via AceSerializer/Base64 and import by writing `Routes.db.global.routes` and option structures. Normalization clears taboo associations. Its format supplies project labels but no verified map revision or source-age provenance. The reviewed [TOC](https://github.com/CallanWIT/Routes-Import-Export/blob/3c6b075c332908528894b1d2768dcb9c90753c3d/RoutesImportExport.toc) identifies v1.0.15 and interface 120105; exact Forever behavior is unverified.
- No third-party database or implementation is copied, installed or redistributed. Neither extension internals nor matching coordinates establish supported adapter semantics or license provenance for imported databases. Routes polygon taboos remain distinct from D07 destination-exclusion circles. The prior [interoperability blocker](gathering-interoperability-2026-12.md) remains for actual Routes/avoid exchange; this EPU review format does not resolve it.

All live client/rendering/clipboard/localization and E06 checks: **NOT RUN**. Synthetic tests validate bounded parsing and simulated controls, not live travel or unseen node detection.

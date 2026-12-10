# D10 gathering interoperability evidence — 2026-12-10

## Implemented candidate

Route points carry `mapID` and a `sources` set: `bundled`, `personal`, `guild`, `gathermate`. Existing coordinate quantization still deduplicates nearby positions; all contributing origins survive. Counts overlap and must not be added to obtain the unique-location count. Guild attribution is a category, not a member identity. Nothing is saved or shared by this change.

`GatheringRoutePreview(item, profession)` retains its first three returns and adds a fourth evidence record: unique count, source counts, UiMapID, client interface when available, GatherMate2 addon version when used, historical=true, and explicit unknown map/data revisions. Addon version and client interface are **not** versions of the recorded map data. Existing bundled file comments record original build provenance; this candidate does not invent per-point revisions absent from the coordinate contract.

Starting a route prints this evidence. `/epu route sources` repeats the active route's snapshot without rereading provider nodes. Deferred GatherMate failures discard both new coordinates and overlap-source tags while retaining standalone EPU points. The candidate reuses E05's guarded nodes/decode/name contracts; no new optional contract is registered.

## Sources checked

Checked the actual installed **source and TOCs only**, under `C:/Program Files (x86)/World of Warcraft/_forever_/Interface/AddOns`. No SavedVariables, private node records, game process or live APIs were read. No third-party code/data was copied into this repository.

| Component | Local observation | Primary publisher/source evidence |
|---|---|---|
| GatherMate2 | TOC version 1.52.7, interface list includes 16001. `GatherMate2.lua` SHA256 `BA67C14A90B5A254B2A2C539DB34C25882EF8B76FFE59F5B5FA2690382F7DCFD`. | [Publisher](https://www.curseforge.com/wow/addons/gathermate2) lists Forever and 1.52.7. [Source](https://github.com/Nevcairiel/GatherMate2/blob/0d5bc6b161f2738285b127cc355a26f0fa6d9b59/GatherMate2.lua), HEAD resolved during review. |
| GatherMate2_Data | Mainline TOC reports interface 16001, version v2026-12-10, load-on-demand, and Forever file paths. Contents of node data were not inspected. | [Publisher](https://www.curseforge.com/wow/addons/gathermate2_data) lists v42.0 with Forever support and describes Wowhead/player-derived data. Local version differs: package identity/lineage and imported point origins are unverified. |
| Routes | Not installed in this Forever AddOns directory. | [Publisher](https://www.curseforge.com/wow/addons/routes) lists v1.9.1 and Forever. [TOC](https://github.com/Nevcairiel/Routes/blob/5c96a32a4d1be93a8f54e3e5cde7b8cd2ac41626/Routes.toc) includes 16001. HEAD resolved during review. Publisher support is not an EPU integration test. |

## Verified read semantics and version limits

Installed GatherMate2 source confirms method calls `GetNodesForZone(zone, nodeType, true)` returning a Lua iterator/state/control tuple, `DecodeLoc(id)` returning normalized x/y, and `GetNameForNode(type, nodeID)` returning the localized name. These are the already-used E05 calls. The [upstream Routes GatherMate plugin](https://github.com/Nevcairiel/Routes/blob/5c96a32a4d1be93a8f54e3e5cde7b8cd2ac41626/Plugins/GatherMate2.lua) uses the same reads and has a Forever vanilla-locale fallback. No promise is made about future releases.

Those returns do not identify a point's acquisition date, originating import pack, content/map revision, or live node availability. GatherMate's `db.global.data_version` is used by source migration steps; it is not a verified map-content revision or freshness timestamp. The candidate does not read that private database field or treat installed GatherMate2_Data's version as provenance for all GatherMate points.

## License findings and exchange limitation

- GatherMate2's [license file](https://github.com/Nevcairiel/GatherMate2/blob/0d5bc6b161f2738285b127cc355a26f0fa6d9b59/LICENSE.txt) says GPL-2.0-or-later; its [TOC](https://github.com/Nevcairiel/GatherMate2/blob/0d5bc6b161f2738285b127cc355a26f0fa6d9b59/GatherMate2.toc) and publisher label ARR. The installed package shows the same discrepancy. This is recorded as conflicting provenance, not resolved permission to redistribute.
- Routes' TOC and publisher mark All Rights Reserved. GatherMate2_Data's publisher also marks All Rights Reserved and attributes third-party/player data. No license allowing EPU to bundle these datasets was verified. No third-party code/data is bundled here.
- [Routes core](https://github.com/Nevcairiel/Routes/blob/5c96a32a4d1be93a8f54e3e5cde7b8cd2ac41626/Routes.lua) exposes internal route/selection/cluster/taboo structures. Taboo regions are polygons with route associations; D07's 100-yard circles filter destinations only. These are not interchangeable path-avoidance promises. A supported, versioned import/export contract was not verified in the reviewed core/plugin/TOC or publisher-linked wiki (which redirected to the repository).

**Routes import/export and avoid-region exchange remain unimplemented.** Needed before implementation: supported exchange contract or explicitly reviewed version-specific adapter, map/coordinate and circle/polygon semantics, data-origin/license rules, non-mutating preview and explicit application, plus synthetic compatibility tests followed by the E06 live gate. Do not write another addon's internal database or claim exchange merely because both projects support Forever.

Historical points do not establish unseen live nodes, harvests, safe paths or optimal travel. Standalone EPU routes remain available without either optional addon. Live-client verification: **NOT RUN**.

## EPU Guild Tools 0.47.2

### Camping: find the right boss
The Camping page now covers 26 blueprints across all twelve professions. Each entry shows the dungeon and boss, including missing tier-two stations and corrected tier-three names. Campfire and Tanning Rack skill requirements are corrected. Conflicting alternate drops are explicitly labeled.

Previously marked, unchanged blueprint names retain their learned state. For corrected names, mark the blueprint again only if you actually know it.

### Attune progress
Repeated step IDs in Attune no longer hide all progress. Independently stored percentages remain visible; counts for ambiguous chains stay unavailable. This is read-only evidence and does not grant dungeon eligibility.

### Updating and testing
From 0.47.1, update then `/reload` when convenient. If upgrading from a version without XP, reputation or quest-progress files, fully restart WoW.

Check Camping for a profession you know, then open Quest progress and choose Read Attune progress. Report the percentage and any remaining warning.

### Release status
This is a pilot while the remaining live checks are unverified. The helper EXE has passed hosted packaging checks, but its launch on the owner's PC returned Access denied; local helper startup and volunteer roundtrip are not confirmed. No stable/CurseForge promotion or security bypass is included.

Source references: [camping review](https://github.com/Donaga/epu-guild-tools/blob/fix/camping-drop-sources/docs/camping-sources.md). Full changes: CHANGELOG.md.

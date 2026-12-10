# EPU Guild Tools 0.45.1 - XP pilot fixes

Pending checks/publication. Fixes reported during live testing of the 0.45.0 pilot: blank scope/"Realm is unknown" for Forever's realm-less characters, clipped coverage/help text, crowded final chart dates and overlapping Gold/XP windows after switching.

Region identity must come from verified public game APIs; unavailable identity stays unknown. Earlier unknown-scope XP remains saved separately and is not reassigned. History is private.

This patch changes existing files only. If 0.45.0 already loaded both XP modules after a full game restart, `/reload` can apply the updated Lua code. A first installation from an older addon still requires a full restart for new modules. Retain backups; no saved-variable deletion/reset is part of this fix.

Stable remains 0.43.3; existing pilots and their profiles/assets are unchanged. Exact-package live checks remain necessary before stable promotion.

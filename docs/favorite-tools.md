# Favorite tools (A09 candidate)

Open **Find a tool** with `/epu tools`. Each result now has a **Pin** button. Pinned tools appear first, in the order you pinned them. **Unpin** removes a favorite. The **Favorites** switch shows only your pinned tools; search works inside that list. Turn Favorites off to search every tool again.

You can pin up to **12 tools per character**. Favorites survive the character SavedVariables reload/startup path and do not add entries to the main navigation. Clicking a tool or pressing Enter on one matching result still runs its existing command. Pinning does not run a command.

Only known built-in tool IDs are stored in `EPUGuildCharDB.toolFavorites` (version 1). Names, queries, selected players, message content, private connection data and arbitrary commands cannot be favorites. Favorites are not sent in guild sync or helper payloads. Unknown future formats are left untouched; unknown/malformed IDs are not executed or displayed as favorites.

The launcher reuses its nine result/pin button pairs. Favorite-only empty results explain how to return to all tools. This candidate changes `WorkflowTools.lua`; it does not add a new main window tab or alter shared UI layout ownership.

Validation: `tests/test_tool_favorites.py` uses actual Pin/Unpin/filter/search/paging/Open/Enter controls, initializes a fresh addon runtime from character SavedVariables, and checks character isolation, allowlist rejection, defensive copies, malformed/future versions and the 12-item cap. This is automated startup/control verification; live WoW visual validation remains unperformed.

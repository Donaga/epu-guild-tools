# Safe UI profiles (A11 candidate)

Open `/epu profiles`. **Member UI**, **Officer UI** and **Helper UI** are choices of display/filter defaults, not permissions. Anyone can inspect them; none grants a guild rank, invite ability, helper authorization or Discord access.

1. Choose a preset, or paste a profile and press **Preview pasted settings**.
2. Read each before/after value. Nothing is selected automatically.
3. Click **Select** only beside settings you want to change, then **Apply selected**.

**Export mine** creates copyable text containing only the supported settings below. Copy/paste sharing is manual; the addon does not post it or create a public file.

## Version 1 scope

- Recipes: online crafters, guild crafters, skill-ups, usable now, show excluded, required-level filter.
- Activities: board, mine only, near my level.
- Notifications: delivery mode, sound, reminder lead in minutes.

Market settings are excluded until a dedicated live-state adapter exists. Profession/category text, search queries, selected players, private notes, account links, locations, bookmarks, favorite IDs, quiet hours, mutes, helper connections/secrets and role grants are excluded. Unknown field IDs or invalid values reject the whole profile; unknown future profile/filter formats are not overwritten.

The text starts with `EPU-UI-PROFILE:1`. `@default` resets one reviewed field to its schema default. Text is parsed as a bounded data format, never executable Lua.

## Safety and recovery

Preview and export do not change SavedVariables. A preview is bound to the current character/guild and current supported settings. Changing pasted text, opening a newer preview, closing the window, switching character/guild or changing relevant preferences makes an old apply callback unusable. Editing returned preview rows cannot alter the internal reviewed values.

Only explicitly selected values apply. Recipe/activity changes update live state and saved filters together, so the next normal refresh/logout does not restore old filters. Unselected private preferences remain. If a saved-filter write fails, the previous saved-filter object is restored before live fields or notification values are changed.

This is an in-memory failure rollback, **not a durable backup or full undo history**. No automatic E03 backup is created: the backup interface is still a separate candidate. Before manual recovery/replacement of actual saved files, use a verified backup and follow the saved-data recovery procedure. This module never overwrites active WoW files.

## Implementation and validation

`ProfileSettings.lua` owns its window and data-format logic. `FilterPreferences.lua` exposes the pure `ValidatePageFilterValue(page,key,value)` validator using its existing schema; validation itself performs no writes. `UI.lua` and `CommunityUI.lua` are unchanged. Launcher integration can add the existing `profiles` slash command as a built-in tool.

`tests/test_settings_profiles.py` exercises actual preset/preview/selection/apply/export/paging controls, private-field exclusion, selected-only changes, default clearing, future-format preservation, stale-callback guards, failed-save rollback and unchanged permissions. Existing preference/workflow tests remain required. No live visual/localization/large-font validation or deployment has occurred. Because this candidate adds a file to the TOC, fully restart WoW after any eventual release installing it.

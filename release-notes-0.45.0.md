# EPU Guild Tools 0.45.0 — unreleased XP history candidate

The [0.44.0 pilot](https://github.com/Donaga/epu-guild-tools/releases/tag/v0.44.0) remains a separate immutable build. This candidate adds personal XP history; it has not been published or installed. Stable remains 0.43.3.

Open **XP history** in Member tools, Find a tool, Gold Tracker, or `/epu xp`. View daily/weekly/monthly XP and source percentages; hover or click columns for recorded amounts. Switch this character/all locally recorded alts on the current realm. This login's XP/hr and level ETA always refer to the current character.

Observed XP changes determine totals. Native quest, named-kill and exploration evidence can annotate a matching gain; unsupported or conflicting evidence stays Other / unclassified. Rested/bonus XP is included in observed awards and is not added again. Gaps/multiple-level baseline changes remain unobserved rather than guessed.

Raw entries are bounded; older data retains hourly detail for 90 days and permanent daily/source summaries. Archived daily data cannot recreate hourly awards. Tracking starts after installation; history is private and is not sent to guildmates or Discord.

This adds files: fully quit and restart WoW after eventual installation. Read the [live acceptance checklist](docs/xp-history-live-checks.md); simulations and existing 0.44 pilot evidence do not establish a live XP pass.

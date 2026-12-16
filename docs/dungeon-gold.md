# Dungeon drops and gold

Open Member tools > Dungeon drops and gold, Gold tracker > Dungeon runs, or
`/epu dungeonloot` (`/epu dungeongold` and `/epu runs` are aliases).

EPU starts a private current-character run on entering a five-player dungeon.
Only personal localized loot-received messages are recorded. Party loot,
crafting, trade messages, raids and outdoor loot are excluded. Duplicate chat
line IDs are ignored. Identical real drops with different IDs still count.

The existing gold ledger supplies observed cash changes exactly once. Loot and
quest gold share its existing category; this view cannot distinguish them.
Repairs recorded inside the run are subtracted for the displayed cash rate;
unrelated cash movements and bank/alt transfers do not inflate it. Opening this
view does not add transactions to the original gold tracker.

Unsold loot has a separate current vendor-price estimate; unavailable cached
prices remain unknown. This is neither AH value nor earned gold. Subsequent
sales and repairs outside the dungeon are not linked back to a run. Loot is
not associated with a guessed boss or credited before it is received.

Leaving pauses the run. Returning to the same dungeon/difficulty within fifteen
minutes resumes it without outdoor time. A different dungeon or a longer gap
finishes the previous run. Use New run after a reset because the client does
not reliably identify a new copy of the same dungeon. Finish run saves it
and suppresses automatic restart until you leave or explicitly start another.
Reloads retain observations, excluding offline time. This tracks only the part
of a run observed with EPU loaded.

Recent detail retains 100 runs with up to 512 distinct item IDs each. Completed
daily totals have no automatic expiry and are available as Today, 7 days,
30 days and All time. Summary runs use their finish date in computer local time.
Current and paused runs are displayed separately until finished. Data stays in
the character's SavedVariables and never syncs to the guild or Discord.

## Live checkoffs

- [ ] Open outside a dungeon: no active run or unexpected loot.
- [ ] Enter a dungeon; its name appears. Loot a stack and a single item; compare
      quantities with chat. A party member's drop must not count.
- [ ] Loot gold; compare with Gold tracker. Opening either window must not
      increase its totals. Quest rewards share loot/quest gold.
- [ ] Hover an item and verify its tooltip. Missing prices stay unknown.
- [ ] Leave briefly and return: same run, no outdoor gold or outdoor time.
- [ ] Reload in the dungeon: previous drops/gold persist and new drops add once.
- [ ] Finish run, reopen it from Recent runs, and compare completed totals.
- [ ] Reset and choose New run; confirm the previous run stays separate.

Unreleased feature. Automated tests do not establish live behavior.

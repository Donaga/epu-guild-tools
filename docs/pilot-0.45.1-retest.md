# 0.45.1 XP pilot: short retest

This fixes the reported 0.45.0 XP window issues. Published pilot: https://github.com/Donaga/epu-guild-tools/releases/tag/v0.45.1 . The addon has been installed and its files verified on the tester's PC; no game reload was forced. Stable remains 0.43.3. Post-fix live results are **NOT RUN** until observed.

Because the tester already fully loaded 0.45.0, this patch changes existing Lua files only. **Use `/reload` for this update.** A first installation from a version without the XP files still needs a full restart.

- [ ] Run `/reload`, then `/epu xp`.
- [ ] Confirm the heading shows **Region 1** (the tester's read-only region API probe returned 1), rather than a blank label or Realm is unknown.
- [ ] Confirm the coverage/help paragraphs wrap and can be read completely. Scroll with the mouse wheel if the content is taller than the window.
- [ ] Select **Monthly**. Confirm the final date labels are separated and stay inside the graph; hover/click still shows each column's full time/amount.
- [ ] Click **Gold tracker**, then **XP history**. The selected tracker should be brought forward without the previous one covering it. Unrelated windows are not closed.
- [ ] If the window looks correct, earn one ordinary XP award while playing normally. Wait about 3 seconds and compare the recorded gain with the native XP bar/message. Rested/bonus is counted once; Other / unclassified remains valid when source evidence is ambiguous.
- [ ] Record PASS/FAIL/NOT RUN separately for display and XP amount/source. Preserve any Lua error text; do not delete history or reset saved variables.

Earlier unidentified-scope XP is preserved separately and is not assigned to Region 1. A separate explanatory line appears when such saved XP exists. The live API probe verifies the reported region value only; it does not establish a post-fix UI/XP pass.

Verified release source: `32317831e328e9602177c38dc91fbaf66a2f4c01`.
Addon ZIP SHA-256: `add886bf21757593ff0e9c9d91a6473108641e15dbbbd1137ef05b4d1f854660`.
All 6,330 local checks and all six source CI checks passed. Release build 48644490560 succeeded; all six official assets and manifest/source/profile binding were verified. Installation verified 132 package files, preserved both inboxes and saved data, and retained the previous addon plus a private on-disk backup. Bot/helper configuration and installed programs were unchanged. Earlier pilots/profiles/assets remain unchanged.

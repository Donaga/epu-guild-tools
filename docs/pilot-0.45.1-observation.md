# XP live report and 0.45.1 follow-up

User screenshots from the 0.45 pilot established that the window opens/monthly view renders, but the realm heading is blank, coverage/help text is clipped and final monthly labels crowd together. A separate user screenshot confirms the read-only `GetCurrentRegion()` probe returns 1. No screenshot was copied into the public repository and no player saved data was read to diagnose it.

The realm-less assumption and layout were corrected in 0.45.1 with conservative region identity, separate unscoped totals, wrapped measured paragraphs, sparse measured date labels and tracker window switching. All 6,330 automated checks passed; the original failed 0.45 observation remains recorded separately from the not-yet-observed 0.45.1 outcome. Published source 32317831e328e9602177c38dc91fbaf66a2f4c01 and its profile are retained unchanged.

Release 48644490560 completed successfully. All six official assets were verified; the addon was installed on the tester's PC, with 132 files matching and legacy/separate inboxes preserved. A pre-patch 0.45 backup and prior installed tree are retained privately. Saved variables, bot/helper settings and running game were not changed. Since no module-list entries were added, player-chosen `/reload` can apply the patch to the already bootstrapped client.

Follow [the short retest](pilot-0.45.1-retest.md). Actual post-fix visual/source/amount acceptance is **NOT RUN** until the tester records it. The API value 1 alone is not a full XP pass; stable remains 0.43.3 and no main/CurseForge promotion occurred.

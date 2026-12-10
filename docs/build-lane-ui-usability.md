# Player-controls integration lane

Candidate only; stable remains 0.43.3. Base: feat/roadmap-foundation / PR117. No live-client checks, merge, release or installed-file changes.

Implemented and connected to actual UI: A04 character/page filter preferences; C02 explicit repeated-time choices and local/UTC/server preview; C03 per-participant signup authority/conflict evidence; C04 calendar field differences and explicit organizer review. All require live-client validation before stable promotion.

Automated validation: full isolated Windows suite **3,206 checks passed in 122 seconds**, inherited UTF-8. Actual callbacks and rendered text are included. The first combined run caught an old test requiring ordinary activity navigation to reset to All; updated it to the intentional A04 remembered-board behavior. A dedicated calendar-pane test caught a comparison block placed in the general event pane; moved it into the calendar pane and reran. Pooled buttons explicitly reset enabled state when reused.

UI state persists only allowlisted character choices. Search, people, event dates/drafts, notes, bookmarks and spending inputs are not copied into preferences. Calendar review never publishes/edits/cancels native events. Repeated times must be explicitly chosen; nonexistent clock times cannot save. Server display remains based on the current observed realm offset.

Root continues as shared UI owner. Other candidates remain separate; this branch does not include D01/D02, E02/E03, D03 or E05 unless later explicitly recorded.

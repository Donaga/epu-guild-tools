# Bank ledger and event preparation controls

Candidate composition: B06 read-only ledger implementation from PR129 plus C06 personal event-preparation implementation from PR138, on the integrated calendar/waitlist UI branch (PR133). No private/live files changed. TOC load-order conflict resolved by retaining both new modules after WorkflowTools.lua; no module discarded.

The bank item pane offers Availability details. Its separate scrollable ledger preserves canonical arithmetic, snapshot provenance, unknown-material warnings and donation caveats, with a bounded set of explicit request/donation links. Callbacks recheck records before opening them. This is accounting evidence, not a reservation or action preflight.

The existing Dungeon preparation pane now renders timestamped current-character steps, supply shortages distinct from canonical shared bank availability, known lockout resets, and current navigation actions above its retained group overview. Each action revalidates existing evidence before navigating; no requests, approvals, messages or movement are automated. Missing observations remain explicitly unknown. Catalog scope/recipient/quest ambiguity limits remain those of C06.

Ten new actual-control tests passed, plus the 21 ledger and 32 preparation regressions. The absent-B06 test now explicitly removes that optional API in its fixture, so it also tests absence correctly on integrated stacks. Full regression result is recorded below when complete. Live WoW, actual stock/quest/lockout APIs, readability and client-role gates remain NOT RUN.

Final combined validation: **3,302 checks passed in 76 seconds** in the isolated Windows/Lua 5.1 environment. Guide registry generation remains checked by CI. No live client actions were performed.

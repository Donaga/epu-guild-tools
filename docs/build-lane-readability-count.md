# Composed readability count regression

2026-12-10. Base integration `1684147aa5422d10bbb43e4106a49dfbf8db5895`. Fix branch `fix/readability-composed-count`; exact test fix `38f066c758a3d621e6ae97fb71f315226d00c9f7`.

Reproduced the reported failure on this exact base. Diagnostic instrumentation attributed 1,200 writes to the 12-font preview and 12,152 to UI ApplyReadability across 100 clicks in one run. Registry snapshots varied among 123, 119 and 107; final snapshot was 107. UI was hidden, GoldTracker was not created, and neither Layout nor the gold refresh callback wrote fonts. The previous expectation incorrectly multiplied the final live weak-registry snapshot by 100. Synthetic parent mocks do not retain every child font object, so unreachable objects can leave the weak registry during Lua collection. Timing of collection affects the exact diagnostic totals.

The fix does not raise a tolerance or replace the assertion with a measured average. Every click must write exactly 12 preview fonts plus that pass's main registry visits. Every pass must stay within the warmed registry bound. Each observed font object must receive exactly one SetFont call per click. The summed per-pass expectation must equal the measured total. The fixture deliberately forces collection every ten clicks. Existing GetChildren/GetRegions traps, zero widget allocation, no added timer/per-frame hook and runtime-error checks remain. New assertions explicitly verify the hidden-main/unopened-gold scope.

Executed: `tests/run_all.py readability` **69 checks passed** (module 34, actual main/Gold integration 35). `git diff --check` passed. The actual integration fixture retains narrow/long label checks, pooled paragraph reset, actual graph hover linkage and repeated size-change zero-growth checks. No addon source or shared UI files changed. Root owns full combined-suite validation; this candidate does not claim another full-suite run. Live gates **NOT RUN**.

No integration hook required: take the focused test commit. UI.lua, GoldTracker.lua and test_readability.py ownership returns to root on handoff.

Draft PR: https://github.com/Donaga/epu-guild-tools/pull/182. Initial publication head: `ec6ac2735cf811eff29095237fe82fcc35afafad`. Subsequent bookkeeping is documentation-only.

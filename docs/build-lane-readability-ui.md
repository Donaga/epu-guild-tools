# A07 participating main-window and gold graph integration

Candidate date: 2026-12-10. Branch: `feat/readability-main-ui`.
Base: integration `0c4c1ff202de93fe8cbb2742e8eb358f2ad43a1a`.
Includes the A07 module commits from `feat/readability-controls` and the complete D04 navigation branch through `1b31cc34f78c202dd0f57a3dbddad02c5c415a23` (merge `2f0e0d8`).
Product/test head: `208d0582e27598ac189aece33f3369ad88f7aa49`. Initial publication head: `4114d3a90384ac62b40751948647a76b240ad915`. Draft PR: https://github.com/Donaga/epu-guild-tools/pull/164 (base `feat/roadmap-integration`). Subsequent documentation-only publication bookkeeping does not alter the tested source head.

## Behavior and integration contract

`/epureadability` opens the character preference window. `ns.OpenReadabilitySettings()` is the optional root navigation hook; no shared navigation was changed here. Standard (+0), Large (+2), Larger (+4) are saved in `ns.cdb.readability`, version 1. Future preference versions are preserved and rejected by the setter. No network protocol changed.

The main UI factories explicitly register their own font objects with original design size/path/flags, using weak keys. Shared InterfaceFont/Button/Input exports stay outside this registry so independent chat/log/rate panels retain their policies. Main-toolbar adoption is explicit. Login, showing the main window, and an explicit preference change apply the registry; ordinary refresh does not walk it. There is no frame-tree recursion, per-frame application, persistent widget cache, or shared font-object mutation. Custom details text is excluded and reset to its original normal font when the paragraph is reused. Existing locale/failure fallback is retained.

Main row title/subtitle height, details paragraphs/buttons, composer rows, toolbar wrapping, navigation dimensions, and scroll bounds account for the selected size. Standard main-window geometry remains the baseline. Home cards keep their existing single-line labels with taller rows; clipped names retain existing tooltip behavior. This is scoped participation, not a universal text-fit promise for all independent addon panels.

Gold Tracker opts its own pooled fonts/buttons into sizing, keeps original pool keys, wraps its rows at 480 pixels, and measures enlarged paragraphs. Every positive pie category gets at least one of 90 display segments, with a leader to a number matching the actual legend row. The display quantization does not change amounts or percentages. Legend hover shows the recorded category/amount. Spending bars use adjacent text; trends explicitly identify income as the left mark and expense as the right mark in both heading and hover. Unknown buckets, coarse daily precision, archive coverage, Previous/Current/Next, exports, budgets and clear confirmation remain intact. The existing D04 480-pixel coverage wrapping is preserved.

Root owns the next integration step: optionally add the settings entry using `ns.OpenReadabilitySettings`; preserve `ns.ReadabilityChanged` and `ns.RefreshGoldReadability` hooks. This candidate returns UI.lua and GoldTracker.lua ownership to root when handed off. CommunityUI.lua was not edited.

## Executed verification

- `tests/run_all.py`: **4186 checks passed**, all suites, official Python 3.12.8 with Lua 5.1 fixture runtime. The first sandboxed attempt could not inspect temporary AppData fixture paths; the permitted full rerun passed, including all helper/recovery tests. No private configuration was used.
- `tests/run_all.py readability`: **67 checks** (32 module and 35 actual control/graph rendering assertions). Covers actual settings clicks, persistence/login, fallback/locale preservation, narrow long labels, paragraph pool reset, standard restoration, scroll clamp, linked pie marks/legend/hover, left/right trend marks/hover, and zero widget growth after warmup.
- Included existing gold suites: **134 checks**, including 31 D04 archive/navigation checks; window-memory suite: **14 checks**; UI suite: **180 checks**.
- Registry fixture: 40 explicit font changes, 211 registered fonts, approximately **0.841 ms/change** in one local run. Ordinary refresh had zero registry passes, and repeated changes had zero widget growth. This is a synthetic fixture timing, not live FPS or a guaranteed cost bound.
- `git diff --check`: passed.

## Remaining gates and honest boundaries

All live-client gates are **NOT RUN**: actual glyph rendering for supported locales, narrow/wide window visual inspection, grayscale legibility, leader-line appearance, tooltip hit areas, combat/protected UI behavior, and frame-time measurements. Tests execute real render callbacks with synthetic font-width/height and anchors; they do not prove actual client layout.

No stronger-contrast palette control was added. Existing palette references, external painters and embedded color codes require a separately scoped repaint/contrast audit; no contrast ratios or full contrast solution are claimed. Gold graph links and explicit textual states reduce reliance on color but do not certify full accessibility. No installed addon, live settings, volunteer folder, bot/helper configuration, release or deployment was touched.

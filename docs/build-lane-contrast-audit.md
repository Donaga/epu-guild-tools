# A07 contrast and remaining semantic gaps

2026-12-10. Branch `feat/readability-contrast-audit`, isolated from completed A07 head `e095f01c8d1d9ed6d457dfab8c62d8871013e51f`. Audit source head `5be97bffb4db9063d2df8bdba8d4bec37cafc7b9`. UI.lua and GoldTracker.lua remain owned by root and are unchanged in this candidate.

## Executed evidence

`tests/test_contrast_audit.py`: 14 checks passed using actual InterfaceButton paint callbacks and actual request rows. `tests/contrast_audit.py` prints the measured state inventory. Measurements use underlying opaque RGB values and sRGB relative luminance, not screenshots or actual glyph output. Math reference vectors cover black/white 21:1, equality 1:1, symmetry and the sRGB breakpoint. Existing A07 tests remain at the completed base; no addon behavior changes here.

| Actual button state | Text/background | Edge/background |
| --- | ---: | ---: |
| Normal | 13.01 | 1.38 |
| Hover | 10.84 | 1.15 |
| Selected | 7.11 | 7.11 |
| Selected hover | 5.59 | 5.59 |
| Accent | 11.35 | 1.00 |
| Disabled | 4.68 | 1.34 |

Palette pairs: text/bg 13.68; muted/panel2 7.07; pending gold/goldBg 9.25; approved green/greenBg 8.17; rejected red/redBg 5.74; line/input 1.41. Five request states render distinct words: Pending, Approved, Filled, Rejected, Cancelled. Selected buttons have a spatial bottom mark; their label itself does not change. Full color-independent semantics are not established for every toggle.

[W3C text guidance](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) provides the 4.5:1 ordinary-text reference. [Non-text guidance](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html) uses 3:1 for necessary identifying cues, with context-dependent boundary requirements. These references guide the audit, not a claim that the game addon meets WCAG. Disabled controls are assessed separately. Low border ratios alone do not establish a failure for a button already identified by its label.

## Why no global high-contrast switch was added

The executed fixture demonstrates three real integration hazards:

1. Replacing `ns.InterfaceColors` does not replace UI.lua's captured local `C`.
2. Mutating colors in place leaves existing painted textures stale until their painter runs.
3. The same mutation reaches independent InterfaceButton instances on repaint, violating the scoped requirement.

A standalone registry that recursively finds/recolors descendants would also capture item quality, embedded links, custom chat text and independent panels. No such traversal, palette mutation, dormant preference or misleading high-contrast toggle was shipped.

## Precise root integration contract

The next safe change belongs with the root-owned factories, not in a global wrapper:

- Keep the original exported palette stable. Give participating main widgets semantic color roles against a separate main palette. Extend the existing `external` factory boundary to Tex/Edges/SetColor and button Paint; exported windows and independent controls must continue using original colors.
- Register only explicitly owned paint functions with weak keys. A preference change/login invokes these painters once, then refreshes visible rows/details. New/reused controls resolve current roles on creation/paint. No frame-tree walk or per-frame reapply.
- Preserve PILL role references when resolving colors. Do not scan/replace all inline color codes or custom details text. Keep locale font selection and `epuCustomFont` untouched.
- First scope: normal/muted text, input background/boundary, button background/text/edge and selection mark. Explicitly label the option as applying to participating main-window controls. A bright boundary candidate (.65,.65,.65) against existing dark backgrounds should be measured in every actual painter state before acceptance; it is not a delivered theme.
- Persist an independently validated contrast choice without losing the existing text-size choice: current `SetReadabilitySize` replaces its preference table, so simply appending a field there would be lost. Preserve unknown future versions. Do not show a working-looking option until the factory paths and reset/repaint are integrated.
- Tests must exercise existing/new/pooled widgets, hover/selected/disabled transitions, default restoration, exported independent controls, custom chat/quality/link color exclusions, login, no registry growth and no ordinary-refresh traversal.

## Remaining color-only semantics (source audit)

UI.lua `SkillMark` returns the same '+' for orange, yellow and green; recipes list online names in green and the footer says 'Green = online'. Thus a color palette change cannot finish A07 acceptance. Root should add compact textual online status per crafter and distinct skill-up likelihood labels, preserving the existing differences (orange always, yellow usually, green sometimes). Do not say every '+' guarantees a point. The detailed recipe panel already explains those differences in words. Keep full-name matching/search untouched. Test actual recipe rows for each likelihood/online combination after stripping color codes.

Completed #164 graphs already have numbered pie leaders and positional income/expense linkage. This audit does not broaden that completion claim to other graphs.

All live contrast, grayscale, glyph, combat and layout gates: **NOT RUN**. A07 high-contrast control remains an explicit root-factory integration dependency; audit completion does not mean feature completion. No live config/addon data, release or deployment was touched.

Draft PR: https://github.com/Donaga/epu-guild-tools/pull/177. Initial publication head: `8de8952d6313790ef16e40b338ce6377dc987a7d`. Later publication bookkeeping is documentation-only.

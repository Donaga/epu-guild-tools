# A07 scoped contrast controls and recipe text semantics

2026-12-10. Branch `feat/main-contrast-controls`. Base: integration `1684147aa5422d10bbb43e4106a49dfbf8db5895` plus focused #182 count fix and documentation (`b73c07bf0740f6b88758cc1672799fdce5112d70`). Implementation `5b02389ad1733da01fe6de15c902148ea2adbac2`; RGB assertion follow-up `d3d8eba44c8c68565765172997b3769ee1601a49`; final scope-label source `3359b427153d7a34ec456a0a8a1cbf599792ec8d`.

## Delivered behavior

The existing `/epureadability` window now has a real `Main controls contrast: Standard/High [change]` button. The setting applies immediately to existing owned paints, new/recycled main controls, hover/selected/disabled states, and persists per character in readability version 1. Contrast and text-size setters preserve one another and other fields; both refuse unknown future versions. Default is Standard. No guild/network schema changes.

UI.lua now keeps private semantic role tables distinct from the exported standard palette. Main role-array identity stays stable for pills and painters. The owned repaint registry uses weak widget keys and one current role record per widget; selecting a custom/nonsemantic color removes that widget's role record. Explicit preference changes, main-window show and login repaint it. Ordinary refresh does not traverse it; no frame/region recursion, timer or per-frame hook is added.

High mode uses black input/background, brighter edges and normal/muted text, and darker selected/hover backgrounds. Explicit custom chat paragraphs, item-quality colors, inline color/link markup and exported independent factories retain their colors; locale/font fallback is unchanged. Protected widget entries are skipped on repaint. Standard restores original RGB values. Independent controls created by exported factories remain standard even if embedded in a main toolbar; the setting is deliberately labelled as participating main controls. Gold Tracker retains its existing palette and completed numbered/positional graph labels. CommunityUI.lua and WorkflowTools.lua were not edited.

Recipe list rows now show `[online]` or `[not seen online]` beside each displayed crafter. Orange/yellow/green differences have distinct `[skill-up: always]`, `[skill-up: usually]`, `[skill-up: sometimes]` text. No inference of guaranteed skill-up is made for all three states. Name matching, filters, calculations and guild data are unchanged.

## Executed checks

- New actual-control fixture `tests/test_main_contrast.py`: **30 checks passed**, including real setting clicks, persistent size/contrast choices, future-version/invalid guards, existing/new/pooled paints, hover/selected/disabled, standard restoration, explicit custom-text/item-quality exclusions, locale fallback, no widget growth/frame walk, protected skip and actual recipe row text.
- Existing readability: **69 checks passed** (34 module, 35 actual main/Gold integration); #182 test_readability.py is unchanged from its focused fix.
- Recipe suites: **176 checks passed**. UI suite: **180 checks passed** after replacing three old palette-table identity assertions with exact canonical RGB comparisons; Sync status/filter assertions remain intact. Palette table identity is intentionally separate, while Standard color values are identical.
- Measured opaque RGB checks: high input boundary >=3:1; selected hover text >=4.5:1 and selected mark >=3:1. Reference math includes black/white 21:1. [W3C text reference](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) and [non-text reference](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html) guide these fixtures; this is not WCAG certification or a full palette audit.
- One local fixture run: warmup + 20 refreshes + 60 contrast changes **69.302 ms**, 712 live owned painters; no additional widgets or growth beyond the warmed live-painter bound. This is synthetic workload timing, not live frame-rate evidence.
- `tests/run_all.py`: **5077 checks passed**, all suites (109 seconds). Draft publication is recorded below. `git diff --check` passed.

## Root handoff and remaining gates

Root can integrate this branch after #182; no new navigation hook is required because the actual control is in the existing readability window. `ns.ReadabilityContrast`, `ns.SetReadabilityContrast`, `ns.MainContrastChanged`, and `UI:ApplyContrast` are the focused contract. Keep the separate exported palette and external factory boundary intact. UI.lua/GoldTracker/readability ownership returns to root on handoff. This implements the safe path described by audit #177; that audit's historical shared-palette findings describe the old source.

All live-client gates remain **NOT RUN**: glyph rendering, physical grayscale/high-contrast appearance, supported locale layout, narrow/wide controls, all nonparticipating panels, hover/combat behavior and real frame-time cost. Embedded semantic colors and independent panels are not transformed into a universal high-contrast theme. No installed addon, private bot/helper settings, volunteer folder, release/deployment or live client was touched.

Draft PR: https://github.com/Donaga/epu-guild-tools/pull/188 (base feat/roadmap-integration). Initial publication head: `7f7c07a8eaa4740731ca5986c6f1adab6d862944`; later publication bookkeeping is documentation-only.

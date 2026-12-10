# A07 readability lane — 2026-12-10

Status: isolated working text-size preview/preferences plus opt-in rendering helpers. **A07 is partial**, not a completed all-panel font/contrast/grayscale solution. Root hooks and live gates remain outstanding.

- Base: `b132b616691b890ae67d24890b7ec833a81036f5` / `feat/roadmap-usability`.
- Branch/worktree: `feat/readability-controls`, `C:/Users/Owner/.codex/worktrees/roadmap-readability/epu-guild-tools`.
- Final implementation/test head: `0bd70f3bc831966145d2cbe999bc1616be1dae89` (product code `ec8ed6b4519514729aaa03f06497ed0ec91bd1c9`).
- Draft PR: [#150](https://github.com/Donaga/epu-guild-tools/pull/150), target `feat/roadmap-usability`.

## Existing controls and delivered scope

Existing `/epu scale` changes whole-window scale (0.6–1.5), while chat/log windows and rate bars already have separate font-size controls. UI.lua's local Font/Box factories select Inter or the game's locale font for Korean/Chinese, with a fallback when SetFont fails. Many UI elements are pooled and some details deliberately override fonts (chat).

New `/epureadability` / `ns.OpenReadabilitySettings()` opens an independent EPU preview window using the existing InterfaceWindow/Button/Input APIs. Standard / Large / Larger save character-only `ns.cdb.readability={version=1,textSize='standard'|'large'|'larger'}` and add 0/2/4 font points to original design sizes. Selection is marked with text, not only color. A typed sample and textual state/numbered legend examples demonstrate the choice. The window explicitly says other panels keep existing sizes until they support the preference. No existing scale, chat/log, rate-bar or guild settings change. Unknown future preference versions are not overwritten; getters do not initialize storage.

No global factory wrapping, UIParent traversal, shared FontObject mutation, protected-widget modification, OnUpdate handler, timers, sync fields or protocol changes. Only the explicitly supplied EPU widgets are eligible. The preview has one reusable window and **12 tracked font objects**; each explicit refresh visits those 12, with no registry growth.

## Precise root integration contract

1. Expose `ns.OpenReadabilitySettings()` in the desired settings/launcher surface. The independent slash command works already; shared navigation was not edited.
2. In shared local Font and Box factories, compute the desired size from the original design size using `ns.ReadabilityFontSize(baseSize)` when available. Keep the existing FONT/HEADING/locale selection, flags and fallback code unchanged. The helper falls back to standard before SavedVariables exist.
3. For an existing explicitly owned font string/edit box use `ns.ApplyReadabilityFont(widget, originalBaseSize)`. It uses the widget's current font file and flags, rejects protected widgets and missing/secret metadata, and reports failed SetFont calls. Never pass the already-expanded size as the base or add the delta repeatedly. New opt-in independent views can use `ReadabilityFont`, `ReadabilityButton`, `ReadabilityInput`; they retain the original factories' font selection. These wrappers do not override the factories.
4. Root must reapply original base sizes when pooled labels/inputs are reused and on login/open/refresh after the preference loads. Preserve intentional per-panel textFont overrides and the existing independently configured chat/log/rate-bar sizes. The optional single `ns.ReadabilityChanged()` hook can refresh known participating EPU panels after an explicit settings change. Do not implement a recursive frame walk or per-frame application. Existing main-window controls are not registered or resized by this candidate.
5. Recompute text heights, wrapping, row/control widths and scroll ranges for each opted-in surface. Increased font points do not by themselves fix fixed-height controls. Validate narrow/wide panels, all three sizes, large window scale, long/localized names and pooled resets. The standalone preview layout is deliberately roomy but remains live-unverified.
6. `ns.ReadabilityStateLabel(code)` supplies explicit text for known pending/open/approved/filled/rejected/cancelled/scheduled/unknown/stale/recorded/missing/held states. Filled is labelled recorded; recorded evidence does not become live verification. Unknown codes return Unknown. Only use this helper where its vocabulary matches the real state; preserve feature-specific labels elsewhere.
7. `rows, truncated = ns.ReadabilityLegendRows(series)` accepts ordered `{label, valueText}` entries. It strips color tags, preserves complete UTF-8 labels and supplied units/meaning, returns detached rows `{marker,label,text}`, and caps at 20 with explicit `truncated=true`. The graph owner must put the same numeric markers on graph series/marks and show omitted-series indication or pagination. A textual legend alone does not make unlabeled graph lines distinguishable. No graph formulas or GoldTracker files changed.

## Validation and proof limits

- **32 new Lua 5.1 checks PASS**: actual control clicks/selected text, character persistence, module reload, unrelated settings/guild non-mutation, future versions, no messages, typed Unicode, Chinese/Korean font selection, failed-primary fallback, flags, protected/missing/secret font/settings data, noncompounding sizes, explicit status semantics, complete multibyte legends and bounded/truncated output.
- **100 actual size-selection clicks** allocate **zero additional widgets** after warmup; exactly **1,200 font applications** to the 12 known objects. GetChildren/GetRegions are made to throw during this test: no recursive walk occurs. No timers or OnUpdate added. These are simulator operation counts, not live frame-time claims.
- Initial full suite found the global-ownership guard did not recognize the new EPU slash alias. Its exact `SLASH_EPUGUILDREADABILITY1` name is now allowlisted alongside the existing EPU aliases; Blizzard-global checks remain intact. Final local full suite: **3,238 checks PASS in 91 seconds** on implementation/test head `0bd70f3bc831966145d2cbe999bc1616be1dae89`, including all 32 readability checks. Guide registry check PASS. Query GitHub checks at the current draft head for final CI status.
- Test font APIs model success/failure and selected paths; they cannot prove actual glyph rendering, contrast ratios, truncation or protected-client behavior. No live settings/files were accessed.
- Main panel font factory/pool integration, existing graphs' numbered marks, contrast audit, complete grayscale review, real locale/glyph/layout/protected UI smoke: **NOT RUN / NOT INTEGRATED**.
- Shared UI.lua, CommunityUI.lua, GoldTracker.lua, guide, GuildVault and GatheringRoute files remain untouched. No merge/release/deploy.

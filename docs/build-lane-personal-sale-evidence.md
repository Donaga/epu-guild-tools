# D09 personal-sale evidence candidate — 2026-12-10

Branch: `feat/personal-sale-evidence`.
Worktree: `C:/Users/Owner/.codex/worktrees/roadmap-personal-sale-evidence/epu-guild-tools`.
Base: integration `0c4c1ff202de93fe8cbb2742e8eb358f2ad43a1a` (`feat/roadmap-integration`), containing the requested D02/E05 prerequisites.

## Candidate

Independent `PersonalSaleEvidence.lua` and `/epu sales [itemID]` window. Explicit Read snapshot action only; version-173 public Journalator API reads, Statistics-loaded guard, pcall/result validation and fixed errors. No private raw logs, archives, automatic loads, CSV parser or manufactured correlations. Both source and market comparisons are readonly; no changes to UI.lua, CommunityUI.lua, GatheringMarket.lua or OptionalAddons.lua.

Personal sample/window/identity limits remain visible: quantities rather than listings, unknown time bounds, expired/cancelled combined, unknown unresolved/partial postings and no market-wide sell-through substitution. See [verified source semantics, license and exact limitations](personal-sale-evidence.md).

## Integration hooks

- Load the new module after shared UI and existing slash handlers, as appended in this candidate TOC. Preserve its slash chaining.
- Optional root-owned Market details action: `ns.ShowPersonalSaleEvidence(itemID)`; no automatic read on opening.
- Public backend: `PersonalSaleEvidenceCapability`, `ReadPersonalSaleEvidence`, `PersonalSaleEvidenceLines`, `PersonalSaleComparisonLines`. Reads occur only when a caller requests them, never on startup/events.
- D02 market contract is consumed via `ItemMarketValue`/`MarketEvidenceLines`; no shared source code altered. The new adapter owns a narrow local guard because the E05 registry has no dynamic registration API and its existing contracts are unchanged.
- Later Journalator versions need source verification before extending the exact version allowlist. Current code/library presence does not establish live compatibility or recording completeness.
- Full D09 is externally limited by absence of dated/correlated data in the verified public API. No fabricated CSV fallback. All E06/live/client/localization/rendering gates **NOT RUN**. No merge/release/deployment/private history read/network post.

## Validation and publication

23 new synthetic adapter/window checks passed; 238 existing market checks passed.
Full repository suite: PASS, 4,111 checks in 80 seconds.
Tested source head: `4797a85dbc1d11e85de2a4b047fb852f0946690d`.
Draft PR: https://github.com/Donaga/epu-guild-tools/pull/159 targeting `feat/roadmap-integration`.
This publication-record commit changes documentation only; query the current branch head for final CI checks.

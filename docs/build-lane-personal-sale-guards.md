# Journalator shared capability guard follow-up

Branch: feat/personal-sale-capability-guards. Base: comparison UI draft #163 at b1c1266e982d83e148c349aaef1d017a415cbdfb; adapter #159 remains separate.

Uses root registration extension when present: journalator.sold, journalator.failed and journalator.lastsold. Inert constant numeric API-v1 contracts, registered once on explicit read, never during rendering. Strict Journalator/Statistics version 173 and loaded-state checks precede any data call. Common registry retains independent API/secret/type quarantines. Consumer additionally quarantines fractional/oversized count fields. No per-draw or per-read reset; callable replacement recovery is owned by the registry. Failed/duplicate registration fails closed, without bypassing common guards. Old bases without RegisterOptionalAddonCapability retain guarded pcall fallback.

Integration: cherry-pick after #159/#163 as appropriate. No OptionalAddons, shared UI or protocol changes. Root extension source verified at e9d97f04164148fb8760faa0fc33d1cec3c1fef1. No API expansion, history capture, source fetch or private data queries. D09 aggregate limitations and D10 blockers unchanged. Live/E06 gates NOT RUN.

Validation: 41 focused checks pass with EPU_TEST_REGISTRY_SOURCE pointing to the actual OptionalAddons.lua from the pinned root commit (8 common-path checks, 33 existing checks). The common-path suite automatically uses the real registry on composed branches; without the extension it explicitly checks fallback availability. The optional test-only source is not bundled or loaded by the addon. Source-head/full-suite/PR recorded below.

# Optional-addon capability contracts (E05 candidate)

`OptionalAddons.lua` records **EPU contract version 1**, not an installed addon
release. These contracts describe calls already present in this repository;
they are not a claim that every Forever build supports those addons.

Shopping, market-price, bag-marker/widget and gathering-route consumers are
wired and tested. This is an implementation candidate awaiting review, combined
checks and live-client validation, not a shipped compatibility guarantee.
No third-party addon was installed or exercised in a live client for this work.

## Contracts actually observed in current source

| Capability | API path and existing call convention | Result expected by EPU | Existing consumer |
|---|---|---|---|
| `ledger.price` | `AHledgerAPI.GetPrice(itemID)` | table or nil; market reader validates individual fields | GatheringMarket.lua |
| `tsm.price` | `TSM_API.GetCustomPriceValue(expression, "i:" .. itemID)` | finite nonnegative number or nil | GatheringMarket.lua |
| `auctionator.price` | `Auctionator.API.v1.GetAuctionPriceByItemID("EPUGuild", itemID)` | finite nonnegative number or nil | GatheringMarket.lua |
| `auctionator.age` | `Auctionator.API.v1.GetAuctionAgeByItemID("EPUGuild", itemID)` | finite nonnegative number or nil; current consumer labels it days | GatheringMarket.lua |
| `auctionator.search` | `Auctionator.API.v1.ConvertToSearchString("EPUGuild", searchOptions)` | string or nil, with existing item-name fallback | Data.lua |
| `auctionator.shopping` | `Auctionator.API.v1.CreateShoppingList("EPUGuild", listName, terms)` | guarded call; return does not prove visible shopping state | Data.lua |
| `gathermate.nodes` | `GatherMate2:GetNodesForZone(mapID, nodeKind, true)` | iterator function, state, initial value | GatheringRoute.lua |
| `gathermate.decode` | `GatherMate2:DecodeLoc(encodedLocation)` | x/y coordinates in 0–1 range | GatheringRoute.lua |
| `gathermate.name` | `GatherMate2:GetNameForNode(nodeKind, nodeID)` | string or nil | GatheringRoute.lua |
| `baganator.refresh` | `Baganator.API.RequestItemButtonsRefresh(reasons)` | guarded call | Extras.lua |
| `baganator.widget` | `Baganator.API.RegisterCornerWidget(label, id, checkCallback, createCallback, options)` | guarded call | Extras.lua |

No Questie, Attune, Journalator, Syndicator, Routes or Polestar API has been
invented or registered. Those require separate verified adapters. The guild-vault
Baganator frame-discovery heuristic is also **not** an API compatibility contract.

## Registry API

- `OptionalAddonCapability(id)` returns a detached status record, addon name,
  API path, contractVersion=1 and tested boolean. Status is `missing`,
  `incompatible`, `available`, `disabled` or `unknown`.
- `OptionalAddonCapabilities()` lists all known contracts. Inspection never
  invokes the external API function and does not register widgets, refresh bags,
  buy, craft or export a list.
- `OptionalAddonAvailable(id)` tests presence/callable shape only.
- `CallOptionalAddon(id, ...)` returns `(true, original returns...)` or
  `(false, fixedSafeReason)`. Supply exactly the existing static-call arguments;
  GatherMate2 method contracts insert `self` automatically.
- `ResetOptionalAddonCapability(id)` explicitly clears one failure quarantine.
- `OptionalAddonDeferredFailure(id)` records a fixed `deferred-error` reason
  after a consumer catches a later iterator/widget callback exception.

An exception or incompatible/secret result quarantines **only that capability**
for the current session. A changed function reference can recover automatically;
otherwise it waits for explicit retry or a fresh client session. No private/raw
exception, path, player name or token is retained in registry status.

`available` is not proof of current prices, fresh scans, cloud delivery or live
functionality. `tested=true` means a guarded invocation was attempted, including
a failed attempt; use status/reason alongside it. A valid nil cached price is
not a failure. Iterator execution and later widget callbacks are deferred work:
the wired route/widget consumers catch those failures and quarantine the
corresponding capability. Partial external iterator points are discarded while
EPU bundled/personal/shared points remain. Initial API success alone is not
claimed as completion of deferred work.

## Consumer wiring and remaining integration

1. OptionalAddons.lua loads after Core.lua (TOC change included).
2. **Wired/tested:** GatheringMarket.lua Available and market API calls use
   capability contracts; raw results are discarded unless the leading success
   boolean is true. Existing per-field validation, vendor fallback, source labels
   and evidence remain. An incompatible/throwing AHledger row-field read is
   quarantined; failed scan age does not disable working Auctionator prices.
3. **Wired/tested:** Data.lua HasAuctionator uses `auctionator.shopping`; search conversion uses
   `auctionator.search` and retains item-name fallback. Export invokes shopping
   only after explicit user action. Display the fixed safe failure reason instead
   of concatenating raw third-party exception text.
4. **Wired/tested:** GatheringRoute.lua checks nodes + decode separately and
   retains the outer pcall for deferred iteration. Failure discards partial
   external points and disables the node iterator; EPU recorded/bundled/shared
   fallback survives. Name failure leaves ID-matched mining nodes independent.
5. **Wired/tested:** Extras.lua guarded refresh/register calls keep existing
   arguments. Widget callbacks now have independent pcall guards and fixed
   deferred-error quarantine. Refresh remains available when widget callbacks fail.
6. UI/support diagnostics can list detached capability records. Do not display
   available as "verified compatible" or force-load/auto-install another addon.

## Validation

30 new Lua simulation checks passed: absent/changed/malformed APIs, guarded
lookup, independent failure quarantine, explicit retry/replaced function
recovery, no-data handling, NaN/infinity/secret rejection, method self, preserved
iterator/coordinate multiple returns and no API invocation on inspection.
19 actual-consumer checks also pass: real shopping export fallback/redaction,
bag refresh/widget failure isolation (including synchronous registration callbacks),
deferred iterator quarantine, standalone
route fallback and invalid-coordinate rejection. Existing market suites passed
103 checks and the UI suite passed 180. The registry-only full suite passed
3,098 checks; the connected-consumer full rerun is recorded separately below.
11 additional actual-market checks passed: throwing provider/row lookup,
malformed globals, API retry quarantine, replacement recovery, independent
price/scan-age evidence and opening Market with no compatible providers.
No live-client verification performed.

## Extending contracts

New verified EPU adapter modules may call `RegisterOptionalAddonCapability(spec)` with a constant descriptor: `id`, `addon`, dense identifier `path`, optional `method`, supported return kind, and contractVersion 1. Registration is inert, copies the descriptor, rejects executable/unknown fields and duplicate IDs, and never replaces an existing capability. It accepts no settings or public message payloads. Consumer-specific API-version/readiness/field validation remains required; callable shape is still not verified compatibility. After registration, use the same CallOptionalAddon/independent-quarantine path and keep deferred iterator/callback guards.

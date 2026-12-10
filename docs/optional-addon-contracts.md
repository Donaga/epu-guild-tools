# Optional-addon capability contracts (E05 backend candidate)

`OptionalAddons.lua` records **EPU contract version 1**, not an installed addon
release. These contracts describe calls already present in this repository;
they are not a claim that every Forever build supports those addons.

The registry alone does not change existing consumers. **E05 remains partial
until the consumers below are wired and their actual entry points are tested.**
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

An exception or incompatible/secret result quarantines **only that capability**
for the current session. A changed function reference can recover automatically;
otherwise it waits for explicit retry or a fresh client session. No private/raw
exception, path, player name or token is retained in registry status.

`available` is not proof of current prices, fresh scans, cloud delivery or live
functionality. `tested=true` means a guarded invocation was attempted, including
a failed attempt; use status/reason alongside it. A valid nil cached price is
not a failure. Iterator execution and later widget callbacks are deferred work:
they still require a surrounding guarded consumer, and their failures are not
silently claimed as successfully completed by the initial API invocation.

## Required integration hooks (separate owner)

1. Load OptionalAddons.lua after Core.lua (TOC change included).
2. GatheringMarket.lua: replace `Available` checks with respective price
   capability; replace raw API `Call` invocations with registry calls and discard
   the result unless the leading success boolean is true. Keep current per-field
   validation, vendor fallback, source labels and unavailability handling. Do not
   let a failed optional age lookup disable working Auctionator prices.
3. Data.lua: HasAuctionator uses `auctionator.shopping`; search conversion uses
   `auctionator.search` and retains item-name fallback. Export invokes shopping
   only after explicit user action. Display the fixed safe failure reason instead
   of concatenating raw third-party exception text.
4. GatheringRoute.lua: check nodes + decode capabilities separately. Preserve the
   existing outer pcall around iterator consumption; initial-call success does
   not prove the iterator can finish. Preserve EPU recorded/bundled route fallback.
   Optional name lookup failure must not remove mining nodes matched by IDs.
5. Extras.lua: guarded refresh/register calls keep exact current arguments.
   Widget callbacks require their existing guarded/validated bag-data handling;
   registration success is not a guarantee that every future callback is safe.
6. UI/support diagnostics can list detached capability records. Do not display
   available as "verified compatible" or force-load/auto-install another addon.

## Validation

30 new Lua simulation checks passed: absent/changed/malformed APIs, guarded
lookup, independent failure quarantine, explicit retry/replaced function
recovery, no-data handling, NaN/infinity/secret rejection, method self, preserved
iterator/coordinate multiple returns and no API invocation on inspection.
Existing market suites passed 103 checks. No live-client verification performed.

# Personal sale evidence — D09 candidate

Open `/epu sales` or `/epu sales 2447`, enter an item ID and click **Read snapshot**. Opening the window performs no data reads. The button queries the verified optional Journalator API and EPU's currently selected available market provider. Changing the item or closing the window clears the previous display. Results remain in memory only; nothing is saved, sent, imported, installed, purchased or posted.

The adapter is intentionally restricted to **Journalator 173 and Journalator_Statistics 173** with Statistics already loaded. Missing, unloaded, incompatible, unverified-version or failed APIs explain why evidence is unavailable. EPU never auto-loads or installs them. Source/version checks establish a reviewed contract, not live functionality or complete recording.

## What the personal numbers mean

- **Sold units** and **expired/cancelled units combined** are Journalator's recorded aggregate quantities for the localized item name across its associated realms/ruleset and characters. They are not distinct listings. Variants sharing a name can be combined.
- **Recorded-outcome sold fraction** is sold units divided by sold plus failed units. A zero denominator is unavailable; a positive sample with zero sales is an explicit zero fraction. Repeated reposting can count the same units several times. Fewer than 20 outcome units receives a small-sample label; this is a display policy, not a statistical confidence interval.
- **Window is unknown.** The public API exposes retained aggregate statistics without time bounds, source freshness or completeness. Reading it now does not make the history current. This is not Journalator's separate date-filtered Sale Rates view.
- **Unresolved postings, partial postings, per-listing success rate, expiration-only count and last-sale time remain unknown.** The API supplies no posting/outcome identifiers or timestamps to establish those correlations.
- Last recorded unit sale amount is in copper before EPU formatting. It is not verified net profit and is not a current market quote.

The separate market section uses `ItemMarketValue` and D02's `MarketEvidenceLines`. Personal outcomes never replace market-wide sell-through, market units/day, ranking values or missing provider data. Different scopes/windows mean the sections are not a like-for-like performance comparison. The module changes no market code.

## Primary-source verification (2026-12-10)

The [publisher](https://www.curseforge.com/wow/addons/journalator) lists version 173 with Forever support and MIT licensing. Journalator was not present in the inspected Forever AddOns directory; no installation or private history inspection occurred. Publisher support is not an EPU live-client test.

The [documented API](https://github.com/TheMouseNest/Journalator/wiki/API-Documentation) defines static API-v1 calls using an addon caller ID and localized item name. This candidate invokes only:

- `Journalator.API.v1.GetRealmSuccessCountByItemName("EPUGuild", itemName)`
- `Journalator.API.v1.GetRealmFailureCountByItemName("EPUGuild", itemName)`
- `Journalator.API.v1.GetRealmLastSoldByItemName("EPUGuild", itemName)`

Repository HEAD and tag 173 both resolved to **`4b353fb9e182f951d527a490e658fe1ed3e11aa4`** during review. The [Statistics API implementation](https://github.com/TheMouseNest/Journalator/blob/4b353fb9e182f951d527a490e658fe1ed3e11aa4/Journalator_Statistics/API.lua) aggregates associated realm/ruleset values, and its [cache implementation](https://github.com/TheMouseNest/Journalator/blob/4b353fb9e182f951d527a490e658fe1ed3e11aa4/Journalator_Statistics/Main.lua) adds `item.count` to successes/failures. This differs from the older wiki's posting-count wording. EPU follows the verified quantity semantics and labels the uncertainty.

The [core API](https://github.com/TheMouseNest/Journalator/blob/4b353fb9e182f951d527a490e658fe1ed3e11aa4/Journalator/Source/API.lua) includes zero/nil placeholders before Statistics overrides it. That is why checking callable shape alone is insufficient. The [Statistics TOC](https://github.com/TheMouseNest/Journalator/blob/4b353fb9e182f951d527a490e658fe1ed3e11aa4/Journalator_Statistics/Journalator_Statistics.toc) declares Journalator/Auctionator dependencies and interface 16001. The candidate does not load either dependency or read their saved variables.

The [auction mail monitor](https://github.com/TheMouseNest/Journalator/blob/4b353fb9e182f951d527a490e658fe1ed3e11aa4/Journalator/Source/Monitor/AuctionMail.lua) records expired/cancelled outcomes separately, but the aggregate API combines them. No inference from aggregate failures to expiration-only data is made.

## Export and licensing limits

The publisher offers CSV export for views. The reviewed [Failures provider](https://github.com/TheMouseNest/Journalator/blob/4b353fb9e182f951d527a490e658fe1ed3e11aa4/Journalator_Display/Source/DataProviders/AuctionFailures.lua) uses localized display labels and selected view data; the [Sale Rates provider](https://github.com/TheMouseNest/Journalator/blob/4b353fb9e182f951d527a490e658fe1ed3e11aa4/Journalator_Display/Source/DataProviders/AuctionSaleRates.lua) has distinct filter/grouping/name-fallback behavior. A stable export schema containing unambiguous posting-to-outcome identifiers was not verified. **No CSV parser or fabricated headers are included.** A future dated/correlated adapter must first verify the exact export schema, selection/window coverage, identities, partial outcomes and deduplication rules.

The [MIT license](https://github.com/TheMouseNest/Journalator/blob/4b353fb9e182f951d527a490e658fe1ed3e11aa4/LICENSE) is recorded as source provenance. This candidate independently implements calls to the public API; no third-party code or datasets are bundled. Tests contain only synthetic values.

## Remaining gates

This is a verified-contract implementation candidate, **partial D09**, not a complete posting/expiration analysis or a live-verified workflow. Dated samples, unresolved/partial correlation and an expiration/cancellation split cannot be supplied by these public aggregate methods. E06, real Journalator recording/API behavior, localized item identity and actual scaled window rendering are **NOT RUN**. Root may add a Market details button calling `ShowPersonalSaleEvidence(itemID)`; the independent slash window already works without shared UI changes.

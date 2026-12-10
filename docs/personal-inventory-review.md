# B09: optional personal inventory review

Candidate based on integration `f814ff59f8d9974e585a16d92a39d93fda7d7f10`; no stable release, install or live verification. Open `/epuinventory`, enter an item ID and choose **Review item**. The optional Syndicator addon is not required for normal EPU operation. New Lua files require a full WoW restart after eventual installation.

This is an explicit, local read to help you check other characters before making a purchase or guild request. It changes no shopping quantities, carried stock, guild availability, requests or permissions. It never moves items, opens mail, buys, sends data or invokes optional-addon mutation APIs. Clear view discards only this session's presentation; no private inventory snapshot is persisted or exported by EPU.

## Evidence and scope

The review uses the public item-ID summary filtered by connected realm and faction, then further restricts results to the source's **exact current realm/ruleset context**, visible characters already known in `ns.MyChars()` for this EPU account/current guild, plus the current character. It requires the public current-character identity and returned detail identity to agree with `ns.me`. It does not use shared guild alt claims as account ownership proof. Characters not yet logged with EPU, outside the current guild, on another realm/context or hidden in Syndicator are excluded. An empty result is not proof nobody owns the item.

Each row names character and exact source realm/ruleset, and keeps bags, bank, mail, auctions, equipped and void locations separate. Current-character bags and equipment are omitted so they cannot overlap native carried/equipped observations. Guild and warband summaries are ignored. Repeated identical character/realm rows count once; conflicting duplicate records expose unknown quantities. Missing, negative, infinite and secret quantities remain unavailable, never zero. No extra native/EPU inventory source is summed into this review.

Syndicator 295's reviewed public summary does **not expose inventory snapshot timestamps**. Source age therefore stays **unknown**. EPU's `readAt` only records when this explicit API read happened; it does not establish when an offline bag, bank, mailbox or auction was scanned. No old quantity is considered currently accessible. Mail may include predicted outgoing attachments; an auction count is not a completed sale or retrievable material. Review and transfer manually in game before spending/requesting. Item-ID summaries combine variants; verify the exact item before acting. B08 variant safety and existing stock accounting remain unchanged.

## Verified primary contract

Reviewed 2026-12-10: the [author's Syndicator project](https://www.curseforge.com/wow/addons/syndicator) lists Forever support and [release 295, file 10138508](https://www.curseforge.com/wow/addons/syndicator/files/10138508). The primary downloadable archive is `Syndicator-295.zip`, SHA256 `edb34dbb50386ad5d07672a92c0e3aa962c27f44872e38acd222a17481ad975d`. Its `LICENSE` says **All Rights Reserved**, copyright plusmouse 2023-2026. No addon code, data, assets, source archive or screenshots are vendored into EPU; only original API consumer code and synthetic fixtures are added.

The publisher-linked [GitHub source/wiki](https://github.com/TheMouseNest/Syndicator/wiki) and release tag were inaccessible/404 during review. API evidence was read from the publisher's public release archive, not a third-party mirror or a private installed profile:

- `API/Main.lua`: static `Syndicator.API.IsReady()` returns readiness; `GetCurrentCharacter()` returns the current full identity; `GetCharacter(fullName)` returns character details; `GetInventoryInfoByItemID(itemID, sameConnectedRealm, sameFaction)` returns a summary with `characters`, `guilds`, `warband`. EPU passes `true, true` to the item query and ignores the latter two groups.
- `Tracking/ItemSummaries.lua`: character summary fields `character`, `realmNormalized`, bags/bank/mail/equipped/void/auctions; inventory visibility gate. No source timestamp accompanies this summary. Different storage locations are informational and not a transfer promise.
- `Tracking/Initialize.lua`, `Core/Utilities.lua`: current character/details identity, inventory visibility and Forever regional full-name/ruleset representation. EPU uses the source's exact identity instead of guessing a realm suffix.
- `Tracking/MailCache.lua`: pending outgoing mail can enter the destination snapshot; expiration is not a last-scanned timestamp.

The common E05 registry holds trusted constant read contracts `inventory.syndicator.ready/current/character/item`, registered once. Its EPU contract version 1 is not a claim that Syndicator exposes an external versioned API. Missing/changed/throwing/secret APIs fall back to an explanation; quarantine prevents repeated invocation of a failed function, and a replaced function may recover. No capability is reset on redraw. Native EPU remains usable without this adapter. Other installed releases and live client behavior remain unverified.

## Root-owned integration hooks

- `ns.PersonalInventoryReview(itemID, needed?)`: explicit-call, read-only source review. Returns status, rows, source/read time, `sourceAge=nil`, counts of excluded/duplicate/conflicting records and deliberately zero `carriedAdjustment`, `bankAdjustment`, `purchaseAdjustment`. Never feed rows into an availability calculation.
- `ns.PersonalInventoryReviewLines(review)`: source-labelled presentation from an existing review; no API calls.
- `ns.OpenPersonalInventory(itemID?, needed?)`: independent window. Supplying an item explicitly reads its evidence; otherwise opening is inert. The window only reads on **Review item**, and redraw/clear performs no optional calls. Root may wire an explicit ingredient or market **Review my other inventory** action to this window. No shared UI, Data shopping or modern-profession modules were edited.

Tests use synthetic public API records, actual controls and common registry quarantine. Verify installed Syndicator readiness/API shape, Forever first/surname/context identity, localization, visibility, mailbox prediction, variant counts, real source lag, readable layout and account privacy in an authorized live pilot. All those live checks are **NOT RUN**. This candidate is an informational review, not automatic purchase suppression or comprehensive cross-account inventory.

# Personal training cost planner (D11 candidate)

Open **`/eputraining`** for an independent personal plan. This is an unreleased source candidate, not live-client verification. It never trains, buys, casts, changes action bars, sends data to the guild or updates Gold Tracker's spending limits. New Lua files require a full client restart after eventual installation.

## Native observed quotes

1. Open a supported trainer in the game, then choose **Capture trainer** in EPU's planner. The addon reads visible native service names/statuses/costs and verified spell identities through read APIs. It does not change the trainer's filters; hidden services are not a complete catalog. Native general trainers cover only the services the game exposes; pet training is excluded.
2. Add desired spell IDs to the plan. Duplicate rows for one ID appear once. Different ranks with distinct spell IDs stay distinct; a learned/used rank never contributes a second training cost. Conflicting duplicate prices remain unavailable rather than selecting a cheap value.
3. The window shows the **known quoted cost subtotal**, already-learned exclusions, missing prices, unconfirmed learned states and unconfirmed requirements. Native unavailable/unknown requirements remain labelled; this is not a ready-to-train guarantee. Missing or zero costs are distinct.
4. Set **My plan cap (g)** if useful. This is a personal comparison with the quoted subtotal and on-hand cash, not reserved money, an actual purchase or a change to existing daily/weekly budgets. Clear selections keeps quotes and the other budget settings.

Native quotes preserve their observation timestamp and show age. A stored quote is the last observed price, not necessarily today's lowest/current price or a complete trainer list. Revisit/capture to refresh it. Used/known observations conservatively exclude a spell; if a profession/ability was unlearned, refresh the trainer and optional source before planning retraining. A later successful capture updates its native observation. No trainer window is opened automatically and no native quote is collected just because the trainer event fired.

A verified spell ID is required for a selectable row. Rows whose identity cannot be read are counted and excluded from selection, preventing name/rank guesses or duplicate charges. Current spell knowledge is checked through the observed player spellbook API when available, with explicit used/known source receipts as conservative exclusion evidence. When neither proves learned state, the row stays unconfirmed and is not silently counted as an unlearned paid spell.

## Optional What's Training estimates

**Read WT estimates** is an explicit read through **WT_API contract version 1**. What's Training is optional; native quotes work without it. The adapter requires `version == 1`, callable `IsReady`, `GetSpells`, `GetSource` and public status constants. An absent, unready, incompatible or throwing API gives a fixed explanation and keeps previous personal data. It does not read private `wt` tables, register callbacks, alter ignored spells, change faction selection, request catalog loads or call training/waypoint actions.

Only numeric player trainer/weapon-master spell records are candidates. Quest rewards, items/tomes, nonnumeric keys and unsupported source kinds are excluded. Public known statuses exclude their cost. Prices are the source's **selected-faction estimates**, never relabelled as observed trainer quotes. Underlying data age is unavailable; the displayed read time is not a claim the source database was freshly updated. Explicit Read again refreshes imported observations; no automatic optional-data subscription is claimed. Native observed quotes take priority over optional estimates, even when old, with their age visible.

### Primary evidence checked 2026-12-10

- [Upstream Api.lua at d81477d](https://github.com/fusionpit/WhatsTraining/blob/d81477db4d413fe0238058c97ecd0ba36daecdf5/Api.lua): public read-only `WT_API` version 1; `IsReady`, copied `GetSpells` and `GetSource` records/statuses.
- [Forever trainer implementation](https://github.com/fusionpit/WhatsTraining/blob/d81477db4d413fe0238058c97ecd0ba36daecdf5/Forever/Trainer.lua): native general-trainer checks, `GetTrainerServiceInfo` name/status/fifth rank, `GetTrainerServiceCost` and spell identity via `C_TooltipInfo.GetTrainerService`. EPU uses only read operations.
- [Utils.lua](https://github.com/fusionpit/WhatsTraining/blob/d81477db4d413fe0238058c97ecd0ba36daecdf5/Utils.lua): player spellbook bank argument for current known-spell checks.
- [Current author's project](https://www.curseforge.com/wow/addons/whats-training) lists Forever and version 12.0.0 at review. This does not prove every installed release/client exposes the tested API shape. The [upstream README](https://github.com/fusionpit/WhatsTraining/blob/d81477db4d413fe0238058c97ecd0ba36daecdf5/README.MD) also records remaining coverage caveats.

No What's Training source/data/assets were copied into EPU; this module is original integration code using the inspected public API. No optional addon was installed or exercised in a live client.

## Personal data and limits

Quotes, selection and the plan cap live in a versioned **character-only** `trainingPlanner` store. Summary reads do not initialize storage, and unsupported stored versions are preserved with a warning. No planner fields enter guild sync or the Discord/helper snapshot allowlist. E03 backup handling and C08 guide relevance remain separate features; a planner does not make their live acceptance complete.

The planner covers observed/optional player training evidence, not a comprehensive profession/class progression database, guaranteed availability, exact prerequisite graph or cross-character savings optimizer. Source level requirements are shown only when supplied by the optional API; missing native requirement details remain unknown. On-hand cash is a current readable value or unavailable. Nothing trains automatically, changes other spending limits or treats a quoted subtotal as a forecast.

Validation uses synthetic trainer/WT fixtures and actual window controls: missing/ready/throwing APIs, duplicate spell IDs and ranks, learned-state exclusion, native/estimated priority, zero/unknown/conflicting costs, source age, cap isolation, storage preservation, no protected actions and bounded widget reuse. Native Forever trainer signature, real optional addon build, localized ranks, font/layout and private per-character persistence require **live verification NOT RUN**. The current independent command is `/eputraining`; shared `/epu training`/launcher wiring can be added by the UI owner.

Successful optional imports mark previously reported but now absent rows inactive. Their historical quote and selection remain private; their current price and availability become unknown until the source reports them again. Pet and ignored source statuses are excluded. A failed import preserves the prior snapshot.

On EPU builds exposing the E05 registration contract, the module registers `training.wt.ready`, `.spells` and `.source` once with trusted constant descriptions and calls them through the shared quarantine. A failing function is not retried on redraw or repeated reads until the API function changes or the capability is explicitly reset elsewhere. This EPU contract version is separate from the required external WT_API version 1. Older standalone bases retain guarded explicit pcall reads.

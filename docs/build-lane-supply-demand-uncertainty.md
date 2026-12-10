# D12 craft-demand consumer audit

Test-only lane `test/supply-demand-uncertainty`, based on root `efa9a09690870972c7e2116c7cf7c74e247c6ff6`. No runtime, producer, scanner, shared UI or pipeline edits.

`tests/test_supply_demand_uncertainty.py` uses actual B06/B12/D12 APIs and actual `/epu supplies` callbacks. Synthetic input: 10 physical linen, a retained direct delivery of 28 linen units, and one approved bank-funded craft whose selected crafter has no paired recipe evidence. No output proof or aggregate material table is supplied; missing evidence stays missing.

## Concrete consumer reproduction before clean producer handoff

Actual ledger: physical10, known requested0, one `unknownMaterials` row for the approved craft. Preview: target14, suggested gap4. Actual UI text:

> B12 target 14; physical 10; suggested gap 4. Limited: retained delivery proxy, not consumption. History retention/start coverage and actual consumption are unknown. Craft completions and donations are not consumption. Item-ID totals do not promise exact variants.

The specific unknown approved craft-material demand is not surfaced with the numerical suggestion or in the review controls. Two checks fail: suggestion lacks explicit material-demand uncertainty; actual review lacks that warning. A historical-consumption caveat is not the same as missing approved material demand.

Thirteen checks pass: exact recorded physical stock, unknown-material ledger row, no invented ingredient quantity, retained history does not erase unknown coverage, read-only preview, preserved explicit seven-unit choice before and after Create, manual contract quantity, no stock/request mutation, no completion from a promise, actual verified receipt credit, explicit officer completion and no Lua errors.

Producer branch `fix/verified-craft-materials` was still at committed `6c977c2d4b8a5cd8faff461324713104d0c92438` with the new CraftMaterials/BankRequestStock/BankLedger changes uncommitted at inspection. Those files were inspected read-only and not borrowed/reloaded piecemeal. This is an initial consumer reproduction, **not** the final clean-producer integration result. Completion requires composing the producer's actual clean head and rerunning the real consumer, including its fourth BankRequestStock return and ledger unknown-material evidence.

Reported concrete findings to coordinator before any runtime change. Await producer/root handling of the display contract. Existing manual choice and verified-donation completion semantics should be preserved. All live tests remain NOT RUN.

The fixture accepts either an explicit material-demand refusal or a disclosed manual quantity. If uncertainty prevents new creation, it creates a known-demand control first and restores the unknown request before testing pledge/receipt/completion. This keeps the delivery check independent of the new proposal policy.

## Authorized isolated exploratory producer snapshot

Coordinator authorized copying current public producer sources for exploratory work. The isolated directory is `C:/Users/Owner/AppData/Local/Temp/epu-supply-craft-exploratory-01/source`. Consumer tracked files were extracted from its committed archive; only the listed public producer files were overlaid, and CraftMaterials.lua was inserted after Safety.lua in the copied TOC. Neither worktree's runtime files nor any private configuration were modified. No producer code was reloaded piecemeal into a running consumer.

**EXPLORATORY / UNCOMMITTED / NOT FINAL:** the native-scan consumer test passes **14 checks**. It supplies synthetic GetBuildInfo/native profession input, then uses unchanged scanning/publication, CraftMaterialPlan, BankRequestStock, BankLedger and D12. No manually assembled output proof or legacy material/market aggregate is used. Fixed five-output scans yield three crafts/six ingredients for eleven requested units; variable output, changed build and missing native client context become unknown. Actual rescan restores known evidence.

The original demand-uncertainty consumer test on this copy has **12 PASS, 3 FAIL**. The third failure is new to the composed producer: manual Create is refused because the new ledger marks demand coverage unreconciled, but D12 returns its generic re-review message rather than identifying missing material demand. The proposal/UI still show target14/physical10/gap4 without a material-demand warning. Known physical stock is preserved; existing contract verification and completion remain successful using actual donation evidence with the unknown request restored.

The required clean producer integration remains pending. The new scan test fails explicitly if CraftMaterials.lua is not composed; it never silently skips that dependency. Hashes identify this exploratory snapshot only, not a reviewed or final producer build:

```json
{
  "status": "EXPLORATORY_UNCOMMITTED_NOT_FINAL",
  "consumer_head": "9b20d08c2ead32f65b7600a2d186b77c6a594464",
  "producer_head": "6c977c2d4b8a5cd8faff461324713104d0c92438",
  "source_sha256": {
    "EPUGuild/Bank.lua": "1798f5b5af199a2ffbd272da74a305bc13b61c71ec8524bf4b4c6550a1032a73",
    "EPUGuild/BankCatalog.lua": "1f1d05f966c1a4bf84b7455376c45d9e414d146b09c874536daaaf0117f72bfa",
    "EPUGuild/BankLedger.lua": "7e6e7ead2be3e06473efad6ccb27fa4bc9b7f47981a9fc2cc3b298b7230d4cf8",
    "EPUGuild/Data.lua": "606ce326ee04717ca7594a461ba53e216f59b88ff8e57e6928c69079ec2213e3",
    "EPUGuild/MemberMail.lua": "3d6c5166c71542a78f69f89cbd6bc6b0859df87c5de352b8200dd9645fe89964",
    "EPUGuild/Planning.lua": "f717f598cb874a3f99c60c434bc9ef31231a6a9e7db703f1a9ffd86bf8af004d",
    "EPUGuild/UI.lua": "874775950a81740702869669185a9667de19c543362f32b6806ed82518215068",
    "EPUGuild/CraftMaterials.lua": "08622f21a2eef1926e17661af8f483a25c97fcd55071fce9ed650ac1ab11f26d",
    "tests/simcore.py": "32b0c8b389b4ba6296ed0fc289a2bf38ea52d51db2d79e3475cabedce8849ac8"
  },
  "composed_toc_sha256": "236738020f646ee101ab46cdc534c861cfef63a8c2e5d7f1616e567d7ab543f4",
  "test_sha256": {
    "test_supply_demand_uncertainty.py": "8518671689a4a54f4f931f9fc0400114e97aca647ebb4a356f8a664e7710656d",
    "test_supply_scanned_material_contract.py": "a83dcd31776a3fcdbf87ef8533241b12fead56bcd0cb147a10212e1014c656a7"
  }
}
```

## Authorized D12-only runtime correction

After the three concrete regressions were reported, coordinator explicitly authorized changes only to existing SupplyContracts.lua/UI. Producer runtime, Data/BankLedger/bridge/shared UI and source-inventory paths remain untouched. The earlier test-only scope describes the initial reproduction, not this authorized follow-up.

Runtime correction head `66d2e32b3bf32c0780fc4b10ee0aa5adcf4f6cf3`: unknown material demand (`availabilityKnown==false`, nonempty `unknownMaterials` or `stockUncertainty`) sets private proposal `demandKnown=false`, omits `suggested`, and explains unresolved recipe/output evidence. The actual review displays physical stock and known deductions separately; it shows no numeric target/gap for unknown demand and preserves typed quantity. Create retains the existing reconciliation policy; when that existing policy refuses an unknown-demand report, its message now directs review of affected craft requests and current-client profession rescan/sharing. No new approval step. Receipt verification/completion code is unchanged.

**142 supply checks PASS in the isolated exploratory composition**: 39 transport +59 original D12 model/UI +11 independent receipt boundaries +18 unknown-demand consumer +15 actual native-scan/context consumer. The producer files in that copy still match every recorded snapshot SHA256 above. Dedicated embedded runtime child import paths point to that copy, so the subprocess suites actually load the recorded producer rather than the legacy checkout.

The committed PR base still lacks the producer API; its native-scan test fails explicitly until the clean producer is composed. These 142 checks are exploratory, not a final clean-head/CI claim. Final producer commit/hash rerun remains required. Fixed consumer/test file hashes:

```json
{
  "EPUGuild/SupplyContracts.lua": "b8abd7775a6854ab53940524a97b15e88f5b74e0a2f243881fe880a8160e682d",
  "EPUGuild/SupplyContractsUI.lua": "91af1ba6c38585ebd79407b9a8c886e30f14998df45fb476a253691b4d384030",
  "tests/test_supply_demand_uncertainty.py": "961e93cc2378609372b70986fbd030906b26a4d62f688d4cf9185d0c59b0f79b",
  "tests/test_supply_scanned_material_contract.py": "fe3da635a29b7656f236ea1bad55e088a9b95435f5999b9346e62b96706c2eaa"
}
```

## Final delivered committed-source verification

Final producer **`dbb8cd2963eca0af6ca7d94e4e703f6fdd70f45b`**, draft PR203, was delivered by coordinator after implementation eb3093f, root507a composition and final guards. It is composed here at **`c834c21d8583925447dcfb5ceeadab9012f11c9d`**. The focused PR201 base `test/supply-demand-producer-base` is pinned to that exact producer commit. D12 runtime correction remains **`66d2e32b3bf32c0780fc4b10ee0aa5adcf4f6cf3`**.

Actual committed-source results, separate from every exploratory run above:

- `tests/run_all.py supply`: **142 PASS/3s**, all suites passed (39 transport,59 existing model/UI,11 independent receipt boundaries,18 demand disclosure/refusal/manual-choice checks,15 actual scan/context checks).
- `tests/run_all.py craft_material`: **106 PASS/4s**, all suites passed (29 context,5 bounded performance,72 producer material checks).
- `git diff --exit-code dbb8cd2 --` for all listed producer source paths: clean. No copied uncommitted files or producer edits are part of this verification. Runtime subprocess imports point to this composed checkout.
- No broad test expansion was required for this bounded consumer handoff. PR CI is tracked separately; neither the producer's previous full count nor exploratory counts are substituted for these exact runs.

The three concrete consumer regressions are resolved. Typed quantity and the existing Create reconciliation policy are retained; verified donation completion remains unaffected. No new runtime source file, source-inventory path or protocol was introduced. Live gates remain **NOT RUN**. Remaining hook: root integrates the focused PR201 correction with producer PR203 and records combined CI/live status separately.

SHA256 of exact producer **committed Git blobs** (normalized repository bytes, not platform checkout line endings):

```json
{
  "EPUGuild/CraftMaterials.lua": "146a5f7a40b1f876bc9ff8e85d8185fd780991c9de8b994c46b91198aee8ccbf",
  "EPUGuild/BankCatalog.lua": "3fe0ac92488901ecc9f13b5eefc33d0e489170b1b0ae2c27cd638fea4534bf76",
  "EPUGuild/BankLedger.lua": "b7598da928e9d1d7c5481f08395b66f77f9716edbd9a7468322dc3a39dbb6b61",
  "EPUGuild/Data.lua": "e0db93f1ca1751ed20aba5da559ca53f136a832fedecb2873b236e1b1c9bdfca",
  "EPUGuild/Planning.lua": "7c487ff8471db1a96edff8452a9b9354d95afc67005198c446c6d1c92a313e8b",
  "tests/simcore.py": "17dae30c5ef6f8e79437771a020367137b9bd66c521db82805b0f3630b39d7a4"
}
```

## Reason-specific guidance follow-up

Runtime follow-up `4881774e88bb6e3850f98b56e661a960dde40ca9` derives its explanation from the first usable unknownMaterials reason, falling back to stockUncertainty. Missing/unshared/outdated or mismatched-client evidence gets a rescan/share step. Variable yield, optional ingredients and ambiguous recipes retain their actual producer explanation and direct the player to review requirements with the crafter or arrange materials manually; they are not promised a rescan fix. Refusal policy, typed values and donation completion are unchanged.

Latest clean producer robustness head **c2ca5202b9f4e468afc70621f741b25361f6cf72** is composed at **af2fd925fdb85968bb97a229eab8a7a44434ac76**. Exact rerun: **147 supply checks PASS/2s** and **116 craft-material checks PASS/1s** (39 context,5 performance,72 material). Actual scan/UI checks cover missing proof, mismatched build, variable output, optional ingredient choices, ambiguous same-output recipes and retained typed quantity. The final producer follow-up changes Python robustness only; the previously recorded committed Lua producer blob hashes remain unchanged. No API, approval, protocol or source-inventory change.

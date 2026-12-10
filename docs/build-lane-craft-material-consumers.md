# Independent verified craft-material consumer tests

Lane: `test/craft-material-consumers`, isolated `roadmap-restock-craft-contract/epu-guild-tools`. Initial base: root integration `efa9a09690870972c7e2116c7cf7c74e247c6ff6`. Initial scope: one new regression file and this lane document. Root subsequently authorized the narrow RestockTargets.lua / RestockTargetsUI.lua correction described below; all other runtime and existing test files remain untouched.

## Producer contract to verify at its clean final commit

The draft producer in `fix/verified-craft-materials` exposes `ObserveCraftOutput`, `RecipeOutputEvidence(key,crafter)` and `CraftMaterialPlan(request)`. Evidence is paired within a character/profession/guild scan with matching timestamp, fixed output and reagent map. `BankRequestStock` returns an uncertainty list, `BankItemLedger` exposes unknown material demand and reconciliation, and existing B10/B12 consumers must not allocate/apply against unresolved demand. These names describe inspected work in progress; they are not evidence that the final producer has been committed or validated.

## Independent cases

- Five requested output items, observed fixed yield four, paired reagents three cloth and two thread: two fresh crafts, six cloth and four thread. Conflicting global mats/market quantities must not substitute for the paired scan.
- One/two/four output units already delivered: recalculate ceiling from remaining output, never subtract historical supplied materials or infer actual consumption. Check both ledger deductions and kit free stock; stale restock previews cannot apply.
- Include a real pending bank request and upcoming material kit: outstanding demand is subtracted once, and B12 uses ledger plus additional kit missing quantity without counting craft output as delivery-history consumption.
- Same output in another profession with conflicting reagents or yield: unknown, even when global mats/market data offers a convenient value. Matching paired evidence may agree without being market proof.
- Legacy/no proof, omitted recipe proof, variable yield, malformed/incomplete scan, wrong character/profession/guild binding and stale scan timestamp: no exact material plan. Free-stock uncertainty is explicit; B10 allocates zero; B12 cannot apply an apparently exact policy.
- Actual UI presentation keeps unknown material demand visible. Read-only planning and refused actions do not alter guild data, private plans, inventory or outbound messages. No successful policy Apply, request Commit, inventory move or Send is exercised.

## Execution gate

Root subsequently authorized exploratory assertions against an isolated copy of the public working sources. Final validation still requires the producer's clean committed API and exact hash. Rebase this unpublished test-only branch onto that hash, rerun the fixture there and record the final producer/test heads before opening the focused draft PR. Live client and private-data checks remain **NOT RUN**.

## Exploratory evidence — not final producer validation

Added `tests/test_craft_material_consumers.py`: **121 checks passed** against a frozen temporary copy of the producer's public EPUGuild directory and its simcore/stubs fixture helpers. No producer checkout files were changed. No private configuration was read/copied. Snapshot was taken while producer HEAD was `6c977c2d4b8a5cd8faff461324713104d0c92438` with uncommitted changes; this HEAD does **not** describe the tested runtime bytes.

Snapshot SHA256 manifest: `E10EBF96E3FF292F881AE37F3A053466A2A356355D6DB3B8E3F0C1E6BCD54AD5`. Snapshot CraftMaterials.lua SHA256: `08622F21A2EEF1926E17661AF8F483A25C97FCD55071FCE9ED650AC1AB11F26D`. The new fixture was copied into that isolated test directory and run using the existing Lua 5.1/lupa test interpreter. Final source-commit evidence remains pending.

Known-path fixtures call the actual observation and publication-evidence builders, with client context obtained through a synthetic `GetBuildInfo` API before addon initialization. They verify the exported source context matches the proof and live API context. Unknown-path fixtures also cover missing/failing GetBuildInfo, context omission and live build changes after export. Neither market `mq` nor global mats are accepted as proof. Refused actions and previews are checked against canonical guild/private/outbound/inventory snapshots; all remain unchanged.

Concrete presentation concern for runtime owner: when approved craft demand is unknown, B12's summary still offers numeric minimum/target values from **known demand only** (in this fixture: 2 and 2), while a separate coverage line warns of one unknown craft-material list. Apply correctly refuses and the ledger is unreconciled. The test verifies both the warning and refusal; it does not claim that the numeric summary is a complete demand forecast. Consider explicitly labelling the numeric proposal as incomplete/unknown in the summary. This concern was subsequently corrected under explicit root authorization below.

## Authorized narrow B12 correction

Focused runtime commit: `be938faf60ea298c1ee3efff5fa981b2fe84e558` (only RestockTargets.lua and RestockTargetsUI.lua). A report is partial when availabilityKnown is false or unknownMaterials is nonempty. Numeric baseline/formula and policy semantics remain; the summary labels a partial known-demand baseline and full target UNKNOWN. Confidence prioritizes the unresolved craft reason over retained-history confidence. Apply refuses with the reason and concrete rescan/refresh guidance. It neither clears nor overwrites user-entered values on refusal. Known-case presentation and behavior remain unchanged. No Data/BankLedger/bridge modifications or new approval flow.

Validation: **148 exploratory consumer checks passed** using the same isolated producer snapshot overlaid only with these two B12 files. **64 existing integrated restock checks passed** on this lane's root-integration base. New checks verify the exact source reason, retained-history priority, unchanged numeric baseline, visible unknown-target labels, both edited values surviving refusal and unchanged known-case wording. No successful policy action or gameplay action was invoked.

The producer remains uncommitted at this handoff. These passes are not final producer-commit evidence. Exact clean-producer rerun and a focused draft PR remain pending that external dependency.

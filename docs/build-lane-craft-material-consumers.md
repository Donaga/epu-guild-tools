# Independent verified craft-material consumer tests

Lane: `test/craft-material-consumers`, isolated `roadmap-restock-craft-contract/epu-guild-tools`. Initial base: root integration `efa9a09690870972c7e2116c7cf7c74e247c6ff6`. Scope: one new regression file and this lane document only. No runtime files or existing tests are owned here.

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

Wait for the producer's clean committed API; base the test candidate on that exact hash before running. Do not load uncommitted producer files into the assertions or report them as final evidence. Record exact producer/test heads, commands, results and draft PR here after completion. Live client and private-data checks remain **NOT RUN**.

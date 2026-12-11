# Independent bounded D12 peer review

Reviewed committed `feat/supply-contracts` source `1f2c8a9` in an isolated worktree. No runtime/UI/profile/workflow edits, private configuration/data reads, real guild traffic, binary execution, deployment or release occurred. This is a bounded replay/authority/privacy review, not full-source or live security certification.

`tests/test_supply_peer_boundaries.py` adds 11 independent checks against the actual module:

- Two already-issued local receipt previews cannot allocate one donation to two contracts.
- The same receipt ID announced for another contract quarantines credit across both allocations; a newer replay does not silently resolve that ambiguity.
- Verification arriving before its contract creates no invented contract. Contract/proof without exact donor consent and a matching local donation remains uncredited/unknown.
- An officer cannot impersonate another member's pledge. A direct donor pledge plus exact local donation can restore late-order evidence.
- Losing current verifier authority removes credit. An identical current-officer reattestation restores only matching retained evidence.
- These cases produce no Lua runtime errors.

All 11 new checks passed. The existing 96 supply/transport checks also passed at this source, including explicit paged late-join repair, terminal reordering, per-sender limits, real reliable-queue guild/character/authority guards and bounded UI controls. The actual message handler remains Sync.lua's existing D dispatcher delegating MergePlanning; the extension is D.supply version 1, not a new message kind. Promise authorship is exact authenticated sender identity; officer relay is current attestation, never historical signature or another person's consent.

No additional concrete runtime defect was established. Completed state is an officer workflow record; subsequent missing/revoked/conflicting receipts still remove current displayed credit as the source contract documents. It is not atomic network consensus or proof of physical delivery. Offline author promises and completeness remain unknown until direct repair.

Integrate the test/doc commits only after the D12 owner provides a clean composed source/profile head, then rerun the combined suite. Inherited source-inventory/profile failures are separate prerequisites, not a reason to weaken these fixtures or claim final acceptance. Live client layout, actual paced guild transport, role changes, cloud/helper delivery and real receipt retention remain NOT RUN.

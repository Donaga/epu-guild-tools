# Helper sync walkthrough (A12 companion candidate)

The helper's **Sync walkthrough** button complements the addon lessons in `contextual-walkthroughs.md`. It is a standalone usable Tk guide, not a claim that E02's remaining end-to-end receipt work is complete.

## Actual controls and evidence

The five steps name the existing **Check setup**, **Test cloud round trip**, **Sync progress**, **Backup**, **Verify backup** and **Rehearse recovery** controls. Their observations come only from the existing `diagnose(..., probe=False)` and `sync_progress(...)` readers. The guide never calls a probe, sync cycle, recovery/write operation or game reload. A user who wants a probe must explicitly use its normal main-window control.

A signed feed is not a cloud round trip. A valid existing nonce acknowledgement can show that the recorded test returned, while provider online/available-offline status remains unknown. An approved game export is a timestamped saved snapshot; later in-memory changes remain unknown until the user saves. Inbound data loads at login/reload. Queue handling may include rejected/stale actions. A signed bot receipt acknowledges a recorded upload sequence, not every Discord action/message edit.

All labels describe observations (`OBSERVED`, `WAIT`, `UNKNOWN`, etc.), never an overall healthy/end-to-end-complete state. Missing/invalid/unbound timestamps or connection evidence do not become successful proof. **I reviewed the limits** acknowledges instructions only and does not change any stage state.

## Context, privacy and concurrency

The GUI provider scopes observations to the currently selected folders, helper/guild/key, approved characters and account. It uses an opaque digest internally; old connection state/nonces are not reused for another scope. A context change resets the instruction acknowledgement.

The guide renders only fixed allowlisted check/stage names, states and timestamps/ages. It discards raw diagnostic descriptions, message contents, private paths, names, IDs and secrets. Generic exception messages avoid exposing source details. The digest is never displayed or shared.

While the existing sync/recovery worker is busy, the provider is not called and old observations are replaced with an explicit waiting state. The guide does not reserve a writer slot or interfere with normal explicit actions. Its window/widgets are reused, closing revokes old guide callbacks, and no guide progress/config/state file is written.

## Packaging and validation

`sync-helper/sync_walkthrough.py` is a normal imported Python module, so the existing PyInstaller source analysis includes it. No new shared bridge protocol or package asset is introduced. The helper's updater-preference block is unchanged.

`tests/test_helper_walkthrough.py` covers actual main-helper/Tk guide callbacks, navigation, busy recovery reservation, context/nonce isolation, private display exclusion, missing/invalid timestamps, proof distinctions, reused widgets, dismiss/reopen behavior, generic errors, and byte-for-byte preservation of synthetic connection/game/helper files. Fixture setup creates signed feeds/acknowledgements before the guide; the guide creates none.

Live executable/cloud-provider/WoW verification is NOT RUN. No actual volunteer connection, private installed config, live bot, installed helper or release is changed by this candidate.

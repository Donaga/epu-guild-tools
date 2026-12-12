# Private saved-data backups and offline restore rehearsal

This source tool creates versioned, verified snapshots of EPU SavedVariables and tests recovery **outside the game**. It does not install a restored save, merge transactions, run Lua, or change bot/helper configuration. Explicit Backup/Verify/Rehearse controls are also implemented in the helper. These controls are released in 0.47.2. Snapshot/verify/rehearsal passed on six offline save copies; live-client recovery remains unverified. Automatic scheduled snapshots are not implemented, and the tool does not perform live restore.

## What is protected

- Account `EPUGuild.lua`: `EPUGuildDB`, including stored permanent gold summaries and preferences.
- Character `EPUGuild.lua`: `EPUGuildCharDB`, including character preferences.
- Only these two single-table SavedVariables formats are accepted. Configuration files, connection keys and bot tokens are not selected.
- Bundles still contain private guild/player data, notes, and any bridge state stored in the selected save. Keep them private. This is **not** a public diagnostic export or an encrypted backup.
- SHA-256 checks detect accidental changes; they do not authenticate a backup from another person.

## Create a backup

In the packaged helper, use **Backup** and select the account/character EPUGuild.lua files, then a private offline parent for a new bundle. The confirmation lists exact numbering/selection order and warns about private data. **Verify backup** inspects the selected bundle; **Rehearse recovery** asks for a new offline destination and explicit confirmation. No Python command is needed for these helper controls.

For source-checkout CLI use, run Python 3.12. Quit WoW normally first so the latest in-memory data is saved; a snapshot cannot recover changes WoW has not yet written. Do not force a reload during combat. Keep an independent copy outside the live save folder; cloud synchronization alone can propagate damage/deletions.

Example PowerShell commands (replace the sample paths):

```powershell
python epu-discord/saved_backup.py snapshot --source 'D:/Games/Forever/WTF/Account/MYACCOUNT/SavedVariables/EPUGuild.lua' --destination 'D:/PrivateRecovery/EPU-2026-12-10-0800'
python epu-discord/saved_backup.py verify 'D:/PrivateRecovery/EPU-2026-12-10-0800'
```

The destination's parent must already exist, and the destination itself must be new. Each snapshot has a format version, unique identifier, UTC creation time, per-file variable name, byte count and hash. Reusing an existing directory is refused. There is **no automatic expiration or pruning**.

Repeat `--source` to include character saves. Payloads are named `save-001.lua`, `save-002.lua`, etc., in selection order; keep a separate private note mapping these positions to the original account/character. The core manifest deliberately omits original paths and character names. The helper additionally writes a **private** source-map.json sidecar binding selection-order references to the bundle ID and each payload hash/size/variable. Original paths are shown only in the local verification result/private map; they are never used as restore targets. A missing/mismatched map does not invalidate intact payloads or prevent isolated rehearsal. Map matches detect accidental mixing; origin/path provenance is explicitly unverified because someone can rewrite metadata. Do not publish this sidecar. Automatic account/character discovery is not implemented.

Saves over 64 MiB, parse failures, links/junctions and files changing during the read are refused. Retry a changing file after WoW has exited and cloud synchronization is settled. If creating a bundle is interrupted, it may remain incomplete; `verify` must succeed before relying on it. Nothing deletes old backups automatically.

## Rehearse recovery

```powershell
python epu-discord/saved_backup.py rehearse 'D:/PrivateRecovery/EPU-2026-12-10-0800' --destination 'D:/PrivateRecovery/Rehearsal-2026-12-10-0800'
```

The tool verifies inventory, hashes and Lua parseability before making a new output directory. It rechecks bytes before writing and verifies each recovered file. Output goes into separate numbered subfolders containing `EPUGuild.lua`. It refuses existing destinations and paths inside `WTF`, `Interface`, `AddOns` or `EPUGuildSync`. It never replaces an active save, even if that save is now corrupt.

A successful rehearsal establishes byte-preserving recovery of this snapshot. It does **not** establish that WoW can load it, that an addon schema migration is compatible, or that Discord will accept old replay sequences. Do not roll old bridge state into a live connection without a separately reviewed recovery procedure. Never merge a backup into current gold history: that can duplicate transactions. Actual live recovery remains a manual, backed-up, game-closed operation and is not performed by this tool.

## Validation

`python tests/test_saved_backup.py` uses disposable fixtures only: account and character data, corrupt-current-save recovery, tampered hashes/inventory, source changes, format/variable restrictions, no overwrite, private errors and forbidden restore destinations. The full suite discovers it through `tests/run_all.py`.


### Helper integration validation

- 10 fixture mapping checks: source ordering, private source references, read-only
  inspection, bundle/payload mismatch detection, legacy no-map compatibility and
  offline recovery unaffected by an untrusted mapping.
- 17 display-free tests drive the production helper buttons and workers through
  confirmation, cancellation, busy/modal guards, verification, offline rehearsal,
  forbidden destinations, private error messages and unchanged credentials/state.
- These checks do not establish live Tk layout, packaged Windows operation,
  actual WoW schema migration or live bridge recovery. No live/private game files
  or volunteer folders were used.

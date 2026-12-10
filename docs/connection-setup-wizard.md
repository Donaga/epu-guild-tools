# Local organizer connection wizard (E10 candidate)

This standalone source CLI previews and confirms creation, key rotation or revocation of one helper connection. It uses the existing organizer `sync_helpers` map and helper `connection.json` format. It does not change guild ranks, grant officer transport to new connections, start services, send Discord messages, create probes or configure provider sharing.

## Prepare locally

Use a source checkout and Python 3.10 or newer. No third-party packages are required by the wizard. Keep the organizer config in a private local directory outside every helper folder tree. Backups beside that config contain credentials and must remain private, with suitable filesystem permissions; Windows inherits directory access rules. Do not put this directory in a shared folder, public bundle or repository.

Create one empty, separate local provider folder for each selected connection/provider location. Never reuse another helper's folder or a parent/child of it. Configure provider sharing separately for the intended person only. Provider identity, sharing invitation, permissions and offline availability require external setup; a local folder is not cloud-delivery evidence.

Pause the bot and affected helper before applying. The wizard lock serializes wizard instances only; it cannot stop other programs or cloud synchronization from writing. Review every path and character scope on the private preview screen.

## Commands from the repository root

The following are example paths and names. Substitute only explicitly selected private local files; these commands do not search for a config automatically.

```powershell
python epu-discord/connection_wizard.py --config C:/Private/EPU/config.json create --helper volunteer-one --character "Ana Stone" --character "Ben Stone" --folder C:/HelperFolders/OneDrive/volunteer-one --folder C:/HelperFolders/GoogleDrive/volunteer-one
python epu-discord/connection_wizard.py --config C:/Private/EPU/config.json rotate --helper volunteer-one
python epu-discord/connection_wizard.py --config C:/Private/EPU/config.json revoke --helper volunteer-one
```

Every command first prepares a read-only local preview. Type exactly `APPLY` at the prompt to write; any other answer cancels without writes. There is no silent `--yes` mode. The preview displays the selected helper ID, full character scope and local destinations so you can review them, but never a connection key, Discord token or unrelated config contents. Do not post the private preview publicly.

Creation generates a unique random key, defaults `officer` to false, and writes matching connection files in the selected folders. It refuses existing helper IDs and nonempty folders. Rotation changes only that helper's key and connection copies, retaining existing character scope, enabled status and officer-transport setting. It refuses disabled helpers and mismatched existing connection files. It does not add officer powers or re-enable a revoked connection. This candidate does not edit the scope of an existing helper; use a separately reviewed new connection when a different scope is required.

Rotation does **not** revoke access in OneDrive/Google Drive. Remove former recipients in the provider before rotating; anyone retaining folder access can receive the new key. Restart the affected helper so it reloads the new connection. Old signed files will fail under the new key until the bot publishes fresh ones; normal feed publication may wait up to its existing 60-second deduplication interval.

Revocation changes only the selected config entry's `enabled` flag. It leaves connection keys/files intact so the normal bot can publish a signed disabled feed. Revocation can proceed when a selected provider folder is absent. Restart/reload the bot configuration before considering its upload acceptance disabled. An offline helper cannot learn revocation immediately and may retain previously staged data. Provider sharing removal is separate. Existing bot whitelist handling queues the corresponding in-game scope removal when the bot resumes; an officer must import it, or review the documented in-game removal command. No game rank changes occur.

## Backup and interruption behavior

Before applying, the wizard rechecks captured file bytes and folder isolation. Changed input requires a fresh preview. It writes and verifies a new private `connection-backup-<random>` directory beside the organizer config, including numbered original files and a `manifest.json` with original destinations, presence flags and SHA-256 hashes. Treat the entire directory as credential-bearing private data. The wizard does not create a public/export bundle.

Connection files are replaced first and organizer config last, with flushed temporary files and per-file atomic replacements. This is **not** an atomic transaction across folders or a crash-safe distributed protocol. A normal failure attempts to restore changed files and reports incomplete rollback explicitly. A crash or failed rollback requires keeping services paused, checking the private backup hashes and restoring each original privately; manifest entries marked absent identify files created by the attempt. Do not automatically execute a manifest from an untrusted source. A stale `.wizard-lock` is intentionally not removed automatically: resolve the interrupted session before removing that lock.

E03's helper backup controls cover selected game SavedVariables and offline rehearsal. This wizard's private JSON/config backup has a separate purpose and is not a replacement for E03. No E03 helper UI file was changed.

## Verify after setup

Restart the bot and affected helper after reviewing the local result. Complete the existing helper **Test cloud round trip** flow. Only a matching signed reply observed back at the helper establishes that test's round trip; an organizer-local reply or a writable folder does not. Then follow existing game whitelist/export/import and bot-receipt checks. Neither probe success nor wizard success proves a Discord application update or a complete game workflow.

Automated fixture tests exercise the actual CLI and existing helper loader/signature publisher. Actual provider setup, private account permissions, packaged GUI and live WoW/Discord workflows remain **NOT RUN** for this candidate. No wizard command has been exercised on a live private config or volunteer folder during development.

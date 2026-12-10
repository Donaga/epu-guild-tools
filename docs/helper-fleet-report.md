# Organizer helper-fleet report

From a source checkout, run either command with an explicitly selected absolute private organizer config path:

```powershell
python epu-discord/helper_fleet.py --config C:/Private/EPU/config.json
python epu-discord/helper_fleet.py --config C:/Private/EPU/config.json --json
```

The command validates the existing `guild_key` and `sync_helpers` connection fields, ignores unrelated config fields, and reads existing signed local evidence. It never discovers configs, starts a bot, writes a file, creates a probe or contacts Discord/providers. No administrator permission is required.

Text and JSON output contain only ordinal connection labels, fixed states, counts and timestamps/ages. Helper IDs, character names, keys, paths, notes, locations, packet contents and probe nonces are excluded. Errors use fixed wording and do not echo the input path or parser content. The config path supplied on the command line may remain in your local shell history; output does not repeat it.

Ordinal labels follow config insertion order and are not durable IDs. Use the private config locally to associate a row with a connection; do not replace the redacted labels in shared reports. Missing, invalid, expired or future evidence stays unknown. A local bot receipt or probe reply is not proof of return delivery to the helper. Online status and game import remain UNKNOWN. Helper version also stays UNKNOWN unless the volunteer explicitly enables the separate [optional observation report](helper-health-observations.md); then it is labelled helper-reported, never independently verified.

To test transport, use the existing helper's explicit **Test cloud round trip** flow and inspect the matching signed reply at that helper. This report only observes existing opt-in probe evidence and does not initiate that test. Actual provider, game and Discord checks remain separate live gates.

The source CLI was exercised only against disposable synthetic configurations during development. Live private configuration, provider access and game workflows were not exercised.

Optional helper observations are off by default, connection-scoped, bounded and expiring. The organizer CLI consumes them read-only; it cannot enable another helper's sharing. See [consent, withdrawal and privacy boundaries](helper-health-observations.md).

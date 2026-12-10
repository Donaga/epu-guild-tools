# E12: always-on Discord companion evaluation

Evaluated 2026-12-10 against integration source `0c4c1ff202de93fe8cbb2742e8eb358f2ad43a1a`. This is a planning candidate, not a deployment or a hosting purchase. Stable remains 0.43.3; the 0.44.0 roadmap candidate is unreleased. No live configuration, cloud folders, accounts or secrets were inspected.

## Recommendation

Keep one central bot on the existing Windows PC and use independently authorized volunteers running the sync helper for now. This preserves the implemented delivery path without buying infrastructure before live E07/E09 acceptance. It still depends on that PC being awake, online and signed in. A helper is not a second bot and does not take over the Discord token.

If PC availability proves inadequate after recording real outages, pilot one Linux bot host with a narrowly scoped, explicit cloud-file transport adapter. Prefer this as the long-term experiment over a Windows desktop VM. The Linux route needs engineering and synthetic/live delivery gates before support: today's local-folder bridge is not an API transport. Do not migrate the working bot just because a cheap VM exists.

A Windows VM is the lower-code exploration only if its exact OS, persistent user session and both provider clients are supported and tested. A browser-accessible server is not proof of working desktop synchronization. Running WoW on the host is outside this proposal; volunteers remain the game bridge.

## Current evidence and limits

- [Bot entry point](../epu-discord/bot.py) takes an `InstanceLock` from [self_update.py](../epu-discord/self_update.py). It uses a local OS file lock (`msvcrt` on Windows, `flock` otherwise). This prevents two processes sharing that local lock; it is not a distributed lease or fencing mechanism across PCs, VMs or cloud folders.
- [Shared bridge](../epu-discord/shared_bridge.py) reads local configured folders, verifies signed helper uploads and writes per-helper signed feeds with sequences and receipt references. Local atomic replacement does not prove atomic provider upload, remote delivery or game import.
- [E07 fixtures](build-lane-e07-multi-helper-tests.md) cover 25 deterministic replay/delay/signature/interrupted-write cases. They do not test actual provider convergence, conflict copies, simultaneous OS writers or all restart scenarios.
- [E09 evidence](build-lane-e09-helper-fleet-evidence.md) can show observed signed upload/feed/save times and published receipts. Helper online state, version and game import remain UNKNOWN. A fresh file, console or VM ping cannot substitute for end-to-end delivery.
- [Windows supervisor](../epu-discord/start.bat) and [supervise.py](../epu-discord/supervise.py) are current operational paths. The Python bot and POSIX lock branch are not a verified Linux installation; dependencies, local game-path assumptions, self-update/supervision, permissions and persisted state must be exercised on the chosen Linux image.
- WoW writes SavedVariables on logout/reload and reads its inbox on login/reload. Hosting changes neither boundary. Guild sync can relay imported changes to online members; it does not let the host inject messages into a running game. No automatic reload or remote game control is proposed.

## Options

| Option | Benefit | Remaining work and limitation | Recommendation |
|---|---|---|---|
| Existing Windows PC + volunteers | Uses existing desktop folders and stable launcher; no new hosting bill | PC power/internet/sign-in/sleep remain central dependencies; helpers cannot continue bot Discord actions if it stops | Keep now; measure outages and delivery stages |
| One Windows VM + desktop providers | Closest to existing folder architecture; removes home power dependency | Supported OS image, licensed desktop/session behavior, updates, reconnect/reauth, reboot and logoff behavior; RDP is an admin surface | Conditional pilot only; not assumed unattended |
| One Linux VM + API/rclone spool | Small host; potential boot service without desktop login | New allowlisted file transport, OAuth renewal, quotas, remote IDs, crash-safe staging, supervision and backup tests | Preferred future pilot after transport gates |
| Managed container/app host | Provider handles some restart/deploy operations | Persistent durable state, long-lived Discord Gateway, no idle suspension, private outbound cloud credentials, release rollback; current Windows EXEs cannot run there | Reevaluate only with explicit persistence/uptime quote |
| New HTTPS relay | Avoids desktop provider sync on organizer side; could support leases later | New authenticated service, per-helper revocation, durable queue, TLS, rate limiting, monitoring and compatible helper releases | Larger separate project; not necessary to evaluate hosting |

None is automatic active-active failover. Discord supports multiple sessions for legitimate purposes, but that does not make EPU state/message writes safe on two hosts. Follow Discord's [Gateway lifecycle and session limits](https://docs.discord.com/developers/events/gateway); reconnect storms require backoff, not duplicate supervisors.

## Cost worksheet, not a purchase quote

Primary prices were read on 2026-12-10. Currency is USD before tax. Proposed region for a later pilot is US East (N. Virginia); **no region/account-specific checkout estimate was obtained**. The published [AWS Lightsail bundle table](https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-bundles.html) provides reference ceilings, not a complete EPU bill: Linux IPv4 1 GB is $7/month, 2 GB $12/month; Windows IPv4 2 GB $22/month, 4 GB $44/month. These capacities have not been benchmarked with EPU and desktop sync. Tiny advertised entry plans are not a sizing recommendation. Bundles are billed hourly up to the listed monthly plan maximum. IPv6-only plans differ; endpoint connectivity must be tested before selecting one.

Use the current [pricing page](https://aws.amazon.com/lightsail/pricing/) and actual region estimate before approval. Do not count introductory credits as ongoing savings. Keep the reference figures above distinct from these unpriced variables:

| Variable | How to calculate/verify |
|---|---|
| VM | Actual billed hours Ã— current hourly price, capped by the selected bundle terms; include Windows license terms |
| Backups | Retained snapshot/disk GB Ã— current regional rate, plus restore transfer; incremental behavior must be confirmed |
| Storage | Additional allocated GB Ã— current rate; include log growth and state recovery copies |
| Network | Included transfer and excess egress by actual region/destination; unused public IP rules separately |
| Provider account | Existing/free quota only if actually available; extra Google/Microsoft storage or Workspace plan is separate |
| Operations | Named operator hours for updates, OAuth reconnect, monitoring and restore rehearsal |
| Current PC alternative | Incremental measured watts / 1000 Ã— awake hours Ã— local electricity price, plus any hardware/UPS cost |

Monthly total = VM + backups + storage + excess network + provider subscription + operations + applicable tax. Set a billing alert and spending ceiling only after user-approved account setup; none was configured here. A server shutdown may leave billable storage/IP resources, so include an explicit teardown inventory in a future pilot.

## Provider feasibility

[Google's supported desktop systems](https://support.google.com/drive/answer/2375082?hl=en) list Windows and macOS, with no Linux desktop app. Windows Server support alone does not establish unattended service operation. [Microsoft's current OneDrive requirements](https://support.microsoft.com/en-us/onedrive/onedrive-system-requirements) list supported Windows client/server versions and filesystem requirements; verify the exact VM image rather than assuming every Windows Server image qualifies. Neither source establishes a supported headless desktop-sync service for this deployment.

[rclone's headless authorization](https://rclone.org/remote_setup/) supports a browser authorization step on another machine. Its [OneDrive backend](https://rclone.org/onedrive/) supports OAuth and documents inactivity-related refresh-token expiry; its [Drive backend](https://rclone.org/drive/) documents OAuth/service-account options and shortcut behavior. These are feasible components, **not an implemented EPU adapter or proof that volunteers' existing shares are accessible**. Personal/shared-folder ownership, permissions, shortcut resolution and token renewal must be verified with the actual provider/account type in a disposable folder. Do not assume a personal Gmail share is a Workspace Shared Drive or that a service account inherits a person's access/storage quota.

A direct adapter can instead use the [Google Drive API](https://developers.google.com/workspace/drive/api/guides/quotas) or [Microsoft Graph files API](https://learn.microsoft.com/en-us/graph/onedrive-concept-overview). This adds OAuth scope/consent, throttling/backoff, remote IDs and persistent change tracking. The Graph overview partly displayed an authorization notice during review; no tenant-specific policy or effective access was verified. API availability is not permission to read a member's entire drive.

For a pilot, use a local durable spool with narrow directional copies of the bridge's approved filenames, not a mounted cloud filesystem or a bidirectional mirror of the bot directory. Keep `config.json`, `state.json`, bot token, OAuth credentials, helper signing keys, logs and backups out of shared transport. Never run a delete/mirror command across a volunteer folder. Download to a temporary local file, validate envelope/size/identity before atomic staging, and publish only completed signed output. Remote write/revision semantics, delayed old downloads and crash recovery require tests before enabling writes. No adapter commands are included because their safety depends on verified remote IDs and ownership.

## Single writer, backup and manual failover

Maintain exactly one active bot owner/operator. There is no cross-host fencing today. A cloud-synced lock file or timestamp is insufficient: delayed synchronization and partitions can make both hosts believe they own it. If the old host cannot be proven stopped and fenced, do not start the standby with the same production credentials. Automatic failover requires a future authoritative lease plus fencing of Discord writes and cloud publication, not only E07 replay checks.

A future manual handover must:

1. Record exact release tag, timezone/scheduled-post settings, approved helper roster, last state-save time and pending sequence high-water marks without putting secrets in the report.
2. Stop the bot and its supervisor/autostart on the old host; prevent an unattended reboot from restarting it. Prove it cannot write Discord or provider files. If unavailable, use an operator-controlled credential/network fence; credential rotation changes require their own reviewed recovery plan.
3. Back up the stopped bot's private configuration and state together, including message IDs, queued work, acknowledgements and bridge feed sequences. Encrypt access-controlled backups separately from volunteer transport. Back up OAuth/helper keys separately with restricted recovery access.
4. Restore to an isolated destination; validate shape, matching versions, credentials/permissions and all persisted identifiers. Do not reset sequences or start with an empty `state.json`: that risks replay and duplicate posts. A VM disk snapshot taken while writing is not the only recovery copy.
5. Start one supervisor, confirm its local lock and inspect queue/receipt evidence. Reconcile existing Discord message IDs before publishing. Record which stages are observed versus unknown; a published feed is not game import.
6. Roll back only after stopping/fencing the new host. Do not overwrite current state with an older backup after new writes; reconcile newer actions/sequence progress first.

Use existing [helper support instructions](../sync-helper/README.md) and [E03 backup scope](saved-data-recovery.md) where present; host-wide private bot/provider backup and cross-host restore are additional requirements. E03's personal source-export/rehearsal candidate does not certify this handover. Helpers continue to hold only their own authorized connection keys, never the central bot token. Cloud-folder access grants no in-game officer power. Revoke a helper's signed connection and provider share separately; disconnected helpers learn revocation only after delivery.

## Minimum pilot gates and next decisions

| Gate | Required evidence before production migration | Current result |
|---|---|---|
| Owner/budget | Named operator, region, account/provider ownership, spend ceiling and recovery contact | Not selected |
| Exact artifacts | Pin tested code/dependencies; preserve stable release and backup; record startup/update behavior | Source inspected only |
| Host support | Exact OS/image, Python/dependency install, writable durable volume, reboot/reconnect behavior, admin access protection | NOT RUN |
| Provider transport | Disposable folders; least access; initial/renewed/expired auth; offline/recovery, partial/conflict/old packets, throttling and two-provider ordering | NOT RUN |
| Correctness | E07 fixtures on chosen OS plus process crashes/restarts; stable sequence/message mapping after restore; no duplicate approvals/events/posts | Local fixtures exist; host gates NOT RUN |
| End-to-end | Synthetic signed helper round trip; then authorized WoW save/import and observed guild sync; no automatic reload | NOT RUN |
| Failover rehearsal | Old writer demonstrably fenced, stopped-state backup restored, single writer and rollback verified without old-state overwrite | NOT RUN |
| Health/privacy | E09 unknowns retained, redacted operator diagnostics, agreed alerting and retention; no shared secrets | Backend candidate only |
| Soak | At least seven days including one reboot, network outage, OAuth recovery and restore exercise; measure latency by stage, not promised availability | Proposed acceptance; NOT RUN |

The evaluation document is complete as a reviewable E12 planning deliverable. Deployment remains blocked on the choices and evidence above. No hosting cost was incurred, no automatic failover was built, and no stable addon/bot/helper was changed. The next useful step is the already planned live E06/E07/E09 pilot on existing Windows/provider paths; only then decide whether recorded downtime warrants the Linux transport prototype.

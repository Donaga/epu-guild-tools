# C10 mentor and learner matching

Candidate dependency: `feat/event-reminder-controls` at `f093f8bc72eb1aa97dedad5f38a2d74032931d35` (A05 and C07). This is source for review, not a deployed feature. Live WoW/volunteer checks are NOT RUN.

Open `/epu mentors`, or choose **Mentor / learner matching** from a helper profile. Publish your own Mentor, Learner or Both declaration, a class and/or profession topic, optional preferred language, and a 15–240 minute window within the next four hours. The class in the form is a suggestion until you explicitly publish it. Existing helper roles never opt someone in. Stop sharing explicitly, or let availability expire. Reloading does not renew consent.

Suggestions require both parties' consent, complementary roles, a shared explicitly declared class or profession topic, at least one minute of overlapping availability and no conflicting stated languages. Missing language/class/profession is labelled unknown; nothing infers expertise, attendance, actual help or character capability. A different class may still match a shared profession and is disclosed. These are character-specific declarations, not account-wide identities.

**Prepare whisper** opens a manually addressed chat edit only, after rechecking both declarations, roster, expiry, private mute, guild, exact pair context and combat. It never sends a whisper or invitation. A stale button cannot contact a withdrawn or changed participant. **Hide for 24h** is private; unhide is guarded against stale buttons. Expired private hides stop filtering. Neither hides nor personal notes, helper notes, locations, connection secrets or bookmarks are advertised.

## Case-sensitive protocol and ownership

Uppercase `M` is reserved for schema 1 mentor advertisements. Lowercase `p` is the separate C11 time-poll namespace; existing uppercase `P` is unrelated. Case is preserved. Old clients ignore the unknown kind and are not falsely considered compatible. The module refuses to install if `M` is already occupied.

Active packet: `{v=1,g=guild,o=false,m=mode,b=created,s=start,e=expiry,t=revision,c=class?,p=profession?,l=language?}`. Modes are `m`, `l`, `b`. Class/profession values come from the existing guide tables; language is an explicit supported code. Withdrawal: `{v=1,g=guild,o=true,t=revision}`. Query: `{v=1,g=guild,q=true}`. Unknown fields are rejected, including a claimed owner. Packets must fit the existing single-packet 250-byte transport; oversized declarations fail explicitly.

Only a current online guild member's direct authenticated GUILD sender may advertise that sender's own declaration. Officers have no consent-authoring exception. Cross-guild/other-channel, future/old revisions, conflicting equal revisions and unsupported versions are ignored. An identical equal revision can refresh recent presence without extending its declared expiry. Latest revisions/withdrawals are retained in memory up to four hours to prevent delayed replay. No full-sync or helper/Discord directory fields are added.

## Presence, privacy and bounds

Discovery is session-only, not a durable guild directory. The current roster and a 90-second advertisement lease gate peer suggestions; missing advertisements mean unknown, not proof nobody is available. While explicitly opted in, a client queues its own unchanged declaration at most once a minute through the existing rate budget; queries/responses have separate 20-second guards. Expired consent never auto-renews. Queued packets recheck current guild/revision/consent and have a ten-second TTL.

Only the private last revision and timed hides are remembered. A reloaded client has no consent and queues a newer withdrawal of its prior revision when roster membership is available. A new explicit opt-in before delayed cleanup wins. Packet loss can leave a peer suggestion until its short lease expires. Changing guild clears the session registry and pending queues.

The registry is capped at 1,000 members, reserving a slot for the local owner when absent. Matching scans only that bounded registry, returns the best 50 suggestions, and displays ten per page using the existing widget pool. Excess advertisements are ignored; the displayed count is not a guild-wide coverage claim. The UI discloses bounded discovery.

## Validation

`tests/test_mentor_matching.py` and `tests/test_mentor_consent_ui.py` use fake addon clients/rosters and no actual game or Discord sends. They cover ownership/spoof/replay/version/guild checks, complementary consent and unknown evidence, withdrawal and reload behavior, manual contact, stale actual UI callbacks, timed private hides, expiry, 1,100 injected roster members and bounded widget reuse. Full regression results are recorded in the PR. Live UI layout, real transport pressure and current-client chat preparation remain NOT RUN. New TOC files require a full game restart when eventually packaged/deployed.

Equal-revision safety: withdrawal dominates an active declaration regardless of arrival order. Different active declarations at the same revision are excluded from matching until a newer direct owner revision arrives. Replaying either ambiguous declaration does not resolve consent by arrival order.

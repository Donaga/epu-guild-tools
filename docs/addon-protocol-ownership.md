# Addon protocol ownership

`data/addon_protocols.json` is a developer/test inventory, not a new wire schema or compatibility claim. Application kinds are case-sensitive one-byte IDs inside the existing S/P framing. Preserve uppercase/lowercase identity through dispatch.

New focused contracts reserve `v` for advisory delivery claims (schema 1), `p` for availability polls/votes (schema 1), and `M` for short-lived explicit mentor/learner consent (schema 1). These are distinct from legacy uppercase `P`. Each new handler must retain its own guild/channel/owner/shape/sequence/expiry checks; membership or a namespace entry alone grants no permission. Unknown application kinds remain ignored by old clients. Feature records do not become atomic reservations, confirmed invitations or event attendance.

Existing H has an intentional Sync.lua handler with a Casual.lua post-login wrapper that calls it; both owners are declared. The runtime fixture guard checks every loaded handler's actual source owner and requires a registered handler whenever a declared module is present. New modules must update this inventory rather than silently replace another feature's handler. It also exercises actual framed message decoding for case preservation, wrong prefixes and self-echo rejection. It does not establish live-client API/network behavior.

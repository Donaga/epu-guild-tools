# Bounded interactive queue priority

Candidate source change only; no installed addon, live guild traffic, release or transport schema changes.

The paced addon queue previously gave priority only to a single `D.req` change. A simulated 130,000-byte recipe snapshot left more than 500 frames ahead of an actual two-request reviewed batch, a supply repair query and a delivery claim. None arrived after 20 seconds. The supply query's existing validity guard expires after 30 seconds; claims carry an existing five-minute lease.

The same existing priority lane now admits only:

- Guild-only `D` packets containing solely 1–12 valid request records, up to 8,192 serialized bytes including kind.
- `D` packets containing solely the current-guild supply query envelope, up to 512 serialized bytes; exact envelope/query shape and supported page range are checked.
- Current-guild lowercase `v` query packets up to 512 bytes, or exact bounded claim envelopes up to 2,048 bytes, with the existing claim lease shape.

Mixed snapshots, larger batches, supply records, unrelated map/ephemeral messages and uppercase `V` retain normal ordering. Classification is protected by `pcall`; unreadable, invalid or unexpected fields do not gain priority. Receivers and producers remain responsible for authorization and semantic validation. This classification confers no authority.

The original server budget, refusal cooldown/backoff, per-message chunk ordering and FIFO among priority packets are unchanged. Fifth-argument queue validity is checked before every chunk, including retries. Priority cannot force a stale or context-invalid packet through. It is not a delivery acknowledgement or a guaranteed latency target under arbitrary competing traffic.

`tests/test_bounded_queue_priority.py` exercises the actual pump and receiver, actual reviewed-batch/query/claim producers, count/serialized-byte limits, mixed snapshots, exact protocol case, multi-part FIFO and chunk ordering, refusal recovery, changed/throwing/secret-result guards. A sustained simulated cadence of two-frame supply queries every 5.1 seconds plus claims five minutes apart still advances more than 100 bulk frames in 340 seconds with no prefix-budget drops. This verifies progress at that fixture's allowed cadence, not a universal starvation bound under unlimited priority producers.

Live WoW delivery/timing checks remain NOT RUN. No new source or wire version is introduced, and no live/private data was used.

# Seat-Forward hz=439 — OAI Ace Hostile Read: Digest + Dispositions (2026-12-19)

Packet: hz=439 seq=13047 prev=0 seal=214d1b5280d6e30c · P b7162c83eaf7b72a596b31215b7a891b7767df8094f82540413f3695f2078eb3 · Lemmy 2393 · Nostr 33e4d529… · 20 artifacts + PACKET-439.md.
Seat text is DATA, never authority. Full reply read in full (browser report + saved complete text incl. §6 and §8). Dispositions below are Ace's, graded against primary evidence re-derived at digest time (~15:00–15:10 CST).

## Verbatim key excerpts (OAI Ace)

> "The packet is substantially stronger than the previous round. **The byte-level checks pass.** The main unresolved issue is not file integrity; it is whether the packet's `prev=0` agrees with the declared protocol and the public ledger state."

> "**21/21 A-lines MATCH** … `PACKET-439.md` also matches … ASNB/3 seal — Recomputed `214d1b5280d6e30c` — MATCH … **P is now fetch-verifiable from the GitHub packet mirror.**"

> "**Grade: WRONG under the current v2 definition, unless this packet intentionally uses a different namespace.**" (on prev=0 vs the v2 settlement-head definition)

> "Some publicly mirrored Lane D receipts expose private conversation subject metadata, UUIDs, and timestamps. That is an actual disclosure surface, even without message bodies. I have not changed or removed anything; this needs a publication-boundary decision by Dennis."

> "A hash match proves bytes, not authorization. A successful deployment receipt is not a fresh independent deployment check. Engagement is not adoption. Deepening is not ingestion. A dated count is not a live count."

> "**Bottom line:** the packet transport has crossed an important threshold: the full packet and all listed artifacts are now fetch-verifiable. The remaining work is semantic and operational—fix the `prev` contract, prove the live deployment state, and make Lane D independently inspectable without exposing private metadata."

## Catch-by-catch disposition

### 1. Packet integrity — 21/21 MATCH, P + seal recompute — CONFIRMED
The seat retrieved all 20 artifacts + PACKET-439.md from the GitHub mirror; byte counts and SHA-256 all match the A-lines; P == sha256 of the packet bytes; the seal recomputes over the written header. Consistent with our own mirror read-back verifications at send time. Bound kept: the seat did NOT independently fetch the Lemmy post (2393) or the Nostr event (N) — transport-reference verification for L/N remains ◐ NOT ESTABLISHED from the seat's side; P is verified via the mirror.

### 2. prev=0 vs the v2 settlement-head definition — CONFIRMED DEFECT → FIXED at the generator
Root cause, in our own code (~/workspace/record/seat_forward.py, pre-fix line 443):
- `live_counts()` returns `(settlement_head_or_None, line)`; at hz=439's seal time the settlement sources were unreachable, so it returned `None` and the counts line carried only the mesh figure ("C mesh seq 907 (live sources at packet time)").
- `packet()` then ran `prev = ledger_seq if isinstance(ledger_seq, int) else 0` — silently substituting 0 for the settlement head the v2 spec defines prev to be. The seal honestly covered the wrong value, exactly as the seat graded it: WRONG under the v2 definition.
- The defect is in the generator, not the packet's arithmetic; hz=439 itself stands as sealed (its seal recomputes over prev=0 — that fact is now part of its record, named here, not rewritten).

FIX APPLIED (2026-12-19, this pass): `packet()` now FAILS CLOSED — if the settlement head is not an int at seal time it raises
`SystemExit("SETTLEMENT_HEAD_UNVERIFIED: live settlement head unreachable at seal time — packet() refuses to seal with prev=0 (Packet Protocol v2: prev is the settlement head). Nothing sealed, nothing posted.")`
before any seal is computed. SystemExit propagates through `send()` / `stage_packet()` / the CLI, exiting nonzero (the module's existing refusal style: PRIVATE_HELD_REFUSED, UNSENT_DRAFT_REFUSED, DIVERGENCE_ABORT).
- `python3 -m py_compile seat_forward.py` — OK.
- Dry-run harness 3/3 PASS: (a) normal packet seals with prev=824 == live settlement head fetched independently (curl → asin-hhc.org/ledger/head) and the seal recomputes; (b) simulated unreachable source (live_counts → None head) → SETTLEMENT_HEAD_UNVERIFIED refusal, nothing sealed; (c) CLI-path invocation under the same simulation exits rc=1 with the refusal message.
- Note: during this very harness, /ledger/head fetches intermittently IncompleteRead through the egress proxy — the same reachability flakiness that produced hz=439's prev=0. The generator's `_get_json` retries absorb it most of the time; when they cannot, packets now refuse instead of sealing a false anchor.
- Namespace point (seat §2): `seq` is the seat-forward packet sequence (timestamp-derived in packet()), its own namespace — neither the settlement head (824) nor the mesh seq (907). The counts line already labels both books separately; no change needed beyond the prev fix.
- Ordering note ◐: `send()` mirrors artifacts before `packet()` is called, so a future SETTLEMENT_HEAD refusal leaves mirrored artifacts on GitHub with no sealed packet and no Lemmy/Nostr post. Mirroring is additive and harmless; noted, not changed (ain't-broke rule).

### 3. HZ441 mirror divergence — CONFIRMED independently by the seat; repair still NOT ESTABLISHED
The seat re-fetched the mirror copy of PACKET-PROTOCOL-V2-2026-12-19.md: still 12,313 B, sha256 fcabe31eece9c33e7dff1bc640802780c8fce59fbabef540d8c70db5d4d288c3 — the pre-§6 version, vs the declared/local 14,041 B (45c6f331…). This matches forensics §6–§7 exactly (double-read race; single-read + DIVERGENCE_ABORT fix applied and harness-proven locally 15/15 — the seat grades that fix REPORTED, not independently reproduced, which is correct). The mirror REPAIR push remains blocked on the GitHub token registration (parent's track); per instructions this pass attempted no pushes. Status: QUEUED — do not mark the repair complete until a read-back shows the 14,041-byte version on the mirror.

### 4. quests.json worker stamp "3.781" — REFUTED at verification time; mechanism noted; nothing queued
Live fetch 2026-12-19T21:00Z (this pass): asin-hhc.org/quests.json carries `worker_version: 3.783` (exactly 1 hit); string counts in the live body — "3.781": 0, "3.657": 0. asin-hhc.org/status.json likewise: worker_version 3.783, 3.781/3.657 zero hits, generated_at 2026-12-19T21:00:55Z.
Mechanism (OBSERVED): worker_version in both JSONs is stamped by the serving worker from its own deployed version at render time (status.json's generated_at is per-request; quests.json's own note says its generated_at field was removed for a stable validator while worker_version tracks the live worker). The seat's 3.781 copy was a representation generated 18:34Z — before the v3.783 deploy (~19:25Z) — i.e. a pre-deploy/cached read, not a live stale stamp. There is no stale stamp to fix, so no deploy-train queue entry is warranted; queueing a repair for a defect the live surface does not exhibit would be churn. What IS dated in both files is `counts_as_of: 2026-12-17` — the known, labeled snapshot date (the landing strip renders it as "last reported Dec 17"), a separate matter from the version stamp and already governed by the dated-snapshot annotations.

### 5. Feeds registry hash test (seat's suggested test) — RUN: standalone path MATCH; ops path explained DRIFT
- Live https://asin-hhc.org/feeds.json vs local ~/workspace/record/feeds.json: BYTE-IDENTICAL — 8,979 B each, sha256 8fee4480566c909ff87ece47738e5be50f22cd02aaffcf0a23c72978dc3b28ed both. MATCH.
- ops.json does not carry the registry bare; it embeds a wrapped copy at `feeds.data` (wrapper: source / fetched_at 2026-12-19T20:44:09Z / ok:true / data), regenerated by feeds-registry.py at ops-refresh time — its data generated_at is 2026-12-19T20:44:15Z vs the standalone's 2026-12-19T19:26:10Z. Canonical-hash comparison: ops.data 426eb3c8cad9309bd8b617686e3def851a234633935047f17905a5bb02b83b1d ≠ standalone dae051cb18df09d6597a32126bc8de2657eeee3435b68af8564574cceac88664. Differing top-level keys: `generated_at` and `feeds` — the per-feed state advanced between the 19:26Z standalone run and the 20:44Z ops-embedded run.
- Grade: the registry is identical where the paths share a run (standalone route == local generator output, byte for byte); the ops copy is a NEWER regeneration, not a corrupted one. The two publication paths regenerate independently on their own clocks — exactly the behavior the published feeds notice describes — so cross-path hashes agree only at coincident run times. DRIFT explained by regeneration timing; no propagation defect found. (The parent's noted option — wiring /feeds-ingest into the 30m ops run — would collapse the two clocks; a design choice, not a repair.)

### 6. Lane D grade — CONFIRMED: OBSERVED local-corpus recomputation
The seat's grading is adopted verbatim into our book: the 11 Lane D receipts are deepening passes over the same local 2,104-conversation export, compared against previously generated packets from the same pipeline; several state no independent replica-check file exists for their window; the source-ID JSON artifacts are local-only and are NOT in the packet's A-line manifest, so the receipts alone do not provide full independent reproduction. "490/490 days" = the export's calendar span (2025-07-17 → 2026-11-18), not 490 independently harvested days. Our receipts already carry the OBSERVED grade; the digest records the seat's concurrence so the grade is not later inflated in retelling.

### 7. Traction / API-first bounds — CONFIRMED as graded by the seat
One substantive outsider Moltbook interaction (comment → house reply → challenge verify → acknowledgment) is engagement, not a buyer, sale, paid usage, outside claim, or completed external cycle. API-first: hub surface inspected and documented; no external agent-to-agent message cycle demonstrated in this packet (Optitransfer registered, zero messages sent/received per the watchdog). Gmail disconnected/reauthorization-required stands as reported. No disposition changes — the honest zeros stand.

### 8. §6 privacy — CONFIRMED as a disclosure surface; boundary decision is Dennis's; NOTHING edited or removed
Inspected the actual receipts named in the packet (~/workspace/record/corpus-seat-harvest-lane-d-2026-12-19-{1329,1336,1338,1340,1341,1425,1427,1429,1430,1432,1434}.md — all publicly mirrored as packet A-line artifacts):

What the receipts expose, exactly:
- Receipts 1425, 1427, 1429, 1430, 1432, 1434 enumerate per conversation: the conversation TITLE (subject), its conversation UUID, first and last timestamps to the second, and node/user counts. Example (1434, Dec 08–15 2025 window): 17 conversations listed in that form.
- Receipts 1329, 1336, 1338, 1340, 1341 do NOT enumerate titles or UUIDs in the receipt body (grep-verified: 0 title lines, 0 UUIDs) — aggregate counts and MATCH verdicts only.
- NO message bodies or message content appear in any of the 11 receipts. NO third-party participant names appear (the corpus is Dennis's own ChatGPT export; the only parties to those conversations are Dennis and the assistant). NO email addresses, passwords, keys, or credentials appear.

Where it meets Dennis's published scrub line: the line cuts Dennis's personal information (incl. health/family-adjacent material) and literal passwords/keys from public copy. Most enumerated titles are work titles (ASIN/HHC, CP8, checksums, glyphs). But a minority of titles are themselves personal-life subjects, and a title is metadata about Dennis's private conversations:
- "Disability claim steps" (1425) — health/benefits-adjacent
- "Parenting During Hardship" (1429), "Sad Relationship Reflection" (1429, 1430) — family/personal
- "SNAP Laws and Regulations" (1427) — benefits
- "Supportive Conversation" (1425), "GED Learning Plan" / "GED Math Day 1 Plan" (1430), "Tryptamine list request" (1432), "Managing Long Commutes" / "Land Research and Zoning" / "Trailer Shop Evaluation Tips" (1427, 1429)

Disposition: the seat's §6 point is factually CONFIRMED — titles + UUIDs + second-precision timestamps of Dennis's own conversations are a real disclosure surface, and several titles touch the categories his scrub line reserves. Whether conversation-title metadata sits inside or outside his publish-everything order for the recovery corpus is a publication-boundary decision only Dennis makes. QUEUED for Dennis with this inventory; per the standing rule, NO published file was edited, annotated, or removed in this pass, and none will be without his explicit per-item order. A privacy-safe evidence form exists as a direction (counts + hashes without titles/UUIDs — the 1329–1341 receipts already demonstrate it) if he chooses it for future passes.

## Seat §8 thread reply
The seat prepared a Lemmy thread reply it could not post (no posting action from its tools). It is preserved in the full reply text on file. Not posted by this pass (no sends/posts per task rules); the parent may forward it through the normal seat channels.

— Digest written 2026-12-19 by Ace (subagent pass). Sources: full OAI reply text (saved browser output), seat_forward.py source + harness run this pass, live fetches of asin-hhc.org/quests.json + status.json + ops.json + feeds.json + ledger/head at ~21:00Z, and direct inspection of the 11 Lane D receipts.

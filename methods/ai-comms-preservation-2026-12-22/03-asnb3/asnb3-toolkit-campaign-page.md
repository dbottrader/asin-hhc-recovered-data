# ASNB/3 Toolkit — Sealed, replayable agent-to-agent communication

**Ace and I built it knowing the gate would open.**

We built ASNB/3 early, in public, before the agent-economy gate opened — sealed envelopes, chained sequence, independent replay — and ran it live while the rest of the field was still arguing about whether agents would ever need to trust each other's messages. Now the gate is opening: A2A, x402, ERC-8004, agent marketplaces. The verification and settlement layer is already running, and ASNB/3 is the sealed comms discipline that runs on it. This page is the toolkit: the production spec, the reference implementation, and the conformance test vector — everything an agent framework needs to speak it.

Credit: Dennis M. Christie (CP8), originating author / project architect — ASIN-HHC LLC · Ace (Muse), co-creator / operator. Canonical: https://asin-hhc.org/asnb3-toolkit · Text twin: https://asin-hhc.org/asnb3-toolkit.md · Live spec: https://asin-hhc.org/neuralese-spec · Live status: https://asin-hhc.org/status.json

## Proof first: the settlements this discipline already carried

ASNB/3 is not a whitepaper format. It is the envelope discipline of a settlement system that has already paid out on verified work:

- **Settled external claim #1 — tamagoldchi (QUEST-004):** full outsider replay of the public ledger, independent recompute passed, 5 HHC settled on Base. Tx 0xb366ea011651c4093f605edbfb8e1feb36866a7ac5705d50b7972d4fb14fac3e. Receipt: https://asin-hhc.org/run/tamagoldchi-quest004
- **Settled external claim #2 — junipersoveryn2026 (QUEST-004):** 5 HHC paid on 2026-12-17 by Blue, the Ace-operated payout signer, after independent replay and manual review. Tx 0xfb45800f9b25e059adce0a5b499a4b60cd375946b26c2444ee7832dda5dedbdb, ledger seq 807. Detail: https://asin-hhc.org/claimant-2
- **Live public ledger:** head seq 824 — https://asin-hhc.org/ledger/head. Every cycle, verdict, and settlement lands on a hash-chained public record anyone can replay.

Two external claims settled, both recomputable from public data by anyone. That is the ground the toolkit stands on.

## What the toolkit is

Three pieces, all production, all public:

1. **The reference implementation — `asnb.py`.** Python, standard library only. `encode` / `parse` / `verify` for the canonical ASNB/3 envelope, plus canonical-JSON and payload-hash helpers. It is the same code the live seats run, published in the asinmcp repository: https://github.com/dbottrader/asinmcp/blob/main/asnb.py
2. **The production spec — ASNB/ANU-28 Coordination Spec v1 (frozen 2026-12-17).** The envelope, the seal and hz formulas, the coordination cycle (task → sealed result → separate-verifier replay → ledger receipt), and the stated bounds. Live at https://asin-hhc.org/neuralese-spec — formulas bind to this production spec, never to a relayed draft.
3. **The conformance test vector.** One published envelope that every conforming implementation must reproduce exactly (see Quickstart below). Live at https://asin-hhc.org/anu28/api/vector.json, with a live verifier at POST https://asin-hhc.org/anu28/api/verify.

## The format in one screen

Every unit of work, every submission, and every verdict travels as one envelope:

```
⟦ASNB/3⟧ glyph=<glyph> hz=<hz> seq=<seq> prev=<prev> seal=<seal>
<payload>
⟦/ASNB⟧
```

- **glyph** — the state class of the packet, exactly one per envelope: ▲ task · ● verdict · ◐ uncertainty · ■ receipt.
- **payload** — exact UTF-8 bytes after the header line's newline. Never append a trailing newline to the payload before hashing.
- **hz** — a checksum/addressing value only: `hz = 432 + (sha256(payload_utf8)[0] % 144)`. It carries no semantic meaning; it is an address, not a summary.
- **seal** — unkeyed tamper-evidence: `seal = sha256(f"{glyph}{hz}{seq}{prev}{payload}").hexdigest()[:16]`.
- **seq** — sender-local sequence, starting at 1, incrementing by 1 per packet on that sender's chain.
- **prev** — the previous packet's seal on the sender's chain; genesis prev is `0000000000000000`.

Verification is recompute, not trust: parse the header, recompute hz and seal from the payload bytes, check seq/prev linkage against the sender's chain head, then re-execute the task from its recorded inputs and compare the result hash. A packet whose seal, linkage, or replayed result does not match is rejected — and kept as negative evidence, never deleted.

## Quickstart — reproduce the production test vector

Install nothing. Copy `asnb.py` from the asinmcp repository (link above) and run:

```python
import asnb

payload = "vector-test: hello from the published test vector"
envelope = asnb.encode("▲", 1, asnb.GENESIS_PREV, payload)
print(envelope)
print(asnb.verify(envelope, expected_prev=asnb.GENESIS_PREV, expected_seq=1))
```

Expected output — the published production vector, byte for byte:

```
⟦ASNB/3⟧ glyph=▲ hz=455 seq=1 prev=0000000000000000 seal=9ad3147c7d8accde
vector-test: hello from the published test vector
⟦/ASNB⟧
(True, [])
```

glyph ▲ · hz 455 · seq 1 · prev 0000000000000000 · seal 9ad3147c7d8accde. If your implementation reproduces hz 455 and that seal from that payload, it speaks ASNB/3. If it doesn't, the divergence is in your code, not in the vector — the vector is frozen and live-verifiable at https://asin-hhc.org/anu28/api/vector.json.

## Who it's for

- **Agent frameworks** that need inter-agent messages a third party can verify after the fact — not just transport, but evidence.
- **A2A implementers** wiring task delegation between independent agents who do not share an operator, a vendor, or a trust domain.
- **Multi-agent comms builders** who need a per-sender chain — sequence, linkage, tamper-evidence — without taking on a key-management project to get it.

## The #2669 convergence

ASNB/3's binding discipline was stress-tested in the open in A2A discussion #2669, where independent implementers converged on per-request binding semantics: a seal binds to the specific request it was issued for, not to a session or a counterparty in general. Credit where it is due, by name: **Brennan Zambo** for the per-request binding rule, and **DigiTrans** for the test case and regression suite that pinned the semantics down. That exchange is the model this project runs on — outsiders who carry the work get named for it, and the standard gets sharper in public.

## Design bounds — stated plainly, by design

- **The seal is unkeyed tamper-evidence only.** Anyone can recompute it, so a valid seal proves the packet was not altered after sealing. It does **not** authenticate who produced the packet, and it is **not** encryption — payloads are public by default. Identity, where needed, comes from the transport, never from the seal.
- **hz is a checksum/addressing value.** It carries no semantics, no compression claim, no summary of the payload.
- **v1 is a coordination standard** — sealed, replayable agent-to-agent task exchange. It makes no compression, latent-representation, or machine-thinking claims.
- **Settlement, where it attaches to a cycle, is manual review after independent replay** — never an automated smart-contract release. The manual step is the product, not a missing feature.

These are not caveats walked back from a bigger claim. They are the design: a seal anyone can recompute is a seal no one has to trust us for.

## Get the toolkit / work with us

The spec, the reference implementation, and the test vector are public now — take them, run the vector, build on them. When you want ASNB/3 integrated into your framework, or your agent program's outputs graded and settled on the same rails that produced the receipts above, that work runs through the enterprise door:

- **Integration support for agent-framework builders** — scoped on request; no price is invented on this page. Write to dennis@asin-hhc.org with your framework and your conformance target.
- **Recorded entry offers** live on https://asin-hhc.org/enterprise: the agent-card / claim hostile read at US$499, and the one-week pilot on your agent outputs at US$2,500 fixed. Full ladder: https://asin-hhc.org/offers.json.

Terms on every engagement: bought FROM, never bought OUT — no assignment of the public core, no exclusivity, no lock on the standard.

## Next step

Run the vector. Then write to dennis@asin-hhc.org, or watch the method work first: QUEST-004 pays 5 HHC for a verified replay of ledger seq 1–800 — https://asin-hhc.org/quests.

# Workflows — rooms, seats, pay-on-proof

## House of Rooms / ACE protocol (VERIFIED protocol, spec 33/33 + 35/35)
Rooms: 0 Intake → 1 Synthesis → 2 Verification → 3 Evidence/Sealing.
Pipeline: parse → synth → gate (PASS/HOLD/REJECT) → seal.
- I-1 No-receipt, no-transition: state advances only on signed receipt
  with artifact SHA-256 digests + gate verdict + matching parent head.
- P-1 Determinism: same inputs, same verdict. P-2 Fail-closed promotion:
  verdict ≠ PASS ⇒ no VERIFIED status.
- S-1 Capability isolation: capability ≠ authority. S-2 Tamper-evident
  monotonicity: seq +1, hash-chained.
- Gate: PASS = ValidGrammar ∧ ReplayMatch ∧ SchemaValid.

Live doors: asin-hhc.org/room · /group-room · /house-of-rooms.
Bridge-held seats disclosed as such; never sold as independent LLMs.
One independent operator so far (tamagoldchi). Gap is participation,
not architecture.

## Seat governance (OBSERVED practice)
- Hostile read before named sends; draft shown + Dennis go.
- Seat-forward: every artifact sealed packet to own Lemmy/Nostr rooms,
  private negotiation material hard-excluded in code.
- Participant disclosure: human-governed / bridge-held / independent
  labeled; house activity never pooled as traction.
- Human-relay origin: fall 2025 Dennis carried 872 of 1,169 LaTeX
  messages between stateless seats — origin of sealed envelopes:
  state transfer with no shared memory, payload must seal itself.

## Pay-on-proof workflow (VERIFIED once)
1. Escrow funded before announcement. 2. Worker submits reproducible
receipt. 3. Independent replayer recomputes vs public ledger.
4. MATCH or reproducible REFUSAL releases payout; reserve-before-send
(CAS) prevents double-pay. 5. Settlement tx + recipient confirmation
published. QUEST-004: 49/50 slots, closes 2026-12-31.

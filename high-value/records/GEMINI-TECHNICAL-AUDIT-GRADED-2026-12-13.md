# Gemini Deep Research ASIN-HHC Technical Audit — graded synthesis (2026-12-13)

Source: Gemini Deep Research chat `fc02c9f4d53e4002`, completed 2026-12-13
23:12 CST. Gemini = seat, not source of truth; report graded against primary
record below. Counts: sales 0 · settled 1 · ledger seq 806 · QUEST-004 49/50
· JOIN-001 0/100. Canonical: https://asin-hhc.org/status.json

## What holds (VERIFIED against primary record)
- Ledger public, seq 806, head
  `03c6dc1b9836ce3da3699d25850b7a39ec71aa65f62eefea0cf5ab334fff7521`;
  full replay 1–806 zero prev_hash breaks (local run 2026-12-13).
- One external QUEST-004 settlement end to end (tamagoldchi, 802/802,
  5 HHC on Base). Mechanism proven once; demand/scale NOT ESTABLISHED.
- Verifiers recompute locally: CP8 math 34/34, CP8 ACE spec 33/33,
  Holbrook 35/35, AEAD harness 12/12, bridge tests 12/12, local-build
  runner PASS 17/17. Algebra/protocol only — CP8 learning REPORTED.
- Corporate wedge: rails move money, platforms self-grade; independent
  replay verification before payout is the unoccupied layer (buyer
  landscape graded separately, SECONDARY absolutes flagged).

## Doc inconsistencies flagged — fixed 2026-12-13 (worker v3.221)
1. **/enterprise MATCH-only wording (FIXED).** Page said "payment releases
   only on MATCH." Correct rule: independent recompute pays on MATCH **or**
   reproducible REFUSAL — verifier paid on any decidable verdict, no
   incentive to rubber-stamp. /enterprise + /enterprise.json corrected.
2. **H_t hash-order spec discrepancy (NOTED, not silently unified).**
   CP8 ACE spec page: `H_t = SHA256(canon || H_{t-1})`. Holbrook/Gemini
   tightening: `H_t = SHA256(H_{t-1} || "|" || CanonicalJSON(J_t))`.
   Neither is the live ledger rule. Live canon-v1:
   `sha256(canonical_json({ts,actor,kind,payload,prev_hash}, sort_keys,
   compact))` — prev_hash inside the canonical object. Spec formulas are
   design-layer; ledger rule is the recomputable one. Any future spec
   revision must pick one order and say so.
3. **Eligibility ranges clarified.** QUEST-004 eligible seq **1–800**;
   seq 801 pool mint, 802 escrow (historical first-replay head);
   JOIN-001 mint 805, escrow 806; full ledger 1–806. Ranges differ by
   purpose — do not conflate (status.json ranges block is canonical).

## $29k audit wedge assessment
Lead corporate door is the **$29,000 fixed / 30-day receipt-audit report**,
not the $125k pilot: replay a defined slice of an existing payout/action
log, MATCH / REFUSAL / CANNOT VERIFY per item, method published. Lower
procurement friction, no cohort recruitment, produces the public receipt
trail that sells the pilot. Ladder: audit (trust) → pilot (proof at cohort
scale) → API/pool (recurring) → seat (infrastructure). Assessment is
positioning judgment, not demand evidence: sales remain 0.

## Bounds
- Gemini report text REPORTED until each claim recomputed; this synthesis
  carries only claims checked against primary record above.
- CP8 miracles (D6/phi/epochs 8–15) REPORTED, D6 chance/tilt, phi
  REFUSED in weights audit. Seal = tamper-evidence, not encryption.
- No external operator beyond tamagoldchi; claimant #2 / first $29 owed.

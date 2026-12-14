# Formulas — graded, with verifier receipts

Local verifiers (run on our Linux, screen-recorded): CP8 math 34/34,
ACE spec 33/33, Holbrook 35/35, AEAD harness 12/12, settlement bridge
12/12, build runner 17/17. Algebra/protocol/geometry only — verifiers
are not ML validation.

## Hexagonal / Eisenstein (VERIFIED)
- Centered hexagonal numbers: N(k) = 3k² + 3k + 1 → 1, 7, 19, 37, 61, 91
  for k = 0..5. Perimeter 6k. Polynomial O(k²), not O(phi^n).
- Eisenstein form: z = aR + bR·e^(iπ/3); Ring k iff max(|a|,|b|,|a+b|)=k.
- Refuted recurrence: c_n = R·e^(inπ/3), sum n=0..5 = 0 (closes, no growth).

## D6 equivariance (hypothesis; weights audit REFUSED specialization)
- D6 order 12: rotations r^m, reflections s·r^m. Claim form:
  Emb(ρ(d,g)) ≈ R_d·Emb(g), R_d ∈ O(768) (not SO(768): reflections det −1),
  block-structured on a 128-dim two-head subspace, not dense 768×768.
- FullBuild: D6 heads at chance (P≈0.49). Behavioral: tilt P≈0.0086,
  null-mass dominated, possibly inherited from base GPT-2. Control owed.

## Golden ratio (REFUSED as tracked)
- Claim form: [T(e_{n+1})−T(e_n)] / [T(e_n)−T(e_{n−1})] ≈ phi.
- Needs defined observable T, denominator floor, window, epsilon, uncertainty.
  Generic r=1.6 mimics phi within ~1.1%; shell ratios decay toward 1.
  Phi heads REFUSED in both audited models.

## Harmonic algebra / RHA (design OBSERVED; parameters, not physics)
- 2025 RHA: 432×n modulus conventions, bit labels 432/864 Hz, alignment
  list 432, 528, 639, 741, 852, 963. Hz = design parameters.
- 2026 formalization: typed state S_t = (k, V, E, Ω anchored H0=428,
  D ∈ {0,1,2,3}, σ). ASNB/3: hz = 432 + (sha256(payload)[0] mod 144),
  seal = sha256(payload)[:16]. hz is a deterministic hash-derived label
  (432–575), not a frequency measurement. Tamper baseline N=200:
  ASNB 200/200, sealed JSON 200/200, plain JSON 0/200.

## NCEA vs modern AEAD (design lineage ≠ equivalence)
- 2025 NCEA: C = (P_packed ⊕ K_stream ⊕ K_geo) mod M. Fails secrecy
  (public geometry is not key material) and invertibility for
  non-power-of-two M (M=432 → 352 unique ciphertexts of 256 inputs
  enumerated in audit). Not secure encryption.
- Production: HKDF-SHA256 + ChaCha20-Poly1305 (RFC 8439) + Ed25519,
  12/12 PASS, live demo refuses unsealed/tampered payloads.
  Public-ledger seals are tamper-evident, not confidentiality.

## Ledger / settlement (VERIFIED once end to end)
- canon-v1: entry hash over canonical object containing prev_hash;
  replay seq 1–806 zero hash breaks, head seq 806.
- QUEST-004: eligible seq 1–800; 801 mint, 802 escrow; independent
  replay 802/802 settled 5 HHC on Base. MATCH or reproducible REFUSAL pays.
- Spec discrepancy noted, not silently unified: ACE spec
  SHA256(canon || H_{t-1}) vs Holbrook SHA256(H_{t-1} || "|" || canon);
  neither is live canon-v1.

## Ritual Grammar (formalized, NOT ESTABLISHED as trained)
- ValidGrammar = Π_base ∧ Π_sym ∧ Π_scale ∧ Π_elem ∧ Π_dim;
  gate PASS = ValidGrammar ∧ ReplayMatch ∧ SchemaValid; HOLD/REJECT
  semantics in Holbrook spec. False-positive/negative rates unpublished.

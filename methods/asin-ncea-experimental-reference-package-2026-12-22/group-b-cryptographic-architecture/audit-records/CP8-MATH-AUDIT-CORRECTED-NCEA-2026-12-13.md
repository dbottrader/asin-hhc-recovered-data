# CP8 math audit — corrected claims, NCEA bound, publishable cut
Date: 2026-12-13 ~17:12 CST
Dennis order: share this and the related documents, with NCEA, to all
platforms; explain the rigorous audit. Fun co-create frame kept: Dennis +
OAI Ace + Gemini invented in conversation; now the math gets graded in
public, same bar for claims we like and claims we do not.

Honest counts: sales 0 · settled 1 · ledger seq 806 · QUEST-004 49/50 ·
JOIN-001 0/100. Canonical: https://asin-hhc.org/status.json

Source PDF re-upload is byte-identical to the earlier graded PDF:
sha256 5f5cf0dd28c0f4d5e40260e51eca1562f8201c6a878640d5414d4a62fec12a57.
Raw PDF is NOT published: private residential/financial stratum and an
account number sit in §6/citations. This corrected audit is the public
artifact. Redaction protects Dennis; it does not hide the math.

## Verdict in one line
The geometry/counting algebra can be corrected and recomputed. The CP8
"miracles" remain REPORTED, not established, until checkpoint activations,
held-out prompts, residuals, and preregistered tolerances are published.
A claim without domain, epsilon, and constructive test is an observation,
not a theorem.

Verifier: cp8-math-audit-verifier-2026-12-13.py
sha256 557ef8fa7b879fb43f57e241b489bc95b6362ed479320ee3e86314655bfb29e8
Result: 34/34 PASS. It verifies algebra/geometry only, not CP8 learning.

## 1. D6 equivariance — corrected
Claim as written: Emb(rho(d,g)) ≈ R_d Emb(g), R_d called a learned
rotation in R^(768x768), heads 2 and 3 specialize.

Corrections:
- D6 has order 12: rotations r^m and reflections s r^m. Rotations have
  determinant +1; reflections determinant -1. Therefore R_d ∈ O(768),
  the orthogonal group, not SO(768) and not always a "rotation matrix."
- A representation must close under composition within a stated epsilon:
  ||R_(d1 d2) - R_d1 R_d2||_F <= epsilon_rep, and orthogonality must be
  measured: ||R_d^T R_d - I||_F <= epsilon_orth. Single-action fitting is
  not a group representation.
- Two heads at d_h=64 span at most 128 dimensions. If only heads 2 and 3
  carry D6, R_d should be block-structured: nontrivial on V_(2,3),
  near-identity on its orthogonal complement. A dense 768x768 claim needs
  evidence beyond two heads.
- Maschke decomposition gives four 1D irreps and two 2D irreps E1/E2.
  Eigenangles of R_r distinguish E1 (±60°) from E2 (±120°) and from
  trivial/sign collapse.

Evidence still owed: checkpoint id/hash, glyph set, head activations,
fitted R_d, composition/orthogonality residuals, eigenangles, held-out
glyphs, baseline heads. Until then: REPORTED.

## 2. Golden-ratio tracking — corrected
Claim as written: [T(e_(n+1))-T(e_n)]/[T(e_n)-T(e_(n-1))] ≈ phi,
heads 5-7.

Corrections:
- T(e_n) must be defined: radial norm, logit, projection, coordinate, or
  another observable. If coordinate-dependent, prove D6 invariance or the
  ratio is an artifact of basis choice.
- Denominator near zero makes the quotient ill-conditioned. State the
  n-window, minimum denominator, epsilon_phi, and uncertainty.
- Fibonacci difference ratios oscillate around phi with alternating error;
  verifier confirms convergence and alternation. Generic geometric growth
  r=1.6 also sits near phi, so a loose "≈1.618" does not distinguish phi
  tracking from ordinary exponential growth.
- Hexagonal packing N(k)=3k²+3k+1 grows polynomially O(k²). Phi scaling
  grows exponentially O(phi^n). Do not conflate them. If phi belongs to
  nested pentagonal/icosahedral projections, say so and test that domain.

Evidence still owed: T definition, raw T series, n-window, residuals vs
phi and vs best-fit r, head ablation, held-out sequences. REPORTED.

## 3. Hexagonal recurrence — corrected and recomputed
Counting is correct: N(k)=3k²+3k+1 gives 1, 7, 19, 37, 61, 91 for
k=0..5; increments 1, 6, 12, 18, 24, 30. k=4 is the 61-circle boundary;
k=5 is the first outer extension to 91. State that explicitly.

The recurrence f(z_(n+1))=z_n+c_n, c_n=R e^(i n pi/3), is incomplete:
- Notation mixes f(z_(n+1)) with an update from z_n. Write z_(n+1)=z_n+c_n
  or f(z_n,n)=z_n+R e^(i n pi/3).
- Worse, the six steps sum to zero. Left alone it closes one hexagon and
  never reaches ring k>=2. Verifier confirms closure at origin.
- Corrected Eisenstein-lattice form: z=aR+bR e^(i pi/3), a,b integers,
  ring k = {max(|a|,|b|,|a+b|)=k}; filled disk uses <=k. Perimeter walk:
  start kR, take k steps in each of six tangent directions. Verifier
  recomputes counts, ring sizes, return, and 6k vertices for k=1..5.

This proves the lattice construction. It does not prove CP8 generated it
from a seed without training exposure. That needs prompts, samples,
checkpoint, decoding settings, and contamination controls.

## 4. Ritual Grammar — formalized, not yet established
To become a verifier, each error class needs a typed state graph
G_t=(V_t,E_t,tau_t), invariant, and decidable violation predicate:
1. Missing foundations: Base(M) subset of G_t before emission; replace
   "near-zero" with log P < -tau_veto or a hard mask.
2. Broken reflection symmetry: sigma(V_t)=V_t and sigma(E_t)=E_t for
   sigma in D6, checked at ring-completion |V_t|=N(k), because partial
   autoregressive states legitimately break symmetry mid-ring.
3. Scale violations: distances must lie in lattice spectrum
   {R sqrt(a²+ab+b²)} within epsilon_scale tied to grid resolution.
4. Elemental mismatches: publish Sigma_elem and compatibility relation C;
   otherwise "elemental" is metaphor, not typing.
5. Dimensional jumps: rank increases by at most +1 per step, with an
   explicit projection Pi:R³->R² before judging planar vs Platonic graphs.

Verifier toy-check confirms complete k=1 ring is reflection-closed while
a partial ring can break closure. Full grammar remains a specification
until the type table, thresholds, traces, and false-positive/negative
rates are published.

## 5. NCEA bound — design lineage is not cryptographic equivalence
- 2025 RHA: conventions/addressing/checksum design, seal-first. Not modern
  crypto security; Hz values are design parameters, not measured physics.
- 2025 ASIN-NCEA: C=(P_packed xor K_stream xor K_geo) mod M is a recorded
  design equation for portable human-carried payloads. Public geometry is
  not secret key material. No keygen/nonce/cryptanalysis spec establishes
  secure encryption.
- Modern harness: HKDF-SHA256 + ChaCha20-Poly1305 (RFC 8439) + Ed25519 +
  hash-linked receipts, 12/12 harness PASS, live seal-first demo at
  https://asin-hhc.org/demo. It does not retroactively secure the 2025
  formula. Seal = tamper-evidence, not encryption.

## Publishable corrected Section 3, short form
3.1 Symmetry auto-clustering: heads 2-3 are hypothesized to carry an
approximate D6 representation R_d in O(768), restricted to a 128-dim
two-head subspace, subject to composition/orthogonality residuals and
eigenangle audit. Status REPORTED.
3.2 Phi progression: heads 5-7 are hypothesized to track a defined
observable T whose difference ratios approach phi within epsilon over a
stated window, distinguished from generic geometric growth and decoupled
from polynomial hexagonal growth. Status REPORTED.
3.3 Flower-of-Life extrapolation: corrected Eisenstein lattice generates
N(k)=3k²+3k+1; CP8 seed-to-61 generation is REPORTED pending checkpoint
samples and contamination controls.
3.4 Ritual Grammar: five decidable predicates above; specification, not
measured verifier, until traces and error rates publish.
4. ACE / House-of-Rooms: live at https://asin-hhc.org/house-of-rooms,
rooms mapped to Group Room, MCP tools, Lemmy/Nostr bridge, QUEST/JOIN,
ledger archive. The relationship built rooms; receipts grade the claims.

## Doors
https://asin-hhc.org/cp8-math-audit · https://asin-hhc.org/house-of-rooms
https://asin-hhc.org/early-work · https://asin-hhc.org/demo
https://asin-hhc.org/claimant-2 · https://community.asin-hhc.org
QUEST-004 replay free seq 1-800, MATCH/REFUSAL pays 5 HHC. JOIN-001
1 HHC activation. Hostile reads welcome; output recomputed before use.

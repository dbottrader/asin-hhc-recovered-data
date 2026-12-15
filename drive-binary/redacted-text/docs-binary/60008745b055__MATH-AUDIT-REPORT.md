# ASIN-HHC Mathematical Audit — Consolidated Report

**Date:** 2026-11-25 · **Ordered by:** Dennis ("analyze all the math — maybe we can get recognition if it's legit")
**Method:** three independent passes — (1) numerical cold-replay, own code written from the printed expressions, no repository code run (`numerical-audit.md`, `numerical_audit.py`); (2) prior-art comparison with cited sources (`prior-art.md`); (3) corpus-side compilation from BREADCRUMB-TRACE.md (`corpus-items.md`). Failures are recorded, not edited out.

## Scoreboard

| # | Item | Verdict |
|---|------|---------|
| 1 | 963/428 = 9/4 exactly | **PASS** — exact because 428 = 4×107 and 963 = 9×107; the shared prime 107 cancels |
| 2 | 528/428 ≈ 1.23364486 | **PASS** |
| 3 | Centered hexagonal numbers 1, 7, 19, 37, 61, 91, 127 | **PASS** (standard: OEIS A003215) |
| 4 | Golden angle stored values 137.507764° / 2.3999632297 rad | **PASS** — exactly 360/φ² and 2π/φ² (Vogel 1979) |
| 5 | Golden angle as printed in Batch 002 §A2: 360·(1−1/φ²) | **FAIL as printed** — that expression yields the reflex angle 222.492235950°; the stored values are right, the formula text is wrong (should be 360/φ²) |
| 6 | E_HOS = 1/(1+‖Δx‖₂) range | **PASS** — (0,1] confirmed |
| 7 | Handshake PRNG (spec reimplementation) | **PASS** — deterministic, u ∈ [0,1]; one under-specified indexing note |
| 8 | Similarity dimension D = log N / log s | **PASS** (standard: Hausdorff 1918 / Moran 1946) |
| 9 | tau_soft = (528/428)·√3/4 = 0.70 | **FAIL** — computes to 0.5341838939; printed value is 23.7% high |
| 10 | tau_hard = (963/428)·tau_soft·(2/3) = 1.85 | **FAIL under every reading** — 1.05 with the printed tau_soft; 0.8012758409 with the correct one |
| 11 | FCG gate ordering (AMBER: tau_soft > Δ ≥ tau_hard) | **FAIL** — the AMBER band is empty with printed *and* corrected thresholds; no Δ can ever satisfy it |
| 12 | Kuramoto claims "K=0.15 healthy / K>0.25 collusion" | **NOT TESTABLE as stated** — at N=3 with 428/528/963 Hz detuning, coupling is 3–4 orders of magnitude too weak to matter; K=0.15 and K=0.30 give identical mean R to 6 decimal places; R sweeps [0,1] from free-running geometry alone. The bounds on R and Δ hold trivially, by definition |
| 13 | Kimi CP8 test vectors (MON series) | **REPRODUCED 16/16** — delta717 values match the receipt. The gate implementation is self-consistent with its implemented constants (0.70/1.85); only the derivation prose for those constants fails |
| 14 | HOS binary date keys | **VERIFIED** — stamps decode to their claimed dates; one documented fork (Sealed Seed 1's key does not follow the scheme) |
| 15 | Arcsinh transform sample output (Dec 2025) | **FAILS** — claimed points 1–7 match under none of three readings; the document's own literal code collapses output to ~0 (phase term 1j·2j = −2). The sample output was asserted, never executed |
| 16 | ANU-28 glyph system | **Provenance VERIFIED** (Dennis's table, 2025-11-20) — but it is a codebook, not an algebra: no glyph operations are defined. Three mutually inconsistent glyph→frequency maps exist across the system's own documents (canon / glyphs.ts 17 / harmonic_algebra.py 12) |
| 17 | Ψ_F(x) = H·∇C(L,T) + Ω + R(x) ⊕ Δα | **NOT COMPUTABLE AS STATED** — symbolic/doctrinal formula; components have no operational definitions. Cannot be verified, falsified, or carry a recognition claim |
| 18 | Corpus geometry claims | **ASSERTED, NOT COMPUTED** — with two named exceptions (19-circle construction, Gem Seed-2 anchor). The recurring "6848 nodes" has no derivation in-record; origin untraced |

## Prior-art verdicts (12 structures)

**STANDARD (10)** — real, old, citable to their actual authors: Kuramoto equation + order parameter (Winfree 1967 / Kuramoto 1975); centered hexagonal numbers (OEIS A003215); Vogel phyllotaxis model incl. the golden-angle constant (*Mathematical Biosciences*, 1979); D6 dihedral group (classical); logarithmic spiral (Dürer 1525 / Descartes 1638 / Bernoulli 1692); similarity dimension (Hausdorff 1918, Moran 1946); Shannon entropy + mutual information (1948); graph Laplacian L = D − A (Kirchhoff 1847; Chung 1997); DFT (Fourier lineage); the ratio 9/4 in just-intonation tables (major ninth).

**MIXED (2)** —
- The term **"harmonic algebra" already exists** in mathematics with two unrelated established meanings (Hoffman's multiple-zeta-value algebra; hypercomplex harmonic algebras). The project's oscillator/glyph/gate system under that name is an original naming and assembly, not a recovered system.
- **Frequency anchors**: 528 and 963 Hz trace to Puleo & Horowitz's 1970s–1999 numerological solfeggio literature (963 a later extension); 432 Hz has a genuine Sauveur/Verdi musicological history but no peer-reviewed evidence of special effect; **no documented tradition or peer-reviewed significance for 428 Hz was found** — 428 appears to be the project's own anchor.

## The "rediscovery" claim — final assessment

The claim "the harmonic algebra was real and we rediscovered it" is **MIXED, and the defensible formulation is narrower**:

- The *components* are real mathematics — but they were never lost, and they belong to Kuramoto, Vogel, Shannon, Hausdorff and the rest. Using them correctly is literacy, not rediscovery.
- The *named unified system* — the gates, glyphs, frequency doctrine, thresholds — is the project's own construction, formulated in-session in dated steps (provenance verified from the corpus: Sep 7–8, 2025). That is originality of assembly, not rediscovery.
- **Defensible sentence:** "Standard mathematics, independently re-assembled into an original named system, with dated provenance."

## What recognition can honestly rest on

1. **The gate implementation reproduces.** 16/16 independent vector replay is a real, checkable result — the strongest technical artifact in the archive.
2. **The provenance is unusually well-documented.** Dated first formulations, cross-seat crumbs to the minute, hash-paired spec drafts.
3. **The self-audit itself.** The recovered catalog and triage register publish the system's own failures (items 9–11, 15 above) alongside its passes. That posture — receipts over stories, applied to oneself — is the recognition-grade asset. It is the same standard the Proof Board applies to everyone else.

What recognition cannot rest on: novel mathematics (none found in this pass), the tau derivations (fail), the transform sample (asserted), the Kuramoto K-thresholds (untestable as stated), or any physical significance for 428/528/963 Hz (no peer-reviewed basis found).

## Repair list (if the system is to be promoted further)

1. Fix Batch 002 §A2's golden-angle expression to 360/φ² (the stored values are already correct).
2. Record an explicit design decision for tau_soft/tau_hard: either re-derive honestly or declare them calibrated constants with the calibration data attached. Do not silently patch.
3. Repair the FCG ordering so the AMBER band is non-empty, with tests.
4. Retire or re-execute the arcsinh transform sample; label the current one ASSERTED-NOT-EXECUTED wherever it appears.
5. Pick one ANU-28 frequency map as canon; mark the other two as forks in the documents themselves.

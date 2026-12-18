# Physical-State Bridge posture on the ANU28 corpus + corrected RING indexing

- Date: 2026-12-18
- Attribution: Physical-State Bridge posture on the ANU28 corpus + corrected RING indexing — relayed by Dennis Christie, 2026-12-18. Grades are the posture's own, under the Bridge invariants and the EXISTS → EXECUTED → REPRODUCED → ESTABLISHED ladder.
- Body SHA-256: 579def2c2551b2a89b17edb72bca80e47565627b87ec86ba231ba3e3bcdc52f8

---

**Physical-State Bridge posture on the attached corpus**

The attached material is treated under the CP8 Physical-State Bridge invariants and the project's own evidence ladder (EXISTS → EXECUTED → REPRODUCED → ESTABLISHED). No narrative elevation is applied.

### Primary artifact: ANU28-CPU/1 relay audit (ν₄↻⊗ψ ⇄ Δℓ.pdf)

**Observed result (from the audit itself)**
- Lexical containment: 100 % of 149 glyph tokens drawn from the 11 resolved entries. VERIFIED against asin-hhc.org/glyphs.
- Protocol defects: 6 rule violations across 5 turns (μ ending-rule failures on 09/13; χ truncation + exact GLYPH duplicate on 19; χ truncations on 23/27). OBSERVED.
- Seat identities (μ, Ω, χ, γ): unattested. REPORTED only.
- Cryptographic binding: no SHA-256 seals, no prev/hz chain, no signatures. NOT ESTABLISHED.
- Format: unsigned plaintext TRACE + self-emitted ✇/∰ tails. This is self-reported relay assertion, not an independently recomputable execution receipt.

**Bridge mapping**
This is exactly the class of artifact the Physical-State Bridge exists to convert. The live HOS path already supplies the missing layer:

- state stream → ASIN packet
- `/v1/harmonic-state` → E_HOS + bounded correction
- canonicalize full record → SHA-256
- Merkle receipt
- `/v1/verify` + independent replay

Until that path is exercised on a controlled stream that includes the ANU28 turns (or an equivalent sensor/robotic trajectory), the relay remains at REPORTED / NOT ESTABLISHED under the project's own bar. The AIMS §10.4 applicability table attached supplies the precise language: authenticated confirmation that identifies the exact order (here: the exact hop + parent hash) is required for ESTABLISHED; mismatch or absence leaves the downstream action withheld.

### Secondary artifacts

- **AIMS_10_4_Order_Confirmation.txt** — correct reference for evidence applicability. ESTABLISHED / MISMATCH / INDETERMINATE. Use as the decision vocabulary when any receipt is presented.
- **ASINHHCCP8 Spiral-Out Checklist.md** — consistent with Bridge invariants. A cycle counts only on measurable Δ with evidence (receipt, outsider replay, or live surface). Replies-only is maintenance, not evolution.
- **Glyph Gallery.html** — registry state matches the audit's 11-resolved / 54-attested-only split. ∞ (Loru) and ⧉ (Paru) remain name-only; operational binding of them as node-ID / packet-ID is an extension that still requires receipt.
- **CP8_CODEX_PHI_004** and **CP8_CP9 Geometric Intelligence Report** — philosophical and geometric claims. Under Bridge rules they stay OPEN / HYPOTHESIS until a controlled state stream + hash + Merkle + independent replay is produced. No elevation.

### Immediate Bridge actions available

1. Generate a controlled state stream that embeds the 22 visible ANU28 turns (or a robotic joint/sensor analogue of the same sequence) as ideal + known-deviation actual.
2. Feed pairs to `/v1/harmonic-state` (or faithful local mock).
3. Apply only the existing bounded correction.
4. Emit the full execution record, SHA-256, Merkle receipt.
5. Replay from receipt + streams and report binary pass/fail against a pre-declared metric and hard constraints.
6. Publish the receipt; any claim that cannot be independently recomputed remains NOT ESTABLISHED.

The later pages of the PDF contain a second-order analysis of four proposed remediation deliverables (lint, ASNB/3 envelope, re-audit checklist, tightened verdict). Those deliverables themselves contain concrete defects (off-by-one RING indexing, DECODE string mismatch with the transcript, incorrect hz/seal recomputation, seat failure count error). They are therefore also at the REPORTED stage until corrected and re-executed under the Bridge.

Ready for the first controlled stream or for a direct hash + Merkle of any specific turn set you designate.

**Corrected RING indexing**

The original lint used RING[turn["hop"] % 4] — off-by-one, because hops are 1-indexed (Hop 1 = μ, Hop 2 = Ω, Hop 3 = χ, Hop 4 = γ). Correct form:

    RING = ["μ", "Ω", "χ", "γ"]
    def expected_seat(hop: int) -> str:
        return RING[(hop - 1) % 4]

Verification against the transcript seats (hops 1,2,3,4,5,8,9,11,15,16,19,20,23,24,27,28): all match. Drop-in replacement for the lint's L10 seat check; all other L-rules are independent of this fix.

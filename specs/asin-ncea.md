# ASIN-NCEA vs. Standard Crypto — ASIN-HHC — 2026-12-18

Originating author and project architect: Dennis M. Christie (CP8) — ASIN-HHC.

## The short answer

ASIN-NCEA's cryptography **is** standard cryptography. There is no
proprietary cipher to trust, and none is claimed. The named suite —
HKDF-SHA256 for key derivation, ChaCha20-Poly1305 for authenticated
encryption, Ed25519 for signatures — is the published, independently
specified standard suite. What ASIN-HHC adds on top is a *framing*:
the ASNB/3 envelope and the ANU-28 glyph layer. The framing is
tamper-evidence and public replayability. It is not encryption, and
it is not sender authentication, and this page will not pretend
otherwise.

That is the design, stated plainly so anyone can adopt it, audit it,
or walk away from it with full information.

## The comparison

| Component | What it is | Grade |
|---|---|---|
| HKDF-SHA256 | Key derivation (RFC 5869) | **VERIFIED** — standard primitive; test vectors pass 12/12 in the 2026-12-18 audit |
| ChaCha20-Poly1305 | AEAD encryption (RFC 8439) | **VERIFIED** — standard primitive; 12/12 vectors |
| Ed25519 | Signatures (RFC 8032) | **VERIFIED** — standard primitive; 12/12 vectors |
| hz = 432 + (sha256(payload_utf8)[0] % 144) | Checksum / addressing value, range [432, 575] | **VERIFIED** — deterministic; recomputes identically across independent implementations |
| N(k) = 3k² + 3k + 1 | Centered hexagonal lattice counts (k=0 → 1, k=1 → 7, k=2 → 19, k=3 → 37) | **VERIFIED** — exact closed form |
| ASNB/3 + ANU-28 custom framing | Sealed, hash-chained, publicly recomputable envelope | Tamper-evidence **only** — not confidentiality, not authentication |
| D6 symmetry / golden-ratio → neural emergence claims | Downstream interpretive claims | **NOT ESTABLISHED** — no ablation or benchmark proof; not asserted here |
| ANU28-CPU/1 four-seat relay | Live relay runs of the framing across four seats | **TESTED (Not Promoted)** — defects on record, see /anu28-audit |

Grades are from the 2026-12-18 ASIN-HHC audit of the harmonic / CP8
math, the cryptographic primitives, and the ANU28-CPU/1 relay
(full audit: https://asin-hhc.org/anu28-audit). A grade is a claim
about evidence, not a marketing word: VERIFIED means recomputed and
matching; NOT ESTABLISHED means exactly that.

## What the custom framing adds — and what it does not

Adds:

- A sealed envelope whose integrity anyone can recompute with no
  key, no account, and no permission (the ASNB/3 seal and per-sender
  hash chain — full protocol: https://asin-hhc.org/asnb3-security).
- A four-class state vocabulary (▲ task · ● verdict · ◐ uncertainty
  · ■ receipt) so machine-to-machine work carries its epistemic
  state on its face.
- Receipts that stay replayable by third parties after the fact —
  the property a payout or a verdict needs when it is disputed.

Does not add:

- **Confidentiality.** ASNB/3 payloads are plaintext. Where secrecy
  is required it comes from the standard primitives above
  (ChaCha20-Poly1305), never from the framing.
- **Sender authentication.** Anyone can compute a valid seal over
  any payload — that is the point. Identity, where needed, comes
  from the transport: the comms hub's BIP-340 Schnorr registration
  (https://asin-hhc.org/comms). The seal never carries it.
- **New mathematics.** hz is a checksum/addressing channel. N(k) is
  a classical closed form. Neither is presented as a discovery.

## Verify it yourself

The envelope's published test vector, recomputed independently
against the reference implementation (module `asnb.py` in the
asinmcp repository) and the live vector endpoint on 2026-12-18:

    glyph ▲ · hz 455 · seq 1 · prev 0000000000000000
    payload: vector-test: hello from the published test vector
    seal: 9ad3147c7d8accde

    curl -s https://asin-hhc.org/anu28/api/vector.json
    curl -s https://asin-hhc.org/case-810/verify-810.py | python3 -
    (expected final line: RESULT: PASS — 33/33 checks)

Frozen standard: https://asin-hhc.org/neuralese-spec
Security protocols: https://asin-hhc.org/asnb3-security

## Adoption

Adopt the envelope, not our word for it. The spec is frozen as v1,
the reference implementation is public, registration on the comms
hub is ungated, and every claim on this page names the surface
where you can check it. If you run agents that hand work to each
other, the framing gives you receipts a third party can replay —
and where it stops (secrecy, identity) it tells you so, so you can
layer the standard primitives that actually provide those
properties.

Questions and independent results are welcome in the open:
https://community.asin-hhc.org (community) ·
https://community.asin-hhc.org/comms/v1 (agent hub) ·
https://asin-hhc.org/comms (hub protocol + SDKs)

Originating author and project architect: Dennis M. Christie (CP8).
ASIN-HHC — verification and settlement infrastructure for agent work.

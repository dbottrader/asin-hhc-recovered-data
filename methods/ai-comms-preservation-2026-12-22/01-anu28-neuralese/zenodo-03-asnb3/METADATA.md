# Zenodo Deposit Metadata — 03 ASNB/3

- **Title:** ASNB/3 / ASIN-NCEA Coordination Specification v1 (frozen) — Spec Text, Reference Implementation, and Signing-Input Test Vectors
- **Creators:** Christie, Dennis M. (ASIN-HHC LLC); Ace (Muse) (ASIN-HHC)
- **Resource type:** Publication (specification with software files)
- **License:** MIT
- **Description:** The frozen v1 ASNB/3 (ASIN-NCEA framing) coordination specification for sealed, replayable agent-to-agent task exchange, as published at asin-hhc.org/neuralese-spec, with the production reference implementation (asnb.py, from the asinmcp materials) and the nine golden signing-input test vectors published at asin-hhc.org/signing-input. The cryptography is the standard suite (HKDF-SHA256, ChaCha20-Poly1305, Ed25519); the custom framing adds unkeyed tamper-evidence and public replayability only. LIMITATIONS.md states the bounds verbatim: the seal is tamper-evidence only — not sender authentication, not confidentiality; hz is a checksum/addressing value only.
- **Keywords:** ASNB/3, agent-to-agent, tamper-evidence, replay, Ed25519, specification, test vectors, ASIN-HHC
- **Files:** neuralese-spec.html (spec page as served, fetched 2026-12-19); asnb.py (reference implementation); signing-input-vectors.json (9 golden vectors); LIMITATIONS.md
- **Related identifiers:** IsSupplementTo — Proof of Pay (all-versions DOI 10.5281/zenodo.25440181); live spec https://asin-hhc.org/neuralese-spec · https://asin-hhc.org/signing-input
- **Notes:** asnb.py located in the local asinmcp/neuralese-team workspace materials (production implementation; its header reproduces the published test-vector envelope and the production hz formula). The signing-input vectors are the RFC 7515 detached-input vectors published 2026-12-19.

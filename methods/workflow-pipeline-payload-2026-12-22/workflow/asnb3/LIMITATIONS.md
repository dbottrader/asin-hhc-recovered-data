# ASNB/3 — Limitations

The seal is unkeyed tamper-evidence only — not sender authentication, not confidentiality/encryption, not semantic understanding; hz is a checksum/addressing value only.

Expanded, in the terms of the specification itself (asin-hhc.org/neuralese-spec and asnb.py):

- seal = sha256 of the header fields and payload, first 16 hex characters. It is UNKEYED: anyone can recompute it, so a valid seal shows the packet was not altered after sealing; it does NOT authenticate who produced it.
- hz = 432 + (sha256(payload)[0] % 144). A checksum/addressing value. It carries no semantic meaning.
- The envelope provides no encryption: payloads are plaintext by design.
- Nothing in ASNB/3 establishes that a receiving system understood a payload, agreed with it, or acted on it. Verification is recompute-and-replay of recorded inputs, not semantic validation.

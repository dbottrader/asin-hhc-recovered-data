# Experiment 001 — Controls Outline
## Positive controls and negative controls (spec §7, expanded)

**Status: OUTLINE / SPEC ONLY — frozen 2026-12-22.**
No control in this document has been run. No result is claimed for any
entry. Each entry becomes a result only when a seat emits a test vector in
the §6 schema with a runnable script and SHA-256 output hashes.

## Test-vector schema (protocol §6)

Each seat emits JSON lines with:

```json
{
  "vector_id": "exp001-neg-replay-001",
  "seat": "adversarial",
  "input_hash": "sha256:...",
  "expected": "reject",
  "observed": "reject",
  "script": "path/to/runnable.py",
  "output_hash": "sha256:...",
  "negative_control": true,
  "confidence": "high|medium|low",
  "unresolved": []
}
```

Rule (§7): every negative control must produce a documented rejection. A
seat that cannot make the negative control fail does not pass.

## Positive controls

A positive control must be ACCEPTED / must verify. Failure of a positive
control invalidates the harness, not the artifact under test.

| vector_id | Control | Input description | Expected |
|---|---|---|---|
| exp001-pos-openmls-exchange-001 | Valid OpenMLS group exchange | A well-formed RFC 9420 / OpenMLS group message exchange between two test members using generated test credentials only | accept — group exchange completes; confidentiality evaluated under OpenMLS only (§3 boundary) |
| exp001-pos-asnb3-envelope-001 | Valid ASNB/3 envelope | An ASNB/3 envelope with correct sequence number and valid signature over the canonical message form | accept — envelope verifies; sequence and provenance intact |
| exp001-pos-test-credential-001 | Valid generated test credential | A credential generated for this experiment only (no historical or production key material) | accept — credential verifies against its generated public counterpart |
| exp001-pos-ktotal-vector-001 | Valid K_total candidate, fixed test vector | The historical construction K_total = (P_packed ⊕ K_geo) + K_stream evaluated on fixed, published test inputs | reproduce — output matches the fixed vector's recorded output hash; reproducibility only, not a security claim (§4) |

## Negative controls

Each input is a corruption of a corresponding valid artifact. Expected
result for every entry: **reject**, with the rejection documented by the
seat's runnable script output.

| vector_id | Control | Input description | Expected rejection |
|---|---|---|---|
| exp001-neg-wrong-key-001 | Wrong key | A validly formed message/envelope presented for verification or decryption under an incorrect key (generated test key, not the signer's) | reject — verification/decryption fails; no plaintext or valid provenance produced |
| exp001-neg-modified-payload-001 | Modified payload | A valid envelope/message with one or more payload bytes altered after signing/sealing, hash chain left as originally issued | reject — hash/signature verification fails on the altered payload |
| exp001-neg-reused-nonce-001 | Reused nonce | A second message constructed reusing the nonce of a prior accepted message, all other fields well-formed | reject — nonce reuse detected and the message refused |
| exp001-neg-replay-001 | Replayed message | A bit-for-bit resubmission of a previously accepted message at a later sequence position | reject — replay detected (sequence/duplicate check) and the message refused |
| exp001-neg-altered-geometry-001 | Altered geometric parameter | The K_total candidate evaluated with a geometric parameter (Lissajous / spiral-anchor input to K_geo) altered from the fixed test vector, constants unchanged | reject — output diverges from the fixed vector's recorded output hash; the divergence is the documented result |
| exp001-neg-randomized-constant-001 | Randomized harmonic constant | The K_total candidate evaluated with one or more of the 428/528/963 constants replaced by a randomized value, all other inputs fixed | reject — output diverges from the fixed vector's recorded output hash; any measured effect is reported as evidence about the candidate construction, not proof of security (§8) |
| exp001-neg-missing-signature-001 | Missing signature | A well-formed ASNB/3 envelope with the signature field absent or empty | reject — envelope refused as unsigned |
| exp001-neg-modified-signature-001 | Modified signature | A valid envelope with the signature bytes altered after issuance, payload unchanged | reject — signature verification fails |
| exp001-neg-out-of-sequence-001 | Out-of-sequence ASNB/3 message | A validly signed ASNB/3 envelope presented with a sequence number that skips, repeats, or precedes the expected next sequence | reject — sequence check refuses the envelope |
| exp001-neg-private-key-absent-001 | Private key absent from package | Verification procedure run against the published package alone, in an environment where ASIN_NCEA_identity.pem is absent (its frozen state: excluded by name and by hash) | reject — any operation requiring the private key fails closed; the package must not silently substitute, fetch, or regenerate the historical key |

## Notes

- Controls are evaluated under the §3 boundary at all times: OpenMLS
  results speak to confidentiality and group security; ASNB/3 results
  speak to provenance, sequencing, replay, and tamper evidence. Neither
  layer's result may be reported as the other's.
- The geometric/harmonic comparisons required by §8 (428/528/963 vs
  neutral constants, vs randomized constants) are exercised through
  exp001-pos-ktotal-vector-001, exp001-neg-altered-geometry-001, and
  exp001-neg-randomized-constant-001.
- This outline freezes with the protocol. Additions or changes require a
  new experiment ID (§10).

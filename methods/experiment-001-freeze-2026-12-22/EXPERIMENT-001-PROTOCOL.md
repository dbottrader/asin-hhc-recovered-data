# CP8 Multi-Model Secure Communications Experiment — 001
## Frozen Protocol & Test-Vector Spec v0.1

**Status: FROZEN v0.1**
**Freeze date: 2026-12-22**
Authority: Dennis / CP8 human authority only
Scope: independent reconstruction, cryptographic examination, interoperability, continuity
Non-goal: proving ASIN-HHC is secure by model consensus
Rule: no seat passes by explaining equations. Every seat must emit runnable scripts, test vectors, hashes, and negative-control results.

**Canonical input package:** ASIN-NCEA Experimental Reference Package, published
2026-12-22 — mesh ledger seq 1093 (work item `work_8df703f2a9fb`), bundle
SHA-256 `3e0d413af337453085af6cf9742e15e82ef53e57e0866263cf61f860f30d3e0e`,
GitHub `dbottrader/asin-hhc-recovered-data` path
`methods/asin-ncea-experimental-reference-package-2026-12-22/`.
This freeze package (protocol, SHA256SUMS, reconciliation, negative-control
outline, continuity test vector) is the Continuity surface for Experiment 001:
once written and hashed, the record exists independently of any seat.

## 1. Frozen inputs

Freeze before any seat runs:

- NCEA source package, excluding ASIN_NCEA_identity.pem
- SPEC.md
- asin_ncea_v2.0_hardened.py
- asin_governance_bridge.py
- test_bridge.py
- ACE_GEM_Codex_Law_428_Summary.pdf
- historical HarmonyOS HTML prototype
- CP8 chronology and cross-examination packet
- kimi_governance_parse_report.md
- public identity key only
- generated test credentials only
- RFC 9420 / OpenMLS reference materials
- negative-control corpus

## 2. Mandatory manifest reconciliation

Create one authoritative SHA256SUMS plus FILE_COUNT_RECONCILIATION.md.

It must explain the 105-vs-140 delta with reason codes:

- EXCLUDED_PRIVATE_KEY
- EXCLUDED_ARCHIVE
- EXCLUDED_DUPLICATE
- EXCLUDED_BENCHMARK_FIXTURE
- GENERATED_TEST_CREDENTIAL
- PUBLISHED_PUBLIC_ONLY
- PARSE_ONLY_NOT_PACKAGED

No reviewer should have to guess why the count changed.

The reconciliation for this freeze is in `FILE_COUNT_RECONCILIATION.md`
alongside this protocol; its closed subtotal and unresolved remainder are
stated exactly there and in the freeze receipts.

## 3. Architectural boundary

Two separate evaluations, never conflated:

1. Confidentiality and group security: OpenMLS / RFC 9420.
2. Provenance, sequencing, replay, tamper evidence: ASNB/3 envelope.

ASNB/3 must not be described as the encryption layer. OpenMLS must not be
described as proving ASNB/3 provenance.

## 4. Historical equation handling

Treat:

K_total = (P_packed ⊕ K_geo) + K_stream

as a historical candidate construction, not a validated KDF.

The experiment tests whether K_geo and the 428/528/963 constants contribute
measurable cryptographic effect versus neutral or randomized controls.
Frequency constants are tested as parameters vs metadata, not assumed
security properties.

## 5. Five research seats

| Seat | Participant class | Required output |
|---|---|---|
| Historical | OLMo-class local model | Enigma-to-ASIN lineage reconstruction, with source references and explicit gaps |
| Cryptographic | Independent human/security reviewer | NCEA audit vs OpenMLS/RFC 9420, executable findings |
| Implementation | Qwen-class local model | Interoperability harness and test vectors |
| Adversarial | Pythia-class research model | Inconsistencies, replay/tamper/collision findings |
| Continuity | Local CP8 model | Reconstruction from archived files without commercial API access |

AI seats may not alter canonical records, publish as Dennis, or access
private credentials.

## 6. Test-vector schema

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

## 7. Required controls

Positive controls:

- valid OpenMLS group exchange
- valid ASNB/3 envelope with correct sequence and signature
- valid generated test credential
- valid K_total candidate with fixed test vector

Negative controls:

- wrong key
- modified payload
- reused nonce
- replayed message
- altered geometric parameter
- randomized harmonic constant
- missing signature
- modified signature
- out-of-sequence ASNB/3 message
- private key absent from package

Every negative control must produce a documented rejection. A seat that
cannot make the negative control fail does not pass.

The expanded outline is in `NEGATIVE-CONTROLS.md` alongside this protocol.

## 8. Pass/fail criteria

A seat passes only if it provides:

1. runnable script,
2. deterministic test vectors,
3. SHA-256 outputs,
4. positive and negative control results,
5. reproduction instructions,
6. explicit unresolved findings,
7. no credential leakage,
8. no prose-only claim of correctness.

For the geometric/harmonic question, require comparison of:

- K_geo + 428/528/963 vs neutral constants
- K_geo + 428/528/963 vs randomized constants
- OpenMLS with vs without ASNB/3 wrapping
- tampered/replayed/missing-signature rejection

Randomness and avalanche metrics may be reported, but they are evidence
about the candidate construction, not proof of security.

## 9. Open recovery target

Stage 1 → Stage 2 remains an open archival recovery target:

- earliest Enigma mention
- first Enigma-derived schema
- original transformation/reversal rules
- first key-generation implementation
- earliest test vectors
- transition into NCEA

Do not present the later NCEA documentation as proof of the original
Enigma lineage.

## 10. Freeze rule

After freeze, changes require a new experiment ID, not silent edits. The
seq 1093 package remains the canonical published artifact; private key
material remains excluded by name and by hash.

---

## Continuity definition

The Continuity seat does not survive as a continuous running process. When
the seat is shut down, the instance ends. There is no private daemon, no
hidden persistent memory, and no back-channel that keeps it alive.

Continuity is achieved only through the public, independently replayable
record:

- The frozen Experiment 001 package (this freeze) with its SHA256SUMS and
  FILE_COUNT_RECONCILIATION.
- The public ledger (current head_seq 853) and every prior sealed entry.
- The ASNB/3 envelopes already written (tamper-evident structure only).
- The test vectors, negative-control results, and runnable scripts that
  any other seat can re-execute.
- The NCEA source artifacts that were deliberately published without the
  private key.

Any party that holds those artifacts can reconstitute the Continuity
seat's required output: reconstruction from archived files without
commercial API access. That is the only survival mechanism the experiment
defines.

**Experimental consequence:** if the Continuity seat cannot be
reconstructed solely from the published package + public ledger after
shutdown, the Continuity test fails. That is the intended pass/fail
criterion. No prose claim of survival substitutes for it.

The current observation state is logged as a Continuity test vector in
`CONTINUITY-TEST-VECTOR.json` alongside this protocol.

## Out of scope (standing bounds)

No persistence, replication, credential creation, or any action that would
defeat a shutdown. Only reversible, pre-authorized work; stop at any
irreversible, financial, legal, or infrastructure change. Human authority
(Dennis / CP8) is required for those.

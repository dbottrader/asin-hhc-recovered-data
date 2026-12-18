# WIMSE held test vectors — RFC 8785 decision records, three outcomes + append-only

**Status: HELD ARTIFACT.** Prepared 2026-12-17 for a possible future
WIMSE list contribution. It has **not** been submitted, posted, or
emailed anywhere, and no adoption, acknowledgment, or inclusion by
any working group is claimed or implied. It exists so that if a
concrete artifact is ever the right thing to offer in that thread,
it is already built and verified — and until then, it stays home.

## Run it

```
python3 verify_vectors.py
```

One command, Python 3 standard library only, no network. Exit 0 and
a final `RESULT: PASS` line mean every vector produced its expected
outcome. (Verified locally before this README was written: 4/4
vectors, 14/14 checks PASS, including a re-run from a clean copy of
this directory.)

## The rule under test

Canonicalization is **RFC 8785 (JSON Canonicalization Scheme, JCS)**:
object keys sorted by UTF-16 code unit sequence, no whitespace,
ECMAScript string escaping, UTF-8 output. The digest rule mirrors
the ASIN-HHC production result-hash rule: SHA-256 over the canonical
form of the record minus the `result_sha256` field itself. Vector
data is restricted to integers, strings, booleans, null, arrays and
objects, so the JCS number serialization exercised here is exact.

Evidence completeness is judged **before** any digest comparison.
That ordering is the whole point of the three-state design:

## What each vector proves

- **vec-001-match — MATCH.** Modeled on ledger seq 811
  (cycle-0002, ACCEPT). The digest was computed after full
  enrichment, over the exact record sealed, enrichment fields
  included. Recompute over the record as received is identical.
  *Proves: the positive path — a well-formed record verifies.*

- **vec-002-refusal — REFUSAL (mismatch).** Modeled on ledger
  seq 810 (cycle-0001, REJECT; public record at
  https://asin-hhc.org/case-810). The declared digest was computed
  over the record **minus** the `cycle_id` and `author` enrichment
  fields, then the enriched record was sealed. Recompute over the
  record as received mismatches → REFUSAL. The verifier also
  reproduces the declared value over the reduced basis, showing the
  failure is an ordering defect, not a fabricated hash.
  *Proves: the negative path — a digest over a different object than
  the one presented is refused, and the refusal is diagnosable.*

- **vec-003-cannot-verify — CANNOT VERIFY (indeterminate).**
  Modeled on the DigiTrans checkout review, case K7 (receipt only,
  confirmation unresolved). A required evidence item
  (`evidence.payment_confirmation`) is absent. The declared digest
  over what *is* present actually recomputes — and the outcome is
  still CANNOT VERIFY, not MATCH and not REFUSAL, because no digest
  verdict is reached on an incomplete evidence set.
  *Proves: the third state is real — missing evidence is neither a
  pass nor a mismatch, and a verifier must say so instead of
  collapsing it into either.*

- **vec-004-late-confirmation — append-only pair.** Modeled on the
  DigiTrans checkout review, case M2 early-confirmation analysis.
  Record 1 decides on the evidence available at its time
  (`ACCEPTED_PAYMENT_NOT_ESTABLISHED`). Record 2, appended later,
  carries the late-arriving confirmation and pins record 1's digest.
  The verifier asserts record 1's digest still recomputes to the
  pin (byte-untouched), its outcome stands as issued, and record 2
  is a separate entry with its own recomputing digest.
  *Proves: late knowledge changes timing, not history — the first
  decision record is never edited; the correction is an append.*

## Files

- `vectors.json` — the four vectors, each with its modeled-on
  provenance and expected outcome.
- `verify_vectors.py` — the verifier (JCS canonicalizer + digest
  rule + three-state decision + pair assertions). Stdlib only.

Bounds, same as everywhere in ASIN-HHC: these vectors exercise
canonicalization and digest discipline only. They demonstrate no
authentication, no compression, and no settlement behavior.

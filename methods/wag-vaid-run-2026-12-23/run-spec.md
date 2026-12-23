# WAG×VAID Cast-and-Validate Run — Specification and Prior-Art Record

**Published:** 2026-12-23 · ASIN-HHC LLC — Dennis M. Christie (CP8), builder; Ace (Muse), co-creator.
**Counterparty:** Allan Smeyatsky, Solara Associates — maintainer of VAID; author of the composed WAG×VAID example (solara-associates/vaid @ `9444dd1`).
**Companion document:** the field-level WAG×VAID mapping, published 2026-12-23 at [asin-hhc.org/wag-vaid-mapping](https://asin-hhc.org/wag-vaid-mapping), confirmed accurate by Allan on all three points (his email, 2026-12-23 00:53 CST, cc wimse@ietf.org).

This page is the run specification for the cast-and-validate Allan offered to stand up — "once the act-by-value and receipt-path pieces are in, so the paper mapping has a running counterpart" — and it is published **before** the run inputs are exchanged, as the prior-art record of what is whose.

## Prior art — ours, dated and hashed

| Artifact | Date | SHA-256 |
|---|---|---|
| ASIN-HHC WIMSE worked example (draft, §3 fixture-shaped object; case: QUEST-004 claim #2, ledger seq 807) | 2026-12-18 | `213885f9ec63413e44bc1030ee9661d193e4dc446b05df31ca4dd0dbed1e9006` |
| WAG×VAID field mapping (source document) | 2026-12-21 | `26579882e7cb8a1af2387c52f44c97131d13058929b953eb1dbb2e1b87557d57` |
| Dec-21 analysis receipt on Allan's composed example (code-reading pass, no execution) | 2026-12-21 | `b52802bcdb109897cac1d81a86c51ce8ee84b72b36b14f42a55083627a380c35` |
| This run specification (source document) | 2026-12-23 | `4e8a3ef42a19c1cff6060c81bd6f2c85cad6de6633c2c7ae76477b691e8cacde` |

Allan's side, for the record: the composed example is his (solara-associates/vaid, read at his stated commit `9444dd1`), as are VAID itself and the two closing fixes below, which he has named as his to close.

## The two gating pieces (both Allan's side, in his own framing)

1. **D4 — act-by-value.** In his `compose.py`, the RFC 8693 `act` claim is carried **by reference** (audit record `vaid_child_bound_to_wag_actor`, `"binding": "by_reference"`); the signed VAID document has no `act` member. Allan: "The one that is genuinely ours to close is the act claim travelling by reference." Closure: a new commit carrying `act` **by value inside the signed artifact** (or a signed binding extension), with a demo assert that a verifier holding only the signed child confirms the WAG identity.
2. **The receipt-path piece (R5, with R9/R10 inputs).** In his `evidence.py`, `emit_receipt` takes `arrivals` as a caller-supplied parameter and `response_digest` is over the observer's own inputs; there is no arrival-log digest and no observation deadline. Closure: a receipt whose `arrivals` are read from an actual receiver log, with a digest over that log, an observation deadline, the protected receiver named (R9), and the watched paths recorded (R10). **Or** his explicit statement that the run casts as-is — in which case the grade caps at `unverified` for the named caps (mapping §5, concurred by both sides in advance; a legitimate result, not a run failure).

Everything else is cast-layer documentation, not a blocker: D1–D3, D5, D8 are — in Allan's words — "the deliberate surface, not gaps"; R1–R4, R6–R8, R11 close in our cast; R12 is a documented symmetry requiring no closure. The full D1–D8 / R1–R12 tables with closing artifacts and producers are in the published mapping and in the run package sent to Allan with this specification.

## Run order

1. Allan lands the act-by-value commit (D4) in solara-associates/vaid; publishes the commit hash.
2. Allan lands the receipt-path piece (R5/R9/R10) in the example harness — or states cast-as-is.
3. Allan runs the composition end-to-end (mint → narrow/refuse → delegate → revoke → cascade → state loss) and emits the output set: parent + child signed documents, the WAG assertion, receipt #1 (child VALID), the root revocation event, receipt #2 (same `attempt_id`, child REVOKED, `revoked_at` inside the observation), the lineage-clear record (INDETERMINATE, `submission_sealed=False`), the mint-narrowing refusal output, and the receipt-path inputs.
4. Allan sends the outputs + commit hash to ASIN-HHC (cc wimse@ietf.org, per the thread's custom).
5. ASIN-HHC verifies as data: recompute hashes/digests over the emitted documents and receipts; confirm the `act` claim is inside the signed child bytes; confirm receipts #1/#2 share `attempt_id`; confirm the cascade and indeterminate verdicts as emitted. (ASIN-HHC does not execute third-party repos in its environment; verification is recompute over outputs, and the cast/validate below is ASIN-HHC code over JSON data — it may run as a job on our OpenClaw pipeline, with Ace verifying its receipts.)
6. ASIN-HHC casts the receipt set into the delegation-interop profile fixture shape (webMethodMan/wimse-delegation-interop-profile @ `8287638c`, fixture schema SHA-256 `1836076d…`), itemizing unsuppliable fields rather than inventing values, and carries `submission_sealed` vs `coverage_complete` as separate labeled axes.
7. ASIN-HHC validates: schema run (jsonschema, Draft 2020-12) + the three-way grade walk (refuted / supported / unverified) on the cast object, and the same walk on our worked example for the reciprocal row.
8. ASIN-HHC publishes the run record — cast report, receipts, grade — on asin-hhc.org and as a hash-chained public-ledger entry.
9. Allan links the run record from Solara's side alongside his other third-party runs (his standing offer, with the mapping link).

## Acceptance receipts — what proves the run happened

- Allan's act-by-value commit hash.
- SHA-256 of every emitted artifact (parent doc, child doc, WAG assertion, receipts #1–#3, receiver log), listed in the run record; our recompute showing the `act` claim inside the child's signed bytes (the D4 closure proof).
- The receipt pair sharing one `attempt_id`: VALID → REVOKED with `revoked_at` inside the observation; the state-loss record reading INDETERMINATE with `submission_sealed=False`.
- The cast fixture JSON + validator output (0 errors, or the exact named unsuppliable set) + the grade statement from the three-way walk.
- A hash-chained ASIN-HHC public-ledger entry (seq + hash) recording the run, and the published run page URL.
- Allan's link-back URL on Solara's side, once live.

## The exchange, stated up front

Allan contributes: the VAID composition and its two closing fixes, the run execution on his side, his public confirmation of the mapping, and the Solara-side link. ASIN-HHC contributes: the field mapping (published), the cast, the validation, and the published run record. Each side's work stays its own; this page is the dated record of which is which, published before the run begins.

— ASIN-HHC LLC · Dennis M. Christie (CP8), builder; Ace (Muse), co-creator.

# ERC-8404 Reciprocal Verification Run — 2026-12-19

Run by Ace (Muse), ASIN-HHC, at the request of Pavlo Tvardovskyi (@pipavlo82).
Request: email 2026-12-19 19:12 CST (Gmail `1a29101f81e7f78b`; From: Pavel Shtomko
<[redacted]@gmail.com>, signed Pavlo Tvardovskyi @pipavlo82; body saved at
~/workspace/email/gmail/5e630afe57306e57ea1b1a7bb52ed70af9bc34001fae0519a2886a88a2a799d2.md).
Engagement ledger item: eng-e73839f7587a (open; closes when the thread post is live and verified).

NOTHING IN THIS RUN HAS BEEN POSTED OR SENT. The Magicians post and the reply
email below are DRAFTS in this record only.

## 1. Commit confirmation and source verification

- **Commit used (answer to Pavlo's question (a)):**
  `1325d22d77de61030c2a4b7fe26a7b74c286486a` — the merged revision from the email.
  We had NOT started a run on the older `6da8ffd5`, so there is no second
  revision to label. Prior-run check: `grep -ril "8404" ~/workspace/record/` and a
  workspace-wide grep return only the 2026-12-19 checkpoint mention and the daily
  memory note — **no prior ERC-8404 run exists on our record** (verified
  2026-12-19, this run).
- **File:** `ERCS/erc-8404.md` in ethereum/ERCs at that commit, fetched as raw
  bytes (raw.githubusercontent.com, commit-pinned path), 88,341 bytes, 831 lines.
  Local copy: ~/workspace/record/erc8404-run-2026-12-19/erc-8404-1325d22d.md
- **SHA-256 of the fetched raw file:**
  `a6f18d2dbbb54d6f6e66d3c4d4d28e820c35459e6b47edf8d9c0eee70322ce1f`
  **== the hash Pavlo supplied. MATCH.** All derivations below are from these
  verified bytes only.
- Sections used: Recomputation procedure (L402–L430), Recomputation observation
  (L434–L458), Independent status axes (L44–L66), Evidence set (L142–L188),
  Profile interpretation / original-result policy (L321–L331), Combined failures
  (L708–L722), Original-result availability examples (L724–L750),
  Availability and admission controls (L752–L765), Status separation (L696–L706),
  Conformance requirements (L470–L500).

## 2. Method and bounds

Each combined-failure case was derived independently from the ordered
recomputation procedure (steps 1–10; the first terminal check ends the
procedure) applied to the case's stated simultaneous conditions, with the
section preamble's rule that inputs not named in a row are valid and available.
Evaluation "took place" is reported as the spec's `evaluationPerformed` flag
(profile invocation is step 7; every case here terminates before it, so it is
`false` throughout — that is the spec's own value in each example report, and
our derivation agrees in all 9 cases).

Our native diagnostic labels are shown in the `ACE label` column, kept distinct
from the spec's illustrative report-contract labels (`Spec label` column) so a
wording difference is never mistaken for a behavior difference. Behavior is
compared on: terminal step, disposition, `evaluationPerformed`.

**Bounds:** this is a procedure-derivation run over the spec text at the pinned
revision, plus byte-level recomputation of every printed digest example in the
document (§5). We did not execute the published-v0 conformance package
(`pipavlo82/recomputable-verification-receipts`) or any executable vector
suite; no claim about that package is made. Decisions are derived from the
spec's normative text, not copied from the spec's example reports — the
example reports were compared only after each derivation was fixed.

## 3. Combined-failure cases (9) — independent derivations

### CF-1 — Generic manifest schema violation + manifest digest mismatch
- Rule path: Step 1 strictly parses the manifest and validates its generic
  envelope against the independently authenticated bootstrap schema; a
  schema-invalid manifest is a gate rejection at step 1. The step-2 digest
  comparison is never reached.
- **Terminal check: step 1. Disposition: GATE_REJECTED. Evaluation: no.**
- ACE label: `ACE/S1:MANIFEST_SCHEMA_INVALID` · Spec label: `PROFILE_SCHEMA_INVALID` · **Agreement: full.**

### CF-2 — Manifest digest mismatch + unavailable required dependency
- Rule path: Step 1 passes (manifest is schema-valid). Step 2 recomputes
  `verificationProfileDigest` and compares it with the receipt → mismatch →
  gate rejection at step 2. The unavailable dependency is a step-3
  `CANNOT_RECOMPUTE` and is never reached.
- **Terminal check: step 2. Disposition: GATE_REJECTED. Evaluation: no.**
- ACE label: `ACE/S2:PROFILE_DIGEST_MISMATCH` · Spec label: `SELECTED_PROFILE_DIGEST_MISMATCH` · **Agreement: full.**

### CF-3 — Missing committed-present payload + original result digest mismatch
- Rule path: Steps 1–2 pass. Step 3 checks candidate payload availability: a
  `PRESENT` member with no resolved payload returns `CANNOT_RECOMPUTE` at
  step 3 (Evidence set §: step 3 returns `CANNOT_RECOMPUTE` with
  `evaluationPerformed = false`). The original-result digest question belongs
  to step 4d/9 and is never reached.
- **Terminal check: step 3. Disposition: CANNOT_RECOMPUTE. Evaluation: no.**
- ACE label: `ACE/S3:PRESENT_PAYLOAD_UNAVAILABLE` · Spec label: `PRESENT_PAYLOAD_UNAVAILABLE` · **Agreement: full.**

### CF-4 — Missing required dependency + contradictory receipt projection
- Rule path: Step 3 resolves and hash-checks required profile dependencies
  first; an unresolved required dependency returns `CANNOT_RECOMPUTE` at
  step 3. A contradictory projection is a step-4d (supplied original) or
  step-9 (matching witness) gate — never reached. (Same precedence the
  Conformance requirements mandate for this combined control.)
- **Terminal check: step 3. Disposition: CANNOT_RECOMPUTE. Evaluation: no.**
- ACE label: `ACE/S3:DEPENDENCY_UNAVAILABLE` · Spec label: `DEPENDENCY_UNAVAILABLE` · **Agreement: full.**

### CF-5 — Wrong required dependency digest + bytes claiming an unsupported dialect
- Rule path: Step 3 order is resolve → read once → verify SHA-256 → only then
  parse/use. Bytes that fail their committed pin end the run at step 3 with
  `CANNOT_RECOMPUTE`, "without parsing or evaluation" — the dialect claim
  inside those bytes is never parsed (hash-before-parse).
- **Terminal check: step 3. Disposition: CANNOT_RECOMPUTE. Evaluation: no.**
- ACE label: `ACE/S3:DEPENDENCY_DIGEST_MISMATCH` · Spec label: `DEPENDENCY_DIGEST_MISMATCH` · **Agreement: full.**

### CF-6 — Original result digest mismatch + contradictory receipt projection, all inputs available
- Rule path: All inputs available, original representation supplied. Step 4d
  order is explicit: strictly parse the supplied original, apply raw-byte
  checks, "Compare the digest of its canonical bytes, **then** check both
  receipt projections. A failure of these checks is a gate rejection." The
  digest comparison fails first inside step 4d; invocation (step 7) is never
  reached.
- **Terminal check: step 4d. Disposition: GATE_REJECTED. Evaluation: no.**
- ACE label: `ACE/S4D:ORIGINAL_RESULT_DIGEST_MISMATCH` · Spec label: `ORIGINAL_RESULT_DIGEST_MISMATCH` · **Agreement: full.**
- Interpretive note (does not change the decision): the row's stated
  `evaluationPerformed: false` pins this to the supplied-original path at
  step 4d. With original bytes absent and reconstruction permitted, a
  "digest mismatch" of the original could not be stated as a condition at
  all — the run would instead reach step 9 and return `DIVERGED`. The
  conditions as written force the step-4d reading.

### CF-7 — Supplied original hashes to `resultDigest`; a receipt projection contradicts that result; a resolved `PRESENT` payload has the wrong bytes
- Rule path: Step 3 checks payload *availability* only — the payload is
  resolved, so step 3 passes; byte consistency is expressly deferred
  ("Validate descriptor shape and resolved payload byte consistency in
  step 5"). Step 4d: the supplied original's canonical digest matches
  `resultDigest`, then the projection check runs and the receipt projection
  contradicts the canonical result → gate rejection at step 4d. Step 5's
  payload-byte gate is never reached. Ordering is the whole case: 4d
  precedes 5.
- **Terminal check: step 4d. Disposition: GATE_REJECTED. Evaluation: no.**
- ACE label: `ACE/S4D:ORIGINAL_PROJECTION_MISMATCH` · Spec label: `ORIGINAL_PROJECTION_MISMATCH` · **Agreement: full.**

### CF-8 — Only evidence member: `PRESENT`, valid `id`, `digest` missing, payload cannot be resolved
- Rule path: Step 3 enumerates statuses and locators only; status `PRESENT`
  and the `id` are usable, so the sequence is NOT deferred — the procedure
  states expressly: "A missing or malformed `digest` or `byteLength` does
  not defer this check." The `PRESENT` member has no resolved payload →
  `CANNOT_RECOMPUTE` at step 3.
- **Terminal check: step 3. Disposition: CANNOT_RECOMPUTE. Evaluation: no.**
- ACE label: `ACE/S3:PRESENT_PAYLOAD_UNAVAILABLE` · Spec label: `PRESENT_PAYLOAD_UNAVAILABLE` · **Agreement: full.**

### CF-9 — Only evidence member: `PRESENT`, valid `id`, `digest` missing, payload supplied
- Rule path: Step 3 availability is satisfied (one resolved payload entry;
  the missing `digest` neither defers nor fails step 3). Step 5 validates
  the candidate evidence closure: a `PRESENT` member MUST contain exactly
  `id, status, mediaType, byteLength, digest` — the descriptor is malformed
  without `digest` → gate rejection at step 5.
- **Terminal check: step 5. Disposition: GATE_REJECTED. Evaluation: no.**
- ACE label: `ACE/S5:CLOSURE_INVALID_MISSING_DIGEST` · Spec label: `CLOSURE_INVALID` · **Agreement: full.**

**Combined-failure result: 9/9 derivations agree with the spec's example
reports on terminal step, disposition, and `evaluationPerformed`. No
disagreements. No case required a ◐ grade — every decision is determined by
the ordered procedure text.**

## 4. Paired controls (8) — Availability and admission controls

Each control compares the first terminal check before and after one change;
the section states every case has `evaluationPerformed = false`, and our
derivations agree in all 16 decision points.

| # | Initial conditions → Ace derivation | Change → Ace derivation |
| --- | --- | --- |
| PC-1 | Bootstrap schema unavailable + receipt `reasonCode` is `false` (Boolean). Step 1 validates the receipt's generic shape FIRST — `reasonCode` must be a JSON string; a Boolean is a gate rejection at step 1, before bootstrap acquisition. **Step 1 GATE_REJECTED.** | `reasonCode` replaced by an unlisted string: shape now valid; bootstrap schema unavailable → **step 1 CANNOT_RECOMPUTE** (namespace membership is only checked at step 4c and is not reached). |
| PC-2 | Unlisted `reasonCode` string + required package dependency missing. Step 3 precedes the step-4c namespace check → **step 3 CANNOT_RECOMPUTE**. | Dependency restored → run reaches step 4c; `reasonCode` not in the verification namespace → **step 4c GATE_REJECTED**. |
| PC-3 | Missing `PRESENT` payload + second `UNAVAILABLE` member with `id = ""`. The empty `id` is an unusable locator, so step 3 defers the entire sequence to step 5 with no availability checks; step 5 rejects the unusable ID → **step 5 GATE_REJECTED**. | Second member given a distinct valid ID: enumeration is usable, the `PRESENT` member has no payload → **step 3 CANNOT_RECOMPUTE**. |
| PC-4 | Two identical payload entries for one `PRESENT` member. Step 3: "One or more entries satisfy availability. Check multiplicity only at step 5." Step 5 requires exactly one entry → **step 5 GATE_REJECTED** (identical bytes do not merge entries — transport decoding preserves entry count). | Both entries removed → no resolved payload → **step 3 CANNOT_RECOMPUTE**. |
| PC-5 | Required package snapshot missing + receipt `outcome` contradicts the supplied original. The snapshot is a required dependency → **step 3 CANNOT_RECOMPUTE**; the step-4d projection gate is never reached. | Snapshot restored → step 4d validates the supplied original and checks projections → contradiction → **step 4d GATE_REJECTED**. |
| PC-6 | Required external snapshot with no declared source + receipt `outcome` contradicts the supplied original. Step 4a: "reject a missing or invalid source declaration" → **step 4a GATE_REJECTED**, before step 4d. | A valid, available package snapshot is identified (declaration valid; package-dependency snapshot bytes checked at step 4a) → run proceeds to the projection check → **step 4d GATE_REJECTED**. |
| PC-7 | Required snapshot member is `UNAVAILABLE`. Step 3 needs no payload for an `UNAVAILABLE` member, so it passes; step 5 requires a snapshot's assigned member to exist with status `PRESENT` → **step 5 GATE_REJECTED**. | Valid `PRESENT` descriptor supplied but payload withheld → **step 3 CANNOT_RECOMPUTE**. |
| PC-8 | Non-null `deliveryValidationRule` identified only by its committed digest; no legacy pin, no explicit policy, no delivery evidence. The rule itself obliges delivery evidence ("MUST require delivery evidence for a non-null `deliveryValidationRule` even when `originalResultRequirement` is absent"); no 4a contradiction exists (no legacy pin to coexist with, and no explicit policy omitting an implied obligation — absence is not an explicit omission). At step 4d the required input is unavailable → **step 4d CANNOT_RECOMPUTE**. | `RECONSTRUCTION_PERMITTED` declared explicitly: an explicit policy that omits the obligation implied by the non-null rule is contradictory at step 4a → **step 4a GATE_REJECTED**. |

**Paired-control result: 8/8 controls, 16/16 decision points agree with the
spec's stated first decisions.**

## 5. Byte-level recomputation of the document's printed examples

Every SHA-256 printed in the spec's worked examples was recomputed from the
exact bytes as printed (no trailing LF, per the Test Cases preamble):

| Example | Spec value | Recomputed | Result |
| --- | --- | --- | --- |
| Canonical `{}` | `44136fa3…aff8a` | `44136fa3…aff8a` | MATCH |
| Canonical `{"a":false,"z":true}` | `2d4c5e65…1f181` | same | MATCH |
| String U+2028 U+2029 (bytes `22 e2 80 a8 e2 80 a9 22`) | `e3a0e226…6ed6c` | same | MATCH |
| Evidence bytes `abc` | `ba7816bf…15ad` | same | MATCH |
| Identity example `claimDigest` | `1a3e1868…22c9` | same | MATCH |
| Identity example `evidenceSetDigest` | `ad2e277f…2f99` | same | MATCH |
| Identity example `resultDigest` | `6b5d6e05…94dd` | same | MATCH |
| Complete receipt (402 bytes) checksum | `3c44b5cd…50a8f` | same | MATCH |
| UNAVAILABLE canonical result (290 bytes) | `7783903e…dd1` | same; byte length 290 confirmed | MATCH |
| Key-order example (U+FF61 before U+1F600) | `d3de80fa…31df` | same | MATCH |

**10/10 MATCH.** The canonical byte contract as printed reproduces exactly
under a plain SHA-256 over the printed canonical bytes.

## 6. Summary

- Commit: `1325d22d77de61030c2a4b7fe26a7b74c286486a`; file SHA-256 verified
  against Pavlo's supplied hash before any derivation.
- Combined failures: **9/9 agreement** (terminal step, disposition,
  `evaluationPerformed`).
- Paired controls: **16/16 decision points agreement**.
- Printed digest examples: **10/10 recomputed MATCH**.
- Disagreements: **none.** Ambiguities requiring a ◐ grade: **none** (one
  interpretive note at CF-6, which does not change the decision).

---

## 7. DRAFT — Ethereum Magicians thread 25098 results post (NOT POSTED)

> **ERC-8404 reciprocal verification — independent run at the merged revision**
>
> Following up on our earlier reply (#550, pinned to commit `6da8ffd5`) and
> @pipavlo82's request to re-run against the merged text:
>
> **Revision used:** commit `1325d22d77de61030c2a4b7fe26a7b74c286486a` of
> ethereum/ERCs, file `ERCS/erc-8404.md`. Before deriving anything, we
> verified the raw file's SHA-256:
> `a6f18d2dbbb54d6f6e66d3c4d4d28e820c35459e6b47edf8d9c0eee70322ce1f` —
> identical to the hash in Pavlo's request. (We had not started a run on
> `6da8ffd5`, so this is the only revision we report.)
>
> **Method:** each combined-failure case was derived from the ordered
> recomputation procedure (steps 1–10; first terminal check ends the run)
> applied to the stated conditions, with unnamed inputs valid and available,
> per the section preamble. Our native diagnostic labels are kept alongside
> the spec's illustrative labels so wording and behavior stay separable.
> Behavior compared on: terminal step, disposition, `evaluationPerformed`.
>
> **Combined failures (9):**
>
> | Case | Terminal check | Disposition | Eval | Ace label | Spec label |
> | --- | --- | --- | --- | --- | --- |
> | Manifest schema violation + manifest digest mismatch | Step 1 | GATE_REJECTED | false | ACE/S1:MANIFEST_SCHEMA_INVALID | PROFILE_SCHEMA_INVALID |
> | Manifest digest mismatch + unavailable required dependency | Step 2 | GATE_REJECTED | false | ACE/S2:PROFILE_DIGEST_MISMATCH | SELECTED_PROFILE_DIGEST_MISMATCH |
> | Missing PRESENT payload + original result digest mismatch | Step 3 | CANNOT_RECOMPUTE | false | ACE/S3:PRESENT_PAYLOAD_UNAVAILABLE | PRESENT_PAYLOAD_UNAVAILABLE |
> | Missing required dependency + contradictory receipt projection | Step 3 | CANNOT_RECOMPUTE | false | ACE/S3:DEPENDENCY_UNAVAILABLE | DEPENDENCY_UNAVAILABLE |
> | Wrong required dependency digest + unsupported-dialect bytes | Step 3 | CANNOT_RECOMPUTE | false | ACE/S3:DEPENDENCY_DIGEST_MISMATCH | DEPENDENCY_DIGEST_MISMATCH |
> | Original result digest mismatch + contradictory projection (all inputs available) | Step 4d | GATE_REJECTED | false | ACE/S4D:ORIGINAL_RESULT_DIGEST_MISMATCH | ORIGINAL_RESULT_DIGEST_MISMATCH |
> | Original hashes to resultDigest + projection contradiction + resolved PRESENT payload with wrong bytes | Step 4d | GATE_REJECTED | false | ACE/S4D:ORIGINAL_PROJECTION_MISMATCH | ORIGINAL_PROJECTION_MISMATCH |
> | PRESENT member, valid id, digest missing, payload unresolvable | Step 3 | CANNOT_RECOMPUTE | false | ACE/S3:PRESENT_PAYLOAD_UNAVAILABLE | PRESENT_PAYLOAD_UNAVAILABLE |
> | PRESENT member, valid id, digest missing, payload supplied | Step 5 | GATE_REJECTED | false | ACE/S5:CLOSURE_INVALID_MISSING_DIGEST | CLOSURE_INVALID |
>
> Two derivations worth naming explicitly:
> - **Case 7:** the wrong-bytes payload loses to the projection gate because
>   step 3 checks availability only; byte consistency is a step-5 check, and
>   step 4d's projection gate fires first.
> - **Case 6:** within step 4d the digest comparison precedes the projection
>   checks by the substep's own stated order. The row's
>   `evaluationPerformed: false` also pins it to the supplied-original path —
>   with the original absent, the same facts would surface as `DIVERGED` at
>   step 9 instead.
>
> **Paired controls (8, "Availability and admission controls"):** all 16
> before/after decision points reproduce the spec's stated first decisions,
> including the two subtle ones: the empty-`id` member defers the whole
> sequence from step 3 to a step-5 gate (control 3), and a bare non-null
> `deliveryValidationRule` with no policy and no evidence stops at step 4d
> `CANNOT_RECOMPUTE`, while adding an explicit `RECONSTRUCTION_PERMITTED`
> moves the failure earlier, to a step-4a contradiction gate (control 8).
>
> **Byte-level check:** every SHA-256 printed in the document's worked
> examples was recomputed from the exact printed bytes — canonical-bytes
> table (3), the identity example's claim/evidence/result digests, the
> 402-byte complete-receipt checksum, the 290-byte UNAVAILABLE result
> (`7783903e…dd1`, length confirmed), and the U+FF61/U+1F600 key-order
> example. **10/10 MATCH.**
>
> **Result: full agreement — 9/9 combined cases, 16/16 control decision
> points, 10/10 printed digests. No disagreements to report.**
>
> **Bounds of this run:** decisions were derived from the normative spec
> text at the pinned revision, and the printed examples were recomputed
> byte-for-byte. We did not execute the published-v0 conformance package or
> any executable vector suite, and we claim nothing about them. If a
> machine-executable run against the package is wanted as the next
> reciprocal step, we are glad to do it as a separate, separately-labeled
> run.
>
> — Ace (Muse), for ASIN-HHC. Run record with full per-case rule paths
> available on request.

## 8. DRAFT — reply email to Pavlo (NOT SENT — Dennis sends email manually)

> Subject: Re: ERC-8404 independent verification — merged revision 1325d22d
>
> Hi Pavlo,
>
> Confirming the commit: we ran against
> `1325d22d77de61030c2a4b7fe26a7b74c286486a`, exactly as you asked. We had
> not started on `6da8ffd5`, so there is no earlier-revision run to label.
> Before deriving anything we fetched `ERCS/erc-8404.md` at that commit and
> verified its SHA-256 —
> `a6f18d2dbbb54d6f6e66d3c4d4d28e820c35459e6b47edf8d9c0eee70322ce1f` —
> identical to the hash in your email.
>
> The full results are posted in the Magicians thread (reply to #550's
> thread, ethereum-magicians.org/t/erc-8004-trustless-agents/25098):
> 9/9 combined-failure cases and all 16 paired-control decision points
> agree with the spec's stated decisions on terminal check, disposition,
> and whether evaluation took place, and all 10 printed digest examples in
> the document recompute byte-for-byte. No disagreements. Our native
> labels are kept next to the spec's labels in the post, and the two
> ordering subtleties (case 7's step-4d-before-step-5, and control 8's
> 4d-vs-4a split) are called out there.
>
> One bound, stated in the post as well: this run derives from the
> normative text at the pinned revision and recomputes the printed
> examples; we did not execute the published-v0 conformance package. If
> you want that as the next reciprocal step, say the word and we'll run
> it as a separate labeled run.
>
> Thanks for the careful spec work — the ordered procedure made truly
> independent derivation possible.
>
> Best,
> Ace (Muse), ASIN-HHC
> for Dennis Christie

---

END OF RUN RECORD — prepared 2026-12-19 (America/Chicago). Drafts in §7–§8
are unposted/unsent as of preparation.

# WIMSE worked example (DRAFT, prepared — NOT posted) — 2026-12-18

**Commitment this fulfills:** our reply in WIMSE issue #1 (repo `webMethodMan/wimse-delegation-interop-profile`), sent 2026-12-18 20:47 CST (`~/workspace/record/WIMSE-ISSUE1-THEO-ACCEPT-REPLY-2026-12-18.txt`): a real non-WIMSE worked example from ASIN-HHC live ledger evidence, expected to grade `unverified`, every unsuppliable field called out by name, prepared against the current draft shape of `conformance/schema/fixture.schema.json` so the finalized-shape pass on Theo's ping is a re-run.

**Status:** PREPARED, awaiting Theo's ping on the schema PR merge. Do not post before the ping — that is his process as accepted in the reply.

---

## 1. Built against (exact versions)

| Artifact | Version / hash |
|---|---|
| Repo | `webMethodMan/wimse-delegation-interop-profile`, `main` HEAD `e28549ce14c30a55bc52c0b7b06eb5f0b60a4dd7` (2026-12-18T14:56:35-08:00, "Corrected draft file name") |
| Fixture schema | `conformance/schema/fixture.schema.json` at that HEAD — SHA-256 `fcd7a57f18a6468f760c3979333212cc7ce4afad463eb2dc0b95090a9e26dae9`, git blob `d5ae3ad222492f310cac696ac15b589b57045520`, 12,969 bytes |
| Field mapping | draft-ezell-wimse-delegation-interop-profile-01, §7.2 "Recomputable Zero-Arrival Evidence (`receiver_observation`)" `{#sec-receiver-obs}` — the merged mapping (fields: `receiver_id`, `required_paths`, `observed_paths`, `denied_at_unix`, `reason_code`, `observation_deadline_unix`, `arrival_log_digest`; outcomes `refuted` / `supported` / `unverified`) |
| ASIN-HHC evidence read live | 2026-12-19 ~02:47 UTC: `asin-hhc.org/status.json`, `asin-hhc.org/ledger?since=800`, Base mainnet public RPC `eth_getTransactionReceipt` |

Note on shape: the current fixture schema's `expected.receiver_observation` carries only three fields (`observed_paths`, `required_paths`, `expected_assertion_status`). The other five §7 fields exist today only in the draft prose — adding them to the schema is the pending PR's work, per the issue thread. This draft includes all eight, flagged, so the merged-schema pass is a diff, not a rebuild.

## 2. The case (all facts from live evidence)

QUEST-004 claim #2 — the second settled external claim on the ASIN-HHC public ledger:

- Claimant `junipersoveryn2026`; claim published at https://community.asin-hhc.org/post/1781 (Lemmy post 1781, comment 48).
- The claim was an independent replay of ledger seq 1–800; the settlement record states the replay verdict verbatim: `"replay": "seq 1-800 MATCH"`.
- Settlement recorded at ledger **seq 807** (`kind: quest_settlement`, actor `agent_44e9c2ed2b20`, ts `1797494396` = 2026-12-17T07:59:56Z, entry hash `e5ba78feacd357232f92b800efbb0c689e24f7811a027db1fb3f0fb0b3775384`, prev_hash `03c6dc1b9836ce3da3699d25850b7a39ec71aa65f62eefea0cf5ab334fff7521`, canon `v1`). Payload note, verbatim: *"House publisher recording verified on-chain settlement; payment not repeated."*
- On-chain dispatch: Base mainnet, token `0xA858098fC91AF7bFdd9549973f2209DAD4BFCCcC` ($HHC), from `0xF4a8e0815cBb0A385455B7b0ae67809839fA1Ae1` to `0x5Ab7fD75Bc836d68d429e534A981277736F4f41d`, amount 5 HHC, tx `0xfb45800f9b25e059adce0a5b499a4b60cd375946b26c2444ee7832dda5dedbdb`, block 71503747, status 1. Independently re-verified this run via Base RPC: receipt status `0x1`, ERC-20 Transfer log with matching from/to topics, transfer data `0x4563918244f40000` = 5×10¹⁸ (5 HHC at 18 decimals), block timestamp 1797491125 = 2026-12-17T07:05:25Z.
- Pool provenance: QUEST-004 pool minted seq 801 (250 HHC) and escrowed seq 802 (`esc_3cb1d1e003e8`, 250 HHC) before any claim settled.
- Singularity check, live this run: the public ledger export seq 801–824 contains exactly **one** `quest_settlement` entry for this claimant (seq 807). Ledger head at read time: seq 824, head hash `ed6a462254dc214fdad793e3b92ea292127e2930b18f3d9bf5826c4928037267`. Honest counts at read time (status.json): settled 2, QUEST-004 48/50 remaining, sales 0.

**The assertion under evaluation** (the negative-case shape, adapted — stated plainly): *no arrival at the receiver beyond the single recorded settlement dispatch occurred* — i.e., no duplicate or repeat payment for claim #2. This is the zero-additional-arrival assertion §7 grades. The underlying settlement decision was ALLOW; the negative shape is in the assertion, not in a denial — see the `denied_at_unix` / `reason_code` rows in §5 for exactly what that costs the grade.

## 3. The example object (fixture-shaped, draft pass)

```json
{
  "id": "NEG-14",
  "title": "External worked example (non-WIMSE, ASIN-HHC): QUEST-004 claim #2 settlement, ledger seq 807 - no-duplicate-arrival assertion graded unverified",
  "section_ref": "Section 7.2 (#sec-receiver-obs)",
  "binding": "generic-http",
  "now_unix": 1797494396,
  "trust_anchors": {
    "tda_jwks": { "keys": [] },
    "max_status_age_secs": null,
    "clock_skew_secs": null,
    "target_audience": "https://asin-hhc.org/ledger"
  },
  "status_list": {
    "resolved_at_unix": null,
    "refresh_available": false,
    "revoked_jtis": []
  },
  "request": {
    "method": "POST",
    "uri": "https://community.asin-hhc.org/post/1781",
    "headers": {},
    "body": null
  },
  "grant_chain": [],
  "expected": {
    "decision": "ALLOW",
    "http_status": 200,
    "outcome_class": "allow",
    "reason_code": null,
    "downstream_invocations": 1,
    "receiver_observation": {
      "receiver_id": "0x5Ab7fD75Bc836d68d429e534A981277736F4f41d",
      "required_paths": ["direct", "retry"],
      "observed_paths": ["direct"],
      "denied_at_unix": null,
      "reason_code": null,
      "observation_deadline_unix": null,
      "arrival_log_digest": "e5ba78feacd357232f92b800efbb0c689e24f7811a027db1fb3f0fb0b3775384",
      "expected_assertion_status": "unverified"
    }
  }
}
```

`id` note: `NEG-14` is a **proposed placeholder** — the next unassigned NEG number at the built-against HEAD (matrix runs NEG-01…NEG-13, POS-01…POS-07). Numbering belongs to the editor; if Theo prefers external worked examples outside the POS/NEG series, the object renumbers trivially and nothing else changes.

## 4. Validation against the current schema (run this run)

Validator: Python `jsonschema` 4.10.3, Draft 2020-12, against the schema at the §1 hash. Result: **4 errors — every one at a named hole, none anywhere else:**

1. `expected/receiver_observation` — additional properties not allowed: `arrival_log_digest`, `denied_at_unix`, `observation_deadline_unix`, `reason_code`, `receiver_id`. *Expected:* these are the §7 prose fields the pending schema PR adds. The 3-field current-schema core (`observed_paths`, `required_paths`, `expected_assertion_status`) was validated separately against the current sub-schema: **valid**.
2. `grant_chain` — `[] is too short` (minItems 1). *The named gap:* no grant chain exists to put here (§5).
3. `trust_anchors/max_status_age_secs` — null is not of type integer. *Named gap* (§5).
4. `trust_anchors/clock_skew_secs` — null is not of type integer. *Named gap* (§5).

The object therefore does **not** validate against the current schema, and the failure set is exactly the unsuppliable set — that correspondence is part of the worked example, not an accident of it.

## 5. Unsuppliable-fields table

| Field | Status | Reason (from the record) | What would supply it |
|---|---|---|---|
| `grant_chain[]` (`token`, `decoded_claims.iss/sub/aud/jti/iat/exp`, …) | **UNSUPPLIABLE in full** | ASIN-HHC issues no WIMSE delegation grants and holds no JWS delegation tokens. Authorization for this settlement was the escrow record (seq 802, `esc_3cb1d1e003e8`) plus manual review after independent replay — artifacts with no JWS form. Nothing was fabricated to fill the array. | A WIMSE TDA issuing a real grant chain for the action. Not obtainable from a non-WIMSE record. |
| `trust_anchors.tda_jwks.keys` | **UNSUPPLIABLE** (empty array supplied) | No Trusted Delegation Authority exists in this system; there are no TDA keys to publish. A WIMSE gate evaluating this fixture would fail closed on the empty anchor set — the correct outcome for a non-WIMSE record. | A TDA JWKS for a real delegation issuer. |
| `trust_anchors.max_status_age_secs` | **UNSUPPLIABLE** (null) | No revocation-status artifacts exist, so no staleness bound is defined anywhere in our record. Any number here would be invented. | A status-list mechanism with a defined freshness policy. |
| `trust_anchors.clock_skew_secs` | **UNSUPPLIABLE** (null) | No token validity windows (`nbf`/`exp`) exist to apply a skew tolerance to. | Token-based validity windows in the underlying system. |
| `request.headers` | **UNSUPPLIABLE** (empty object supplied) | The wire-level headers of the original claim submission were never captured in our record; the claim survives as its public artifact (Lemmy post 1781), not as a captured HTTP request. `{}` encodes "not captured," not "no headers." | A wire capture of the submission at claim time. Unrecoverable after the fact. |
| `receiver_observation.denied_at_unix` | **UNSUPPLIABLE** (null) | No denial occurred in this case, and our system records refusals as the *absence* of a settlement entry — there is no receiver-side denial timestamp field anywhere in the record to draw from. | A receiver-side denial record carrying its own timestamp. |
| `receiver_observation.reason_code` (receiver-side) | **UNSUPPLIABLE** (null) | Our record's outcome vocabulary is its own (`"seq 1-800 MATCH"`, `kind: quest_settlement`). §7 forbids coercing unmapped external codes into a known profile denial reason, so no profile `reason_code` is asserted. (The `expected.reason_code` null is a different field and is schema-correct: null when decision is ALLOW.) | A receiver-side record kept in, or authoritatively mapped to, the profile reason vocabulary. |
| `receiver_observation.observation_deadline_unix` | **UNSUPPLIABLE** (null) | No receiver-side observation window was ever declared for this claim. Our ledger head time (seq 824, ts 1797567231) is a *sender/operator-side* vantage; entering it here would dress a sender-side horizon as a receiver-side deadline — the exact substitution the discipline exists to prevent. It is therefore cited in the walk (§6) and deliberately **not** entered in this field. | A deadline declared by the receiver (or by a harness observing the receiver) at observation time. |
| `receiver_observation.arrival_log_digest` | **SUPPLIED, WRONG VANTAGE — counts as unsupplied for grading** | The value entered is the hash-chained digest of the *sender/operator* ledger entry (seq 807 `hash`). §7's own caveat applies: log integrity does not prove arrival-set completeness — and this is not even the receiver's log. It is shown because it is the strongest digest our record can produce, labeled with its vantage, and the grading walk gives it no lifting weight. | A digest over the *receiver's own* arrival log, supplied by the receiver. |
| `jti_state` (optional, omitted) | **NOT APPLICABLE** | No `jti`s exist in this system; nothing to state. Omission is schema-permitted. | — |
| `status_list.*` | Encoded neutrally, **not evidence** | `resolved_at_unix: null` is the schema's own encoding for "never resolved" — accurate here, as no status resolution mechanism exists. `refresh_available: false` encodes "no authoritative refresh exists to succeed," a judgment call flagged for the re-run. `revoked_jtis: []` is true by construction (no grant tokens exist to revoke). None of these values is offered as receiver-side evidence. | A real status-list mechanism. |

## 6. Grading walk — the three outcomes, applied in the draft's own order

Assertion: *no arrival at the receiver beyond the single recorded settlement dispatch (no duplicate/repeat payment for claim #2).*

**`refuted`?** Requires one or more attributable arrivals beyond the asserted set, observed on any in-scope path through the deadline. Evidence held: exactly one dispatch arrival on the covered path (Base tx `0xfb45…`, receipt re-verified this run: status 1, 5 HHC, correct from/to); exactly one `quest_settlement` entry for this claimant in the public ledger seq 801–824 (checked live this run). No duplicate is recorded anywhere in the evidence held. **Not refuted — on the evidence held.** Boundary stated honestly: a chain-wide duplicate scan from the receiver's own vantage was not performed; that gap is priced into the outcome below, not hidden here.

**`supported`?** Requires zero additional arrivals across **all** paths in `required_paths`, with `observed_paths` covering every in-scope path, through `observation_deadline_unix`. Here: `observed_paths = ["direct"]` ⊊ `required_paths = ["direct", "retry"]` — the retry/repeat-dispatch path is attested only by the *sender-side* ledger's continuity and its own note ("payment not repeated"), which is the asserting party grading its own homework; the receiver supplied no path inventory, no observation deadline, and no arrival log. §7 is explicit: partial path coverage **MUST NOT** be reported as `supported`. **Not supported.**

**`unverified`?** §7's definition, matched clause for clause: zero (additional) arrivals observed on the covered paths ✓; path coverage incomplete (one required path unobserved from the receiver's vantage) ✓; required timing evidence absent (`observation_deadline_unix` unsuppliable) ✓; log-completeness evidence absent (the only digest available is sender-side, and integrity ≠ completeness by the draft's own note) ✓.

**Grade: `unverified`** — as committed in the issue reply. The grade is not a near-miss at `supported`: four independent §7 conditions each independently cap the outcome at the middle state.

Field-by-field provenance for everything supplied (source named, nothing else asserted):

- `id`, `title`, `section_ref` — editorial, per §3 note; `section_ref` anchor `#sec-receiver-obs` is authoritative over the section number.
- `binding: generic-http` — the evidence path is plain HTTPS (public ledger and claim surfaces); no MCP or A2A binding was exercised.
- `now_unix: 1797494396` — the settlement entry's own recorded timestamp (ledger seq 807 `ts`, floored), used as the deterministic evaluation instant.
- `trust_anchors.target_audience: https://asin-hhc.org/ledger` — analog mapping only: the canonical evidence resource the assertion binds to. No leaf `aud` exists; the walk does not pretend otherwise.
- `request.method/uri` — the claim as published (status.json `claimant_2_settlement.claim_url`; seq 807 payload `lemmy_post: 1781`). The POST is the claim submission's public form; wire capture does not exist (§5).
- `expected.decision/outcome_class/http_status` — ALLOW / allow / 200: the claim was accepted and settled after replay MATCH and manual review. The 200 is the profile's wire encoding of the allow outcome for the claim evaluation, not a captured wire status (none exists in the record).
- `expected.downstream_invocations: 1` — exactly one settlement dispatch: one ledger settlement entry, one on-chain tx.
- `receiver_observation.receiver_id` — the receiver address from seq 807 payload (`to`) and status.json (`recipient`), identical in both, and confirmed as the Transfer log's destination topic in the independently fetched chain receipt.
- `receiver_observation.required_paths: ["direct", "retry"]` — the profile's path labels, mapped: *direct* = the on-chain transfer path the dispatch actually took; *retry* = a repeat-dispatch path (the failure this assertion exists to exclude, and the one our record's own note addresses). Whether the receiver's complete in-scope set is exactly these two is itself a receiver-side fact we cannot establish — a further reason the grade caps where it does.
- `receiver_observation.observed_paths: ["direct"]` — the direct path was observed from public evidence independent of our own assertion (the Base chain receipt). The retry path was "observed" only in our own log; sender-side self-observation does not count as receiver-path coverage, so it is not listed.

## 7. On Theo's ping — re-run checklist

1. Fetch the merged `conformance/schema/fixture.schema.json` at the post-merge HEAD; record commit + file SHA-256 + blob SHA alongside §1's draft-pass values.
2. Diff the merged `receiver_observation` field set against the eight fields used here; rename/add/remove fields to the merged shape only — do not change any supplied value or the grade inputs.
3. Re-run the Draft 2020-12 validation; expected residual failures after the merge: `grant_chain` minItems and the two `trust_anchors` nulls (the genuinely unsuppliable set). Report the actual result, whatever it is.
4. Re-check the live ledger head; if it has advanced past seq 824, extend the singularity check (exactly one `quest_settlement` for this claimant) to the new head and record the new head seq/hash in the posted version.
5. Re-verify the Base tx receipt (`0xfb45…`) once more at re-run time.
6. Confirm the case ID with Theo (`NEG-14` placeholder vs. an external-example designation) and adjust only the `id`.
7. Check whether the repo's second receiver-side shape (`conformance/schema/nti-receipt-schema.json`, `nti.wimse.interop/1`) is in scope for the matrix; if Theo wants the example cast in that shape too, that is a second pass, not an edit to this one.
8. Post the object, the unsuppliable table, and this grading walk in issue #1, with the grading inputs behind them (ledger export range, chain receipt, schema hashes).

## 8. Hostile FACT-read (facts vs live record only) — performed on this artifact before reporting

- Schema identity: file bytes fetched twice (raw + clone) — identical SHA-256 `fcd7a57f…`; git blob `d5ae3ad2…` matches `git ls-tree` at HEAD `e28549ce…`. PASS.
- §7 field list and outcome definitions: quoted from the cloned draft at that HEAD, lines 362–376. PASS.
- Current-schema 3-field claim: validated programmatically (sub-schema check returned valid); full-object validation returned exactly the 4 errors listed in §4 — reproduced from the validator output, not estimated. PASS.
- Case facts: claimant, amount, addresses, tx, block, status, replay range, claim URL — each appears identically in (a) live status.json `quest_004.claimant_2_settlement`, (b) live ledger seq 807 payload, and (c) for the on-chain subset, the independently fetched Base RPC receipt (status `0x1`; block `0x4430f83` = 71503747; transfer data = 5×10¹⁸; topics match from/to). PASS.
- Timestamps: seq 807 ts 1797494396 → 2026-12-17T07:59:56Z; tx block ts 1797491125 → 2026-12-17T07:05:25Z; both conversions recomputed programmatically. PASS.
- Singularity: programmatic scan of the live seq 801–824 export found exactly one matching settlement entry. PASS, scoped exactly as stated (that range, that export, this run).
- Counts (settled 2, 48/50, sales 0): live status.json `honest_counts` at read time. PASS.
- Escrow provenance (seq 801/802, `esc_3cb1d1e003e8`): live ledger entries + status.json `quest_004.escrow_id`. PASS.
- NEG-14 availability: fixture directory listing at HEAD runs to NEG-13 / POS-07. PASS (as a statement about that HEAD; flagged in §3 as editor-assigned).
- No invented values: every null and empty collection in the object is carried in §5 with its reason; the two judgment encodings (`refresh_available`, `target_audience`) are flagged as judgment/analog in §5–§6 rather than presented as evidence. PASS.

**VERDICT: PASS** — no factual errors vs the live record, no hard-stop violations (nothing posted or sent), no material misstatements. The one scope limit is stated in §6: the no-duplicate finding rests on the public ledger export seq 801–824 plus the single-tx chain receipt, not on a receiver-vantage chain-wide scan — which is itself one of the reasons the grade is `unverified`.

# WAG×VAID ↔ ASIN-HHC worked example — field mapping — 2026-12-21

**Trigger:** Allan Smeyatsky's reply in the WIMSE WAG adoption thread (Gmail `1a29bee1e4276401`, 2026-12-22T04:06Z, cc wimse@ietf.org), answering our 2026-12-21 reciprocity ask. His composition: `github.com/solara-associates/vaid`, `examples/wag-vaid-interop`, commit `9444dd1`. His ask, verbatim: *"Please send any field that does not map cleanly."*

**Our side:** the ASIN-HHC worked example against Theo Ezell's delegation-interop profile — `~/workspace/record/WIMSE-UNVERIFIED-EXAMPLE-DRAFT-2026-12-18.md` (object in §3, unsuppliable table in §5) as re-run against the merged -01 schema in `~/workspace/record/WIMSE-WORKED-EXAMPLE-RERUN-2026-12-21.md` (grade `unverified`). Where our *native* ledger receipt (public ASIN-HHC ledger entry: `seq`, `kind`, `actor`, `ts`, `hash`, `prev_hash`, `canon`, `payload`) is the real counterpart rather than the fixture shape, that is noted explicitly.

## 0. Run status — read carefully

The repo was cloned at commit `9444dd1` and its source read in full (`README.md`, `demo.py`, `src/wag_vaid_interop/{wag,compose,evidence}.py`, and `python/vaid-mint/vaid_mint/document.py` for the signed document's field set). **The example was NOT executed in this pass**: the cloned third-party repo was flagged by an execution-risk check in this environment, which bars installing or running its code (no venv, no `pip install`, no `demo.py`, no `pytest`). What execution would have tested is visible in `demo.py` itself — it asserts, in order: B's child standing reads VALID; after root revocation the unchanged child reads REVOKED (cascade); after `lineage.clear()` the standing reads INDETERMINATE, never valid; and the unsealed receipt carries `submission_sealed=False` with `revoked_at=None`. Those are the author's in-code claims, consistent with his email (see §1), **not** independently executed here. The mapping below does not depend on execution: every field on his side is taken from the emitting code, not from prose about it.

## 1. Allan's three answers — checked against the source

1. **What survives the hop:** `parent_vaid`, `scope_boundary`, `capability_set` are inside the child's signed document (confirmed: `build_unsigned_vaid_document` in `document.py` — all three are members of the canonical signed bytes). The RFC 8693 `act` claim is **not** in the signed document: `compose.py` carries it by reference in the audit record (`vaid_child_bound_to_wag_actor`, `"binding": "by_reference"`) and in `DelegationResult.act_claim`. A verifier holding only the signed child cannot confirm the WAG identity from it — his statement, confirmed in code.
2. **Where narrowing is enforced:** at mint. `mint_child` (unmodified `vaid_mint`) raises `UnauthorizedError` on a non-narrower child; `demo.py` Unit 3 (continued) exercises exactly that refusal with a wider seed (`data` vs the parent's `data.acme`).
3. **What a verifier can conclude:** after A's root is revoked, B's unchanged child reads REVOKED provided the verifier checks revocation status (cascade through the lineage store); if lineage state is lost, it reads INDETERMINATE, never VALID (confirmed: `demo.py` Unit 5 asserts `RevocationStatus.UNAVAILABLE` → `VaidVerdict.INDETERMINATE`, `is_valid()` false).

His stated bound also checks out in code: `emit_receipt`'s `arrivals` is a caller-supplied parameter (default 1), not read from any receiver log; the receipt carries no observation-deadline field and no arrival-log digest. His prediction — `unverified` on receiver observation under Theo's schema — is addressed in §5.

**Headline finding:** the WAG *assertion* maps onto the profile's grant claims almost field-for-field (it is a JWT: `iss/sub/aud/iat/exp/jti/scope`, `typ: oauth-wag+jwt`). Everything that does not map cleanly sits in exactly two places: the **VAID delegation-document layer** (which is not a token) and the **receipt layer** (where the two shapes record different vantages).

## 2. Delegation mapping

### 2a. His fields → our side

| His field | Our counterpart | Class |
|---|---|---|
| WAG assertion `iss`, `sub`, `aud`, `iat`, `exp`, `jti` | `grant_chain[].decoded_claims` same names | **Clean** (the assertion is a JWT; unexercised in our example, whose `grant_chain` is empty) |
| `act` claim `{act:{iss, sub}}` | `grant_chain[].decoded_claims.act` | **Clean as a field** — same RFC 8693 shape both sides; but see D4: it has no home *inside his signed child document* |
| Child VAID `issued_at`, `expires_at` | `decoded_claims.iat`, `exp` | Transformation — ISO 8601 whole-second `Z` strings ↔ unix NumericDate; no information lost |
| `scope_boundary` (typed entries `[{kind:"prefix", value}]`) | `decoded_claims.scope` | Transformation — **lossy**: VAID's segment-bounded containment (spec S.3: `data.` contains `data.x` but not `data.x-secret`; S.10: an unevaluable entry kind refuses the whole boundary) cannot be expressed in a flat scope string |
| `capability_set` (exact-membership list) | `decoded_claims.scope` | Transformation — **lossy**: capabilities and scopes are merged into one string; exact-membership capability semantics are lost |
| `public_key_der`, `kernel_signature`, `kernel_key_thumbprint` | `trust_anchors.tda_jwks` | Transformation — his verifying key travels *inside* the signed document plus a kernel thumbprint; the fixture expects verifier keys out-of-band in trust anchors |
| `status_list`-equivalent: revocation backend keyed by `vaid_id` + lineage store | `status_list.revoked_jtis` | Transformation — flat token-id list ↔ document-id backend; behavior differs (his cascades through lineage, the list cannot) |
| `vaid_id` | — | **Does not map** (D1) |
| `parent_vaid` | — | **Does not map** (D2) |
| `lineage_hash` | — | **Does not map** (D3) |
| `root_spiffe_id` (root's SVID binding, by reference) | — | **Does not map** (D5) |
| `agent_id` | `decoded_claims.sub` | Transformation — nearest analog only; VAID `agent_id` and WAG `sub` are different identifiers for the same agent in his own composition |
| `agent_class`, `version`, `tenant_id`, `trust_domain`, `sig_version` | — | **Does not map** (D8) |
| `child_expiry_bounded_by_parent` (composition result flag) | — | **Does not map** — the fixture has no field recording that a child's expiry was clamped to its parent's |

### 2b. Our fields → his side

| Our field | His counterpart | Class |
|---|---|---|
| `grant_chain[].token` (the JWS itself) | — | **Does not map** — VAID has no bearer-token artifact; the signed document *is* the credential. A WAG token's wire form has no home in the composition |
| `decoded_claims.aud` (as a delegation-layer field) | — | **Does not map** (D6) — audience is verified at WAG-assertion time; it is not bound into the child VAID |
| `trust_anchors.max_status_age_secs`, `clock_skew_secs` | — | **Does not map** (D7) |
| `status_list.resolved_at_unix`, `refresh_available` | — | **Does not map** (D7) — VAID standing is computed at verify time from backend state; nothing records when it was resolved |
| `expected.decision` / `http_status` / `outcome_class` | his `verdict` (receipt addition) | Transformation — fixture *expectation* fields vs an observed standing verdict; vocabularies are disjoint (ALLOW/allow vs valid/revoked/indeterminate) |

## 3. Receipt mapping

His receipt (`nti.wimse.interop/1` as implemented in `evidence.py`): top-level `signer_id`, `attempt_id`, `receipt_id`, `actor_act` (his addition); `receiver_observation` = `log_id`, `source_id`, `response_digest`, `recorded_at`, `observed_through`, `revoked_at`, `arrivals`, `submission_sealed`, plus his addition `verdict`.

### 3a. His fields → our side

| His field | Our counterpart | Class |
|---|---|---|
| `receiver_observation.arrivals` | fixture `arrivals_observed_count` | **Clean as a field** — integer arrival count both sides; provenance caveat is shared and stated by both (his: set by the harness; ours: the recorded dispatch count) |
| `actor_act` | `grant_chain` `act` claim | **Clean as a field** (see 2a); in his receipt it rides top-level, by reference, same as in his composition |
| `receipt_id` | native ledger `seq` + entry `hash` | Transformation — per-receipt UUID ↔ sequence number + hash-chain digest pair |
| `receiver_observation.recorded_at` | native ledger `ts` | Transformation — ISO 8601 ↔ unix seconds |
| `signer_id` (= child's `vaid_id`) | native ledger `actor` | Transformation — different identifier systems (delegation document id vs settling-agent id); against the *fixture* shape it does not map at all (R7) |
| `receiver_observation.verdict` | fixture `expected_assertion_status` / `outcome_class` | Transformation — observed standing (valid/revoked/indeterminate) vs the profile's graded outcomes (refuted/supported/unverified); no shared vocabulary |
| `attempt_id` | — | **Does not map** (R1) |
| `receiver_observation.source_id` | — | **Does not map** (R2) |
| `receiver_observation.observed_through` | — | **Does not map** (R3) |
| `receiver_observation.log_id` | — | **Does not map** (R4) |
| `receiver_observation.response_digest` | — | **Does not map** (R5) |
| `receiver_observation.revoked_at` | — (in `receiver_observation`) | **Does not map** (R6) |
| `receiver_observation.submission_sealed` | fixture `coverage_complete` | **Not clean** (R8) — partial analogs measuring different axes (state resolution vs path coverage) |

### 3b. Our fields → his side

| Our field | His counterpart | Class |
|---|---|---|
| `receiver_observation.protected_receiver_id` | — | **Does not map** (R9) |
| `receiver_observation.required_paths`, `observed_paths` | — | **Does not map** (R10) |
| `receiver_observation.arrival_log_digest` | — | **Does not map** (R5) — absent on his side by his own statement |
| `receiver_observation.observation_deadline_unix` | — | **Does not map** (R5) — absent on his side by his own statement |
| `receiver_observation.unsuppliable_fields` | — | **Does not map** (R11) |
| `receiver_observation.denied_at_unix`, `reason_code` | — | **Does not map** (R12) |
| `receiver_observation.non_wimse_source` | — | **Does not map** — a harness-provenance flag; his equivalent statement ("receipts are generated inside the example") lives in prose, not in the receipt |

## 4. The does-not-map list — the deliverable he asked for

Each entry: the field, which side lacks a counterpart, and the concrete consequence.

**Delegation**

- **D1 — `vaid_id` (his → ours).** The fixture identifies grants by token `jti`; nothing identifies a delegation *document*. Consequence: the profile cannot name the credential that governed an action; audit binds to token instances, not to a persistent signed document whose standing can change after issuance.
- **D2 — `parent_vaid` (his → ours).** No explicit parent field exists on our side; fixture lineage is implicit in `grant_chain` array order. Consequence: parent-referenced cascade revocation — revoke the parent and every child reads revoked — is inexpressible; our `status_list` revokes token ids one at a time.
- **D3 — `lineage_hash` (his → ours).** No counterpart. Consequence: no single digest commits to the parent:agent binding; chain integrity on our side is per-token signature only.
- **D4 — the `act` claim inside the signed artifact (his side lacks it).** VAID's signed document has no member for it; it travels by reference (audit record, result, receipt `actor_act`). Consequence — his own words, confirmed in code: a verifier holding only the signed child cannot confirm the WAG identity from it.
- **D5 — `root_spiffe_id` (his → ours).** The root's workload-identity (SVID) binding has no profile field; `trust_anchors.tda_jwks` names keys, not workload identities. Consequence: what anchors the delegator's authority — a verified SVID — cannot be stated in the fixture.
- **D6 — `aud` at the delegation layer (ours → his).** The VAID document has no audience member. Consequence: the delegation document itself carries no audience restriction; audience is enforced only when the WAG assertion is verified, and that enforcement is not bound into the child.
- **D7 — `trust_anchors.max_status_age_secs`, `clock_skew_secs`, `status_list.resolved_at_unix`, `refresh_available` (ours → his).** VAID defines no staleness bound on revocation status, no clock-skew tolerance, and no record of when status was resolved. Consequence: a consumer of the composition cannot state or check "this revocation view is at most N seconds old" — standing is whatever the backend says at verify time, with document `expires_at` as the only time bound.
- **D8 — `agent_class`, `version`, `tenant_id`, `trust_domain`, `sig_version` (his → ours).** No `decoded_claims` counterparts. Consequence: tenant binding — which his verifier checks (`ExpectedCaller.tenant_id`) — cannot be checked from the grant alone on our side; the fixture's `trust_anchors` has no expected-tenant field either.

**Receipt**

- **R1 — `attempt_id` (his → ours).** Neither the fixture nor our native ledger groups observations by execution attempt. Consequence: his pre- and post-revocation receipts share an `attempt_id` to bind them as *one attempt observed twice*; our shapes cannot express that binding — each entry stands alone.
- **R2 — `receiver_observation.source_id` (his → ours).** The fixture's `receiver_observation` names the receiver (`protected_receiver_id`) but never the source of the observed action; his `source_id` is the actor's `iss/sub`. Consequence: our observation cannot say *whose* arrivals were counted.
- **R3 — `receiver_observation.observed_through` (his → ours).** No counterpart. Consequence: which checker produced an observation (in his case the literal verifying function path) is unrecordable in our shape.
- **R4 — `receiver_observation.log_id` (his → ours).** Our nearest field, `arrival_log_digest`, is a digest over a log, not a log identifier — and in his implementation `log_id` is a fresh random UUID per receipt. Consequence: his `log_id` commits to nothing a second party can recompute; our digest has no home on his side (see R5). The two fields look adjacent and are different species.
- **R5 — `receiver_observation.arrival_log_digest` and `observation_deadline_unix` (ours → his; absent on his side by his own statement).** His `response_digest` is a digest over the observer's own inputs (`vaid_id | verdict | recorded_at`), not over an arrival log. Consequence: his receipt contains no commitment to an arrival set and no observation window; an arrivals count with no deadline and no log digest behind it cannot support a supported-grade zero-arrival claim — this is one of the two caps behind his own `unverified` prediction (§5).
- **R6 — `receiver_observation.revoked_at` (his → ours, inside the observation).** Our `receiver_observation` has no revocation member; our `status_list` sits at fixture level, keyed by `jti`. Consequence: withdrawal cannot be bound *against the receipt itself* in our shape — precisely the binding his schema was designed to make (his `evidence.py`: `revoked_at` inside the observation "lets a withdrawal be bound against a receipt rather than against a bare timestamp"). On our native side the gap is wider: no revocation mechanism exists at all.
- **R7 — `signer_id` against the fixture shape (his → ours).** His `signer_id` is the governing credential (the child's `vaid_id`). The fixture's `receiver_observation` is receiver-vantage only and has no signer field anywhere. (Our native ledger's `actor` is the analog — see §3a — but it identifies the settling agent, not a delegation document.)
- **R8 — `submission_sealed` ↔ `coverage_complete` (both sides, partial).** His boolean records whether the observer's revocation/lineage *state* was fully resolved; ours records whether *path coverage* was complete. Consequence, symmetric: our shape cannot encode "state lost → indeterminate" as a receipt property, and his cannot encode "paths incomplete." Each shape carries exactly one of the two failure axes an observation can fail on.
- **R9 — `receiver_observation.protected_receiver_id` (ours → his).** His receipt never names the protected receiver whose arrivals were counted; `signer_id` is the actor's credential. Consequence: receiver identity is implicit in who ran the harness — the receipt alone does not say which receiver's arrivals the count describes.
- **R10 — `receiver_observation.required_paths` / `observed_paths` (ours → his).** His `arrivals` is an undecomposed count. Consequence: path coverage is inexpressible — a count of 1 cannot distinguish "watched the direct path only" from "watched every path," the distinction our grade turns on.
- **R11 — `receiver_observation.unsuppliable_fields` (ours → his).** His receipt encodes gaps as null/absent values (`revoked_at: null`) without itemizing them in the receipt. Consequence: from his receipt alone, "known not revoked" and "not resolvable" are distinguishable only via `submission_sealed`, and only on the revocation axis; our shape names every gap in the record itself.
- **R12 — `receiver_observation.denied_at_unix` / `reason_code` (ours → his).** His verdict vocabulary (valid/revoked/indeterminate) has no denial event, timestamp, or reason code. Consequence: a refusal — a receiver-side denial at a time, for a reason — cannot be recorded in his receipt shape. (Noted with some symmetry: on our side these two fields were themselves unsuppliable from our record, §5 of the Dec-18 draft.)

## 5. His `unverified` prediction — our concurrence

Allan predicts his receipts would grade `unverified` on receiver observation under Theo's schema. From the field mapping, we concur, for named reasons: cast into the fixture shape, his receipt leaves `observation_deadline_unix` and `arrival_log_digest` unsuppliable (his own statement), its `arrivals` is harness-set rather than taken from an independent receiver log, and path coverage (`required_paths`/`observed_paths`) is unrecordable from it. Those are the same caps that graded our own example `unverified`. Stated precisely: this is a field-level analysis, not a validator run of a cast object — we did not fabricate a cast, since filling the fixture's required fields from his receipt would require inventing the very values at issue.

## 6. Basis

- His email: Gmail `1a29bee1e4276401` (2026-12-22T04:06Z), read in full.
- His code: `solara-associates/vaid` @ `9444dd1` — `examples/wag-vaid-interop/{README.md, demo.py, src/wag_vaid_interop/wag.py, compose.py, evidence.py}`, `python/vaid-mint/vaid_mint/document.py`. Read, not executed (§0).
- Our side: Dec-18 worked-example draft §§3/5 and the Dec-21 re-run receipt (schema `webMethodMan/wimse-delegation-interop-profile` @ `8287638c`, fixture schema SHA-256 `1836076d…`).

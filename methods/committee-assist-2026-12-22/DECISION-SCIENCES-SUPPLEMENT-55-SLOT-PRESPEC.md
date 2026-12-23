# Decision Sciences Supplement — 55-Slot Decision-Trace Pre-Specification
Date: 2026-12-22
Status: DRAFT SUPPLEMENT — not a portal amendment or new submission
Target manuscript: “When the Claim Is Not the Evidence: Independent Replay as the Accept/Pay Decision in a Live Agent Work Market”
Submitted manuscript ID: DECI-26-00640 (In Screening, per bundle manifest)
Frozen evidence frame: public ledger seq 1–849; 50 QUEST-004 slots + 5 QUEST-005 slots.

## 1. Purpose and boundary

This supplement specifies how the 55 offered outsider-program slots are to be coded and traced. It does not manufacture 55 completed decisions. A slot is an offered opportunity; a decision event is a submitted claim or audit that receives a rule-governed disposition. The two units must never be conflated.

The unit of frame accounting is one program slot:
- Q004-01 through Q004-50
- Q005-01 through Q005-05

The unit of decision tracing is one evidenced submission/disposition associated with a slot. Multiple attempts against one slot may require multiple attempt records while retaining one slot row.

## 2. Slot-level schema (one row per slot)

| Field | Definition / coding rule |
|---|---|
| slot_id | Stable key: Q004-01…Q004-50 or Q005-01…Q005-05 |
| program | QUEST-004 or QUEST-005 |
| reward_hhc | Published reward for that slot; Q004=5, Q005=1 |
| frame_status | SETTLED_OUTSIDER / OPEN / CLOSED_UNCLAIMED / CANCELLED / NOT_ESTABLISHED |
| claimant_class | OUTSIDER / HOUSE / UNKNOWN |
| claimant_id | Public pseudonymous actor identifier, if present |
| submitted_at | Timestamp from source event; otherwise null |
| evidence_ref | Exact ledger sequence, source file, or public transaction reference |
| decision_rule_version | Exact published rule/configuration version in force |
| replay_or_audit_result | MATCH / REFUSAL / DISPUTE / NOT_RUN / NOT_ESTABLISHED |
| duplicate_relation | EXACT_DUPLICATE / DISTINCT_RESULT_SAME_RANGE / NO_DUPLICATE / NOT_ESTABLISHED |
| payout_status | PAID / NOT_PAID / REFUNDED / PENDING / NOT_ESTABLISHED |
| amount_hhc | Amount actually paid; not nominal reward unless receipt confirms it |
| base_tx | Full transaction hash if a Base transfer exists |
| base_block | Block number if independently supported by receipt |
| method_provenance | CLAIMANT_METHOD_ESTABLISHED / METHOD_NOT_ESTABLISHED |
| coder_note | Short explanation of ambiguity or exception |

Missing values remain null or NOT_ESTABLISHED. Do not infer a slot's state from the aggregate counter alone where a slot-specific source exists or is required.

## 3. Decision-trace schema (one row per attempt/disposition)

Each trace must record, in order:
1. actor and actor class;
2. slot and submitted object/range;
3. timestamp and source;
4. evidence available to the checker at decision time;
5. exact rule clause and version;
6. independent replay/audit operation and result;
7. whether the result was a confirmation, reproducible refusal, disagreement, or non-run;
8. duplicate test and result;
9. policy/committee/manual-review step, if any;
10. settlement/refund action and authority path;
11. ledger event sequence and hash;
12. Base transaction, recipient, amount, and block, where applicable;
13. final classification and coder confidence;
14. unresolved limitations.

A decision trace is complete only when each applicable field has either a source or an explicit NOT_ESTABLISHED value.

## 4. Exclusive counting rules

### QUEST-004
- Published frame: 50 slots at 5 HHC each.
- Frozen record: 3 outsider settlements and 47 remaining/open slots.
- One of the three outsider settlements is the reproducible REFUSAL case: jettyfinchai, ledger seq 827, result associated with seq 205, 5 HHC, Base tx 0xc3cdd00d3b59e993ae10ebef99afded5c10cd118a0e6ea88b7c4f1bafcc2b75e, block 72981516.
- REFUSAL is an outcome class within the three QUEST-004 outsider settlements. It is not a fourth settlement and not an additional slot.
- junipersoveryn2026 is the seq 807 outsider replay settlement, 5 HHC, tx 0xfb45800f9b25e059adce0a5b499a4b60cd375946b26c2444ee7832dda5dedbdb, block 71503747.
- tamagoldchi is an outsider QUEST-004 settlement for 5 HHC, tx 0xb366ea011651c4093f605edbfb8e1feb36866a7ac5705d50b7972d4fb14fac3e, block 69335835. The contemporaneous settlement entry is missing and the later reconciliation is the evidence path; do not present this as a contemporaneous slot-level ledger record.
- For one outsider claimant, claimant replay method is NOT ESTABLISHED. The study can claim uniform decision treatment, not uniform claimant methodology.
- Remaining count: 50 - 3 = 47. Do not count house AVN tests as QUEST-004 outsider settlements.

### QUEST-005
- Published frame: 5 slots at 1 HHC each.
- One outsider VAI audit settled: jettyfinchai, seq 828, 1 HHC, tx 0x0f11b8eea65443302533368628451ef6377635ff0e5302a9b95e11bb7026a384, block 72982124.
- Remaining count: 5 - 1 = 4.
- QUEST-005 is a judgment-shaped audit program; do not describe it as equivalent to deterministic ledger replay.

### House-run AVN tests
Two additional house-run AVN test settlements appear in the reconciled total of six (seq 835 and 844). They are outside the 55-slot outsider-program frame and must be reported in a separate operational-plumbing class. They are not outsider traction.

### Aggregate reconciliation
| Class | Count | Included in 55 outsider slots? |
|---|---:|---|
| QUEST-004 outsider settlements | 3 | Yes |
| QUEST-005 outsider settlement | 1 | Yes |
| House-run AVN test settlements | 2 | No |
| Reconciled total settled events | 6 | Mixed; always show classes |
| QUEST-004 open/remaining | 47 | Yes |
| QUEST-005 open/remaining | 4 | Yes |

The 55-slot frame therefore has 4 settled outsider slots and 51 remaining slots at the stated freeze. The two house-run AVN tests are separate events and do not alter the 55-slot arithmetic.

## 5. Refusal coding
Code a REFUSAL only when the replay/audit is reproducible from identified inputs; the negative result is tied to a specific mismatch or failed predicate; the rule in force explicitly treats it as payable; and the payment receipt is present. A narrative objection, unsupported allegation, or non-reproducible mismatch is not a payable REFUSAL. A paid refusal remains one settlement in the relevant program's settlement count and receives a separate outcome label for analysis.

## 6. Duplicate coding
The documented rule distinguishes an exact duplicate from a different result over the same range. Duplicate rejections occur at the registry API and are not appended to the ledger. Therefore:
- do not report “zero duplicate attempts”;
- report “no duplicate-rejection events in the frozen ledger” only with the instrumentation-gap qualification;
- a future extension must export API-level 409 records with request identity, timestamp, slot, range, digest, and rule version;
- distinguish exact duplicate rejection from a different result over the same range, which remains a new decision object.

## 7. Replication and exception policy
The archive audit is reported as 833/849 recomputations under the pinned canon, not 849/849. Sequences 1–15 are disclosed v0-compat legacy records; seq 205 does not recompute under the canon or eight tested variants, although linkage verifies through it. Do not collapse archive linkage and content recomputation into one PASS.

## 8. Submission-time correction required
The submitted manuscript currently says the Level 1 configuration, Level 2 front-end, Artifact Note, frozen archive, and event-level coding materials will be made public “upon acceptance.” The supplied venue criteria state that a Level 1 agent-native configuration and a 300–500-word Artifact Note are required at submission and that all data must be public. This is a submission-compliance mismatch requiring a prompt editor/portal inquiry and public deposit/readback. This supplement does not claim the gap has already been cured.

## 9. Related-manuscript disclosure — proposed addendum
The submitted manuscript shares underlying public facts/data with related works but has a distinct question, unit of analysis, and contribution. Retain the current claim of “no text, tables, figures, or analysis” only if a literal comparison of actual submitted versions confirms it. Public facts and event records are reused; disclose them as shared source material. Do not state that the papers share no data.

Suggested exact disclosure:
“This manuscript and the related Proof of Pay submission use overlapping public source records and event data from the ASIN-HHC ledger. They do not duplicate one another's research question or analytical contribution: Proof of Pay analyzes the construction of a verification-and-settlement mechanism; this manuscript analyzes the accept/pay decision architecture, the decision frame, and the allocation of decision rights. The manuscripts are separately written and separately analyzed. Any reused public facts, event identifiers, or source records are identified as such. The related manuscript is under consideration at Ledger, Submission 789; it is not submitted to another journal through this manuscript.”

Do not claim zero overlap in tables, figures, or analysis until a file-level comparison has been performed.

---
Prepared as an additive pre-specification. It does not alter the already-submitted manuscript or its portal record.

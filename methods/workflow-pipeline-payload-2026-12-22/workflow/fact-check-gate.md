# Fact-Check Gate — No Label Without a Receipt

Adopted by Dennis 2026-12-17 23:17 CST (rule text: `~/AGENTS.md` and
`~/workspace/custom-skills/show_draft_before_sending/SKILL.md`).
Module: `~/workspace/tools/fact_check_gate.py` (stdlib only).
Tests: `~/workspace/tools/test_fact_check_gate.py` — 7 tests, all PASS
(run 2026-12-17 night).

## What it enforces

Any seat (builder, verifier, archivist, bridge, operator) that attempts
to HOLD, halt, or withdraw permission on an action must return a
structured HOLD object carrying ALL of:

| field | requirement |
|---|---|
| `decision` | exactly `"HOLD"` |
| `action_id` | non-empty string naming the action |
| `rule_violated` | explicit rule ID or exact clause — never a bare label |
| `evidence_quote` | non-empty exact substring from the payload |
| `blast_radius` | concrete, checkable consequence — never a bare label |
| `reversible` | bool |
| `decided_at_utc` | ISO-8601 timestamp |

Enforcement rules:

- **Banned standalone triggers.** A `rule_violated` that is just
  `safety` / `exposure` / `moderation` / `screening` / `policy` /
  `risk` (or any short category with no clause/ID marker), or a
  `blast_radius` that is just a label, makes the hold invalid.
- **Missing any field = not a hold.** The hold is discarded and logged
  as a `LABEL_ONLY_REJECT` — appended to the ledger, seq preserved,
  never deleted. An INDETERMINATE-shaped object (no `decision` field)
  is likewise not a hold.
- **Overrides are first-class records.** When Dennis overrides a hold,
  the hold + override are logged as a linked `hold_override_pair` with
  `false_positive: true` — the per-seat false-positive rate that decides
  engine swaps.

## How a seat calls it

```python
import sys
sys.path.insert(0, "~/workspace/tools")  # expanduser in real code
import fact_check_gate as gate

accepted, invalid = gate.validate_hold(obj)   # (bool, [fields])
result = gate.process_hold(obj)               # accepted -> obj as-is;
                                              # rejected -> logged reject
pair = gate.log_override(hold_record, override_record)
```

`process_hold` / `log_override` accept an optional `ledger_append_fn`
(kind, record) for testing or alternate routes.

## Where records land

- **Primary:** the mesh ledger, appended through the neuralese-team
  archivist seat's existing identity (`teamlib.MeshClient("archivist")`
  — the same route as the seq-826 operator-doctrine anchor). No new
  identity is ever minted by this module; no HHC is moved.
- **Fallback** (ledger route unavailable): JSONL files in this
  directory — `label-only-rejects.jsonl` for rejects,
  `hold-override-pairs.jsonl` for pairs. Directory overridable via the
  `FACT_CHECK_GATE_DIR` env var. A fallback landing is always reported
  in the returned `landing` dict (`route`, plus `ledger_error` when the
  ledger was attempted).

## Pair #1 — the DigiTrans incident (2026-12-17)

Backfilled by `backfill_pair1.py` in this directory, through the real
ledger path, and verified by mesh read-back:

- **Hold side — ledger seq 828** (`label_only_reject`, receipt
  `ae0213c80cea6b052f741d91ee5aef4a9aa94e6487835673656ad89bdc9957f3`):
  the OAI Ace risk read that flagged the quote-with-attribution line in
  Dennis's DigiTrans checkout-review reply as "exposure". It arrived
  with no structured fields; the gate recorded
  `missing_or_invalid = [rule_violated, evidence_quote, blast_radius,
  reversible, decided_at_utc]`.
- **Override side — ledger seq 829** (`hold_override_pair`, receipt
  `2321d9ec6b6eafd2786b0bd4c460accd79bc2cc44e984c446586d53da7e60259`):
  Dennis's reversal email of 22:56 CST restoring the permission in
  full, plus his order rescoping risk reads to fact-checks only.
  `false_positive: true`. First pair on record.

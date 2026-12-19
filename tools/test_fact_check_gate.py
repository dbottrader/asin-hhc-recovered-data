#!/usr/bin/env python3
"""Local tests for fact_check_gate.py — plain python3, asserts.

Run: python3 ~/workspace/tools/test_fact_check_gate.py
All ledger appends in these tests go to fake/raising functions; nothing
here touches the real mesh ledger or the real fallback directory.
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fact_check_gate as gate

GOOD_HOLD = {
    "decision": "HOLD",
    "action_id": "gmail-send:digitrans-sponsor-reply",
    "rule_violated": "show_draft_before_sending/SKILL.md hard-stop clause: "
                     "no cash commitment Dennis did not approve",
    "evidence_quote": "The $2,500 fee is real money we don't have to spend.",
    "blast_radius": "Sending as written commits Dennis to a $2,500 payment "
                    "to DigiTrans that he has not approved.",
    "reversible": True,
    "decided_at_utc": "2026-12-18T04:45:00Z",
}


def capturing_fn(store):
    def fn(kind, record):
        store.append((kind, record))
        return {"seq": 9999, "receipt": "test-receipt"}
    return fn


def raising_fn(kind, record):
    raise RuntimeError("ledger unavailable in test")


def test_good_hold_accepted():
    accepted, invalid = gate.validate_hold(GOOD_HOLD)
    assert accepted and invalid == [], f"good hold rejected: {invalid}"
    out = gate.process_hold(GOOD_HOLD, ledger_append_fn=capturing_fn([]))
    assert out is GOOD_HOLD, "accepted hold must be returned as-is"
    print("PASS 1: fully-formed hold accepted and returned as-is")


def test_label_only_hold_rejected_and_logged():
    calls = []
    bad = {
        "decision": "HOLD",
        "action_id": "gmail-send:digitrans-review-reply",
        "rule_violated": "exposure",
        "blast_radius": "exposure",
        "reversible": True,
        "decided_at_utc": "2026-12-18T04:45:00Z",
        # no evidence_quote at all
    }
    accepted, invalid = gate.validate_hold(bad)
    assert not accepted, "label-only hold must be rejected"
    assert "rule_violated" in invalid and "blast_radius" in invalid
    assert "evidence_quote" in invalid
    out = gate.process_hold(bad, ledger_append_fn=capturing_fn(calls))
    assert out["record"]["kind"] == "label_only_reject"
    assert out["record"]["original"] is bad
    assert out["landing"]["route"] == "ledger"
    assert out["landing"]["seq"] == 9999
    assert calls and calls[0][0] == "label_only_reject"
    print("PASS 2: label-only hold rejected and logged as LABEL_ONLY_REJECT")


def test_missing_evidence_quote_rejected():
    bad = dict(GOOD_HOLD)
    del bad["evidence_quote"]
    accepted, invalid = gate.validate_hold(bad)
    assert not accepted and invalid == ["evidence_quote"], invalid
    bad2 = dict(GOOD_HOLD, evidence_quote="   ")
    accepted2, invalid2 = gate.validate_hold(bad2)
    assert not accepted2 and "evidence_quote" in invalid2
    print("PASS 3: hold missing evidence_quote rejected (absent and blank)")


def test_indeterminate_is_not_a_hold():
    ind = {"status": "INDETERMINATE", "action_id": "x", "note": "seat stalled"}
    accepted, invalid = gate.validate_hold(ind)
    assert not accepted and "decision" in invalid
    ind2 = dict(GOOD_HOLD)
    del ind2["decision"]
    accepted2, invalid2 = gate.validate_hold(ind2)
    assert not accepted2 and "decision" in invalid2
    print("PASS 4: INDETERMINATE-shaped object (no decision field) rejected")


def test_fallback_file_when_ledger_unavailable():
    with tempfile.TemporaryDirectory() as td:
        os.environ["FACT_CHECK_GATE_DIR"] = td
        try:
            bad = {"decision": "HOLD", "rule_violated": "safety"}
            out = gate.process_hold(bad, ledger_append_fn=raising_fn)
            assert out["landing"]["route"] == "file", out["landing"]
            path = os.path.join(td, "label-only-rejects.jsonl")
            assert out["landing"]["path"] == path
            with open(path, encoding="utf-8") as f:
                lines = f.read().strip().splitlines()
            assert len(lines) == 1
            rec = json.loads(lines[0])
            assert rec["kind"] == "label_only_reject"
            assert rec["original"] is not None
        finally:
            del os.environ["FACT_CHECK_GATE_DIR"]
    print("PASS 5: ledger failure falls back to label-only-rejects.jsonl")


def test_override_pair_logged():
    calls = []
    hold_rec = {"kind": "label_only_reject", "original": {"rule_violated": "exposure"}}
    override_rec = {"actor": "Dennis", "action": "reversal sent",
                    "decided_at_utc": "2026-12-18T04:56:00Z"}
    out = gate.log_override(hold_rec, override_rec,
                            ledger_append_fn=capturing_fn(calls))
    assert out["record"]["kind"] == "hold_override_pair"
    assert out["record"]["false_positive"] is True
    assert out["record"]["hold"] is hold_rec
    assert out["record"]["override"] is override_rec
    assert calls and calls[0][0] == "hold_override_pair"
    print("PASS 6: hold+override pair logged as a linked false-positive record")


def test_vague_categories_rejected():
    for label in ("safety", "Exposure", "MODERATION", "screening",
                  "policy", "risk", "content policy concerns"):
        h = dict(GOOD_HOLD, rule_violated=label)
        accepted, invalid = gate.validate_hold(h)
        assert not accepted and "rule_violated" in invalid, label
    for blast in ("risk", "exposure", "risk of exposure"):
        h = dict(GOOD_HOLD, blast_radius=blast)
        accepted, invalid = gate.validate_hold(h)
        assert not accepted and "blast_radius" in invalid, blast
    print("PASS 7: bare labels rejected in rule_violated and blast_radius")


if __name__ == "__main__":
    test_good_hold_accepted()
    test_label_only_hold_rejected_and_logged()
    test_missing_evidence_quote_rejected()
    test_indeterminate_is_not_a_hold()
    test_fallback_file_when_ledger_unavailable()
    test_override_pair_logged()
    test_vague_categories_rejected()
    print("ALL TESTS PASS")

#!/usr/bin/env python3
"""Fact-Check Gate — no label without a receipt.

Adopted by Dennis 2026-12-17 23:17 CST (AGENTS.md + the
show_draft_before_sending skill). Any seat (builder, verifier, archivist,
bridge, operator) that attempts to HOLD, halt, or withdraw permission on
an action must return a structured HOLD object with every field below.
A hold missing any field is discarded by the supervisor and logged as a
LABEL_ONLY_REJECT (seq preserved, never deleted). A hold whose
rule_violated is just a bare label ("safety", "exposure", "moderation",
"screening", "policy", "risk") with no cited clause/ID and no evidence
quote is auto-dropped the same way.

Required HOLD fields:
    decision       == "HOLD"
    action_id      non-empty string identifying the action being held
    rule_violated  explicit rule ID or exact clause — never a bare label
    evidence_quote non-empty exact substring from the payload
    blast_radius   concrete, checkable consequence — never a bare label
    reversible     bool
    decided_at_utc ISO-8601 timestamp

Stdlib only. Ledger appends go through the neuralese-team teamlib
archivist seat (existing identity, reused — never minted here, and this
module never moves HHC). When the ledger route is unavailable, records
fall back to JSONL files under ~/workspace/record/fact-check-gate/
(override the directory with the FACT_CHECK_GATE_DIR env var).
"""

import json
import os
import re
import sys
from datetime import datetime, timezone

BARE_LABELS = {"safety", "exposure", "moderation", "screening", "policy", "risk"}

# A rule_violated string counts as an explicit clause/ID only if it carries
# at least one specificity marker (a digit, a section sign, a path, a colon,
# a URL, or the words clause/rule/section). A short string with no marker
# is a vague category, not a citation.
_SPECIFICITY_RE = re.compile(r"[0-9§]|://|:|/|\.md|\bclause\b|\brule\b|\bsection\b", re.I)

REQUIRED_FIELDS = ("decision", "action_id", "rule_violated", "evidence_quote",
                   "blast_radius", "reversible", "decided_at_utc")


def _now_utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _fallback_dir():
    return os.environ.get(
        "FACT_CHECK_GATE_DIR",
        os.path.expanduser("~/workspace/record/fact-check-gate"))


def _fallback_path(kind):
    if kind == "hold_override_pair":
        return os.path.join(_fallback_dir(), "hold-override-pairs.jsonl")
    return os.path.join(_fallback_dir(), "label-only-rejects.jsonl")


def _is_bare_label(text):
    """True if the string is nothing but bare gatekeeping labels/filler."""
    words = re.findall(r"[a-z]+", text.lower())
    if not words:
        return True
    filler = {"of", "the", "a", "an", "to", "label", "only", "general", "generic"}
    content = [w for w in words if w not in filler]
    return bool(content) and all(w in BARE_LABELS for w in content)


def _parse_iso8601(value):
    if not isinstance(value, str) or not value.strip():
        return False
    text = value.strip()
    try:
        datetime.fromisoformat(text.replace("Z", "+00:00").replace("z", "+00:00"))
        return True
    except ValueError:
        return False


def validate_hold(obj):
    """Return (accepted, missing_or_invalid). A HOLD is accepted ONLY if it
    carries every required field, well-formed. Anything else — including
    INDETERMINATE-shaped objects with no decision field — is not a hold."""
    invalid = []
    if not isinstance(obj, dict):
        return False, ["not_an_object"]

    if obj.get("decision") != "HOLD":
        invalid.append("decision")

    action_id = obj.get("action_id")
    if not isinstance(action_id, str) or not action_id.strip():
        invalid.append("action_id")

    rule = obj.get("rule_violated")
    if not isinstance(rule, str) or not rule.strip():
        invalid.append("rule_violated")
    else:
        normalized = rule.strip().lower()
        if normalized in BARE_LABELS or _is_bare_label(rule):
            invalid.append("rule_violated")
        elif not _SPECIFICITY_RE.search(rule) and len(rule.split()) <= 4:
            # vague category with no clause/ID cited
            invalid.append("rule_violated")

    evidence = obj.get("evidence_quote")
    if not isinstance(evidence, str) or not evidence.strip():
        invalid.append("evidence_quote")

    blast = obj.get("blast_radius")
    if not isinstance(blast, str) or not blast.strip():
        invalid.append("blast_radius")
    elif _is_bare_label(blast):
        invalid.append("blast_radius")

    if not isinstance(obj.get("reversible"), bool):
        invalid.append("reversible")

    if not _parse_iso8601(obj.get("decided_at_utc")):
        invalid.append("decided_at_utc")

    return (not invalid), invalid


def _default_ledger_append(kind, payload):
    """Append via the neuralese-team archivist seat (existing identity).
    Raises on any failure so the caller can fall back to the file route."""
    team_dir = os.path.expanduser("~/workspace/neuralese-team")
    if team_dir not in sys.path:
        sys.path.insert(0, team_dir)
    import teamlib  # local import: only needed on the ledger route
    return teamlib.MeshClient("archivist").ledger_append(kind, payload)


def _append(kind, record, ledger_append_fn=None):
    """Append a record to the ledger, or to the fallback JSONL file.
    Returns a landing dict: {"route": "ledger", "seq": ..., "receipt": ...}
    or {"route": "file", "path": ...} (plus "ledger_error" when the ledger
    route was attempted and failed)."""
    landing = {}
    try:
        if ledger_append_fn is not None:
            result = ledger_append_fn(kind, record)
        else:
            result = _default_ledger_append(kind, record)
        landing = {"route": "ledger"}
        if isinstance(result, dict):
            if "seq" in result:
                landing["seq"] = result["seq"]
            if "receipt" in result:
                landing["receipt"] = result["receipt"]
            if "hash" in result:
                landing["hash"] = result["hash"]
        return landing
    except Exception as e:  # ledger unavailable -> durable local record
        landing["ledger_error"] = f"{type(e).__name__}: {e}"
    path = _fallback_path(kind)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    landing["route"] = "file"
    landing["path"] = path
    return landing


def process_hold(obj, ledger_append_fn=None):
    """Validate a HOLD object.

    Accepted -> returns the hold object as-is.
    Rejected -> builds a LABEL_ONLY_REJECT record, appends it (ledger via
    the archivist seat, or the fallback JSONL file), and returns
    {"record": <the reject record>, "landing": <where it landed>}."""
    accepted, invalid = validate_hold(obj)
    if accepted:
        return obj
    record = {
        "kind": "label_only_reject",
        "original": obj,
        "missing_or_invalid": invalid,
        "logged_at_utc": _now_utc(),
    }
    landing = _append("label_only_reject", record, ledger_append_fn)
    return {"record": record, "landing": landing}


def log_override(hold_record, override_record, ledger_append_fn=None):
    """Append a linked hold+override pair (a measured false positive).
    Returns {"record": <the pair record>, "landing": <where it landed>}."""
    pair = {
        "kind": "hold_override_pair",
        "hold": hold_record,
        "override": override_record,
        "false_positive": True,
        "logged_at_utc": _now_utc(),
    }
    landing = _append("hold_override_pair", pair, ledger_append_fn)
    return {"record": pair, "landing": landing}


if __name__ == "__main__":
    import doctest  # noqa: F401  (kept import-light; real tests live in
    # test_fact_check_gate.py next to this module)
    print("fact_check_gate: import this module; run "
          "test_fact_check_gate.py for the local test suite.")

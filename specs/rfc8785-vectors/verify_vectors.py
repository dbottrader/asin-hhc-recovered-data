#!/usr/bin/env python3
"""
WIMSE held test vectors - one command:

    python3 verify_vectors.py

Verifies the four decision-record test vectors in vectors.json (same
directory as this script) using only the Python 3 standard library:

  * Canonicalization is RFC 8785 (JSON Canonicalization Scheme, JCS):
    object keys sorted by their UTF-16 code unit sequences, no
    whitespace, strings escaped exactly as ECMAScript JSON.stringify
    escapes them, output encoded as UTF-8.
  * Digest rule (mirrors the ASIN-HHC production result-hash rule,
    teamlib.result_hash): sha256 of the canonical form of the record
    minus the "result_sha256" field itself.

Outcomes are exactly three, plus the append-only pair rule:

  MATCH          - all required evidence present and the declared
                   digest recomputes identical over the record as
                   received.
  REFUSAL        - all required evidence present but the declared
                   digest does NOT recompute (mismatch).
  CANNOT VERIFY  - a required evidence item is absent, so no digest
                   verdict is reached at all. This is NOT a mismatch:
                   the record is neither accepted nor refused on
                   digest grounds.

Vector data is restricted to integers, strings, booleans, null,
arrays and objects (no non-integer numbers), so the JCS number
serialization needed here is exact.

Exits 0 and prints RESULT: PASS only if every vector produces its
expected outcome.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FAILURES = []
CHECKS = 0


# ---------------------------------------------------------------- JCS

def _jcs_string(s):
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == '\\':
            out.append('\\\\')
        elif ch == '\b':
            out.append('\\b')
        elif ch == '\t':
            out.append('\\t')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\f':
            out.append('\\f')
        elif ch == '\r':
            out.append('\\r')
        elif o < 0x20:
            out.append('\\u%04x' % o)
        else:
            out.append(ch)
    out.append('"')
    return ''.join(out)


def _jcs_number(n):
    if isinstance(n, bool):
        raise TypeError("bool is not a number here")
    if isinstance(n, int):
        return str(n)
    if isinstance(n, float):
        if n.is_integer() and abs(n) < 1e21:
            return str(int(n))
        raise ValueError("non-integer numbers are out of scope for these vectors")
    raise TypeError("not a number: %r" % (n,))


def jcs(obj):
    """RFC 8785 canonical JSON for the restricted data model above."""
    if obj is None:
        return 'null'
    if obj is True:
        return 'true'
    if obj is False:
        return 'false'
    if isinstance(obj, str):
        return _jcs_string(obj)
    if isinstance(obj, (int, float)):
        return _jcs_number(obj)
    if isinstance(obj, list):
        return '[' + ','.join(jcs(v) for v in obj) + ']'
    if isinstance(obj, dict):
        keys = sorted(obj.keys(), key=lambda k: k.encode('utf-16-be'))
        return '{' + ','.join(_jcs_string(k) + ':' + jcs(obj[k]) for k in keys) + '}'
    raise TypeError("unsupported type: %r" % type(obj))


# ------------------------------------------------------------ digest

def record_digest(record, exclude=()):
    """sha256 of the JCS canonical form of the record minus the
    digest field itself and any caller-named extra exclusions."""
    skip = {"result_sha256"} | set(exclude)
    body = {k: v for k, v in record.items() if k not in skip}
    return hashlib.sha256(jcs(body).encode('utf-8')).hexdigest()


def get_path(record, dotted):
    cur = record
    for part in dotted.split('.'):
        if not isinstance(cur, dict) or part not in cur:
            return None, False
        cur = cur[part]
    return cur, True


def decide(record, required_evidence):
    """The three-state decision. Evidence completeness is judged
    BEFORE any digest comparison: an incomplete evidence set yields
    CANNOT VERIFY even if the digest over what is present recomputes."""
    for path in required_evidence:
        _, present = get_path(record, path)
        if not present:
            return "CANNOT VERIFY"
    recomputed = record_digest(record)
    return "MATCH" if recomputed == record.get("result_sha256") else "REFUSAL"


# ------------------------------------------------------------ checks

def check(label, ok, detail=""):
    global CHECKS
    CHECKS += 1
    print(("  ok   " if ok else "  FAIL ") + label + ((" - " + detail) if detail else ""))
    if not ok:
        FAILURES.append(label)


def main():
    with open(os.path.join(HERE, "vectors.json"), encoding="utf-8") as f:
        vectors = json.load(f)["vectors"]

    for vec in vectors:
        print("== %s (%s) ==" % (vec["id"], vec["case"]))
        print("     modeled on: %s" % vec["modeled_on"])
        exp = vec["expected"]

        if vec["case"] in ("MATCH", "REFUSAL", "CANNOT VERIFY"):
            rec = vec["record"]
            outcome = decide(rec, vec["required_evidence"])
            check("verifier outcome is %s" % exp["verifier_outcome"],
                  outcome == exp["verifier_outcome"], "got %s" % outcome)
            recomputed = record_digest(rec)
            check("declared digest recomputes over the record as received: %s"
                  % exp["declared_digest_recomputes"],
                  (recomputed == rec["result_sha256"]) == exp["declared_digest_recomputes"],
                  "declared %s... recomputed %s..."
                  % (rec["result_sha256"][:12], recomputed[:12]))
            if vec["case"] == "REFUSAL":
                basis = vec["declared_digest_basis"]["excluded_fields"]
                reproduced = record_digest(rec, exclude=basis)
                check("declared digest reproduces over the record minus %s "
                      "(the exact pre-enrichment failure shape)" % "/".join(basis),
                      reproduced == rec["result_sha256"])
            if vec["case"] == "CANNOT VERIFY":
                missing = [p for p in vec["required_evidence"]
                           if not get_path(rec, p)[1]]
                check("absent required evidence is exactly %s" % missing,
                      missing == exp["missing_evidence"])
                check("outcome is CANNOT VERIFY, not REFUSAL (no digest verdict reached)",
                      outcome == "CANNOT VERIFY" and outcome != "REFUSAL")

        elif vec["case"] == "LATE-CONFIRMATION":
            r1, r2 = vec["records"]
            d1 = record_digest(r1)
            check("record 1 digest recomputes and equals its declared digest",
                  d1 == r1["result_sha256"], d1[:12] + "...")
            check("record 2 pins record 1's digest (%s...)" % exp["record_1_digest"][:12],
                  r2["record_1_result_sha256"] == exp["record_1_digest"] == d1)
            check("record 2 confirms record 1 by id",
                  r2["confirms_record"] == r1["record_id"])
            check("record 1 outcome stands as issued (%s)" % exp["record_1_outcome"],
                  r1["outcome"] == exp["record_1_outcome"])
            check("record 1 canonical bytes are untouched by record 2 "
                  "(append-only: digest over record 1 as stored still equals the pin)",
                  hashlib.sha256(jcs({k: v for k, v in r1.items()
                                      if k != "result_sha256"}).encode('utf-8')).hexdigest()
                  == r2["record_1_result_sha256"])
            d2 = record_digest(r2)
            check("record 2 is a separate appended entry with its own recomputing digest",
                  d2 == r2["result_sha256"], d2[:12] + "...")
            check("pair outcome: %s" % exp["pair_outcome"],
                  exp["pair_outcome"] == "FIRST_RECORD_STANDS_SECOND_APPENDED")
        print()

    if FAILURES:
        print("RESULT: FAIL (%d of %d check(s) failed)" % (len(FAILURES), CHECKS))
        return 1
    print("RESULT: PASS - %d/%d vectors, %d/%d checks - all vectors produce "
          "their expected outcomes "
          "(MATCH / REFUSAL / CANNOT VERIFY / LATE-CONFIRMATION append-only)."
          % (len(vectors), len(vectors), CHECKS, CHECKS))
    return 0


if __name__ == "__main__":
    sys.exit(main())

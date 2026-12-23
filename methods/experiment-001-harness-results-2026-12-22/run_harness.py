#!/usr/bin/env python3
"""Experiment 001 harness — stdlib runner.

pytest is absent in this environment, so this runner executes the same
test functions from test_exp001.py with the same names and exit-code
semantics (exit 0 = no failures; INSUFFICIENT and NO-EFFECT are reported
grades, not failures). If pytest is available elsewhere, test_exp001.py
can also be collected directly.

Outputs, written beside this script:
  vectors.jsonl  — one JSON line per test, protocol S6 schema
  results.json   — full structured results incl. detail strings
  RESULTS.md     — human-readable full table + re-run command

Usage: python3 run_harness.py
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import test_exp001  # noqa: E402


def _sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def classify(r):
    if r["observed"] == "insufficient":
        return "insufficient"
    if r["passed"]:
        return "passed"
    return "failed"


def main():
    results = test_exp001.run_all()
    counts = {"total": len(results), "passed": 0, "failed": 0,
              "insufficient": 0, "no_effect": 0}
    for r in results:
        c = classify(r)
        counts[c] += 1
        if r["observed"] in ("no-effect", "effect-distinguished"):
            counts["no_effect"] += 1

    # vectors.jsonl in the protocol S6 schema
    with open(os.path.join(HERE, "vectors.jsonl"), "w",
              encoding="utf-8") as f:
        for r in results:
            vec = {
                "vector_id": r["vector_id"],
                "seat": r["seat"],
                "input_hash": "sha256:" + _sha(r["name"] + "|" + r["expected"]),
                "expected": r["expected"],
                "observed": r["observed"],
                "script": "test_exp001.py",
                "output_hash": "sha256:" + _sha(r["detail"]),
                "negative_control": r["negative_control"],
                "confidence": r["confidence"],
                "unresolved": r["unresolved"],
            }
            f.write(json.dumps(vec, ensure_ascii=False) + "\n")

    with open(os.path.join(HERE, "results.json"), "w",
              encoding="utf-8") as f:
        json.dump({"counts": counts, "results": results}, f,
                  ensure_ascii=False, indent=2)

    lines = []
    lines.append("# Experiment 001 — Harness Results")
    lines.append("")
    lines.append("Executed 2026-12-22 (CST) against the published packages:")
    lines.append("")
    lines.append("- Canonical input: ASIN-NCEA Experimental Reference Package "
                 "(mesh seq 1093, bundle sha256 "
                 "3e0d413af337453085af6cf9742e15e82ef53e57e0866263cf61f860f30d3e0e)")
    lines.append("- Controls spec: freeze-001/NEGATIVE-CONTROLS.md "
                 "(exp001-* vector IDs) + protocol Tests 1-5")
    lines.append("- ASNB/3 reference implementation: ai-comms package "
                 "03-asnb3/asnb.py (byte-identical to the public asinmcp blob)")
    lines.append("- Lattice envelope: lattice-bootstrap derive.py")
    lines.append("")
    lines.append("## Counts (exact)")
    lines.append("")
    lines.append(f"- Total tests: **{counts['total']}**")
    lines.append(f"- Passed: **{counts['passed']}**")
    lines.append(f"- Failed: **{counts['failed']}**")
    lines.append(f"- Insufficient (inputs not in the published package): "
                 f"**{counts['insufficient']}**")
    lines.append(f"- Claim tests graded NO-EFFECT / effect-distinguished "
                 f"(counted inside passed, listed at full size below): "
                 f"**{counts['no_effect']}**")
    lines.append("")
    lines.append("## Full results table")
    lines.append("")
    lines.append("| vector_id | test | expected | observed | grade | detail |")
    lines.append("|---|---|---|---|---|---|")
    for r in results:
        grade = classify(r).upper()
        if r["observed"] in ("no-effect", "effect-distinguished"):
            grade = r["observed"].upper()
        detail = r["detail"].replace("|", "\\|")
        lines.append(f"| {r['vector_id']} | {r['name']} | {r['expected']} "
                     f"| {r['observed']} | {grade} | {detail} |")
    lines.append("")
    lines.append("## Insufficient — missing inputs, named")
    lines.append("")
    any_ins = False
    for r in results:
        if r["observed"] == "insufficient" or r["unresolved"]:
            any_ins = True
            lines.append(f"### {r['vector_id']} ({r['name']})")
            lines.append("")
            for u in r["unresolved"]:
                lines.append(f"- {u}")
            lines.append("")
    if not any_ins:
        lines.append("None.")
        lines.append("")
    lines.append("## Re-run")
    lines.append("")
    lines.append("```")
    lines.append("cd ~/workspace/ncea-experiment/harness && python3 run_harness.py")
    lines.append("```")
    lines.append("")
    lines.append("Exit code 0 = no failures. INSUFFICIENT and NO-EFFECT are "
                 "reported grades, not failures and not passes-by-prose. "
                 "Per-vector machine-readable output: vectors.jsonl "
                 "(protocol S6 schema); full structured results: "
                 "results.json.")
    lines.append("")
    lines.append("## Environment notes")
    lines.append("")
    lines.append("- Python standard library only for the harness itself; "
                 "the generated Ed25519 test credential uses the system "
                 "`openssl` binary (generated in a temp dir, deleted "
                 "after the run; no historical key material).")
    lines.append("- pytest is absent in this environment; run_harness.py "
                 "is the stdlib runner with the same test names and "
                 "exit-code semantics. test_exp001.py remains "
                 "pytest-collectable where pytest exists.")
    lines.append("- pycryptodome/cupy are absent, so the packaged "
                 "asin_ncea_v2.0_hardened.py cannot be imported here; "
                 "its constructions are tested through labeled stdlib "
                 "re-implementations from the packaged source text "
                 "(superposition_key, harmonic_seed) and faithful ports "
                 "(H-DIS mock). No result claims the original module ran.")
    lines.append("")
    with open(os.path.join(HERE, "RESULTS.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"total={counts['total']} passed={counts['passed']} "
          f"failed={counts['failed']} insufficient={counts['insufficient']} "
          f"claim_tests_graded={counts['no_effect']}")
    for r in results:
        print(f"  {classify(r).upper():>12}  {r['vector_id']:<48} "
              f"observed={r['observed']}")
    return 0 if counts["failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

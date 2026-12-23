#!/usr/bin/env python3
"""Experiment 001 harness v2 runner (REAL LIVE DEPLOYMENT rerun).

Re-execs itself under venv-real/bin/python when pycryptodome is not
importable in the current interpreter, so the run command is the same
shape as v1:

    cd ~/workspace/ncea-experiment/harness && python3 run_harness_v2.py

Exit code 0 = no failures. INSUFFICIENT / NOT_RUN / NO-EFFECT are
reported grades, not failures and not passes-by-prose.

Outputs: results-v2.json (full structured results) and
vectors-v2.jsonl (protocol S6 per-vector schema).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VENV_PY = os.path.join(HERE, "venv-real", "bin", "python")


def _ensure_venv():
    try:
        import Crypto  # noqa: F401
        import numpy  # noqa: F401
        return
    except ImportError:
        in_venv = os.path.realpath(sys.prefix) != os.path.realpath(
            sys.base_prefix)
        if os.path.exists(VENV_PY) and not in_venv:
            os.execv(VENV_PY, [VENV_PY, os.path.abspath(__file__)]
                     + sys.argv[1:])
        raise SystemExit(
            "pycryptodome/numpy not importable and venv-real missing; "
            "create it: python3 -m venv venv-real && "
            "venv-real/bin/pip install pycryptodome numpy cryptography")


def main():
    _ensure_venv()
    sys.path.insert(0, HERE)
    import test_exp001_v2_real as t

    results = t.run_all()

    counts = {"total": len(results), "passed": 0, "failed": 0,
              "insufficient": 0, "not_run": 0}
    for r in results:
        obs = r["observed"]
        if r["passed"]:
            counts["passed"] += 1
        elif obs == "insufficient":
            counts["insufficient"] += 1
        elif obs == "not_run":
            counts["not_run"] += 1
        else:
            counts["failed"] += 1

    with open(os.path.join(HERE, "results-v2.json"), "w",
              encoding="utf-8") as f:
        json.dump({"counts": counts, "results": results}, f, indent=2,
                  ensure_ascii=False)
    with open(os.path.join(HERE, "vectors-v2.jsonl"), "w",
              encoding="utf-8") as f:
        for r in results:
            v = {k: r[k] for k in ("vector_id", "name", "seat",
                                   "expected", "observed", "passed",
                                   "negative_control", "confidence",
                                   "detail", "unresolved", "script")
                 if k in r}
            if "grade" in r:
                v["grade"] = r["grade"]
            f.write(json.dumps(v, ensure_ascii=False) + "\n")

    for r in results:
        mark = ("PASS" if r["passed"] else r["observed"].upper())
        print(f"{mark:>12}  {r['vector_id']}")
    print(f"\ncounts: total={counts['total']} passed={counts['passed']} "
          f"failed={counts['failed']} "
          f"insufficient={counts['insufficient']} "
          f"not_run={counts['not_run']}")
    return 1 if counts["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())

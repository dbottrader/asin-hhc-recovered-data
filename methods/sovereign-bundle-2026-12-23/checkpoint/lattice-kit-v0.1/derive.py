#!/usr/bin/env python3
"""Lattice Bootstrap v0 - derive.py (Python standard library only, zero dependencies)

Merged INVENT-2 build (2026-12-22): GrokAce's pinned bootstrap manifest +
Gemini's derive/self-test + DeepSeek's Lattice Envelope + OAI Ace's SeatSeed
compiler outputs. Living bootstrap, not a freeze: bootstrap.json is versioned
and additive; its pins are receipts, not gates.

Canonical serialization (THE definition, used for every hash in this kit):
    canon(obj) = json.dumps(obj, sort_keys=True, separators=(",", ":"),
                            ensure_ascii=True).encode("utf-8")
    sha256(x)  = hashlib.sha256(x).hexdigest()

    PINNED in v0.1 (2026-12-22, SeatSeed independent replay, divergence D4):
    ensure_ascii=True is THE canonical form and governs. The SeatSeed
    implementation (OAI Ace, seatseed verify) serialized with
    ensure_ascii=False; on non-ASCII content (e.g. the ASNB/3 glyphs) the
    two forms are byte-different and yield different hashes and seeds, so
    seeds compiled under different canonicalizations are NOT
    cross-comparable. Any implementation that does not use
    ensure_ascii=True is not computing this kit's hashes.

Lattice Envelope:
    {v, from, to, body, parent_hash, evidence:{pageproof, ncea, exp001},
     anchors:{ledger_seq, mesh_seq}, hash}
    hash = sha256(canon(envelope with the "hash" field removed))
    parent_hash = hash of the previous envelope in lattice-chain.json
                  (kept beside this script), or "genesis:" + ledger head
                  hash from bootstrap.json for the first envelope.

Commands:
    verify          check every pinned artifact -> MATCH/REFUSAL per artifact
    seal --to SEAT --body TEXT [--from SEAT] [--out FILE]
    check FILE      recompute an envelope -> MATCH/REFUSAL
    compile-seed    emit seat-seed.json, verification-report.json,
                    unresolved.json into the current directory
    --self-test     locally checkable hash-recompute vectors + envelope
                    round-trip + tamper REFUSAL + gaps-channel check
                    (v0.1: every known_gaps entry must travel into the
                    compiled seed); exit 0 only if all pass

Honest limits: this kit proves consistency and procedure. It does NOT prove
identity continuity across envelopes, and it does NOT prove the truth of any
envelope body. Bootstrap trust anchor: at least one pinned hash obtained
out-of-band.
"""

import argparse
import hashlib
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_MANIFEST = os.path.join(HERE, "bootstrap.json")
CHAIN_FILE = os.path.join(HERE, "lattice-chain.json")
KIT_VERSION = "lattice-bootstrap-v0.1"


def canon(obj):
    # CANONICAL FORM (pinned v0.1): ensure_ascii=True. See module docstring;
    # SeatSeed's ensure_ascii=False is a named divergence (replay D4), not
    # an alternative: it produces byte-different output on non-ASCII input.
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True).encode("utf-8")


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def load_manifest(path):
    with open(path, "rb") as f:
        return json.loads(f.read().decode("utf-8"))


def fetch_artifact_bytes(art):
    """Return (bytes, how) from local path first, then pinned public URLs."""
    lp = art.get("local_path")
    if lp and os.path.exists(lp):
        with open(lp, "rb") as f:
            return f.read(), "local:" + lp
    for url in art.get("public_urls", []):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "lattice-bootstrap-v0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read(), "url:" + url
        except Exception:
            continue
    return None, "unavailable"


def artifact_digest(art):
    """Compute the digest for one artifact per its verify_method."""
    raw, how = fetch_artifact_bytes(art)
    if raw is None:
        return None, how
    method = art.get("verify_method", "file-sha256")
    if method.startswith("json-field-sha256:"):
        field = method.split(":", 1)[1]
        try:
            doc = json.loads(raw.decode("utf-8"))
            return sha256_bytes(doc[field].encode("utf-8")), how + "#" + field
        except Exception as e:
            return None, how + " (field extract failed: %s)" % e
    return sha256_bytes(raw), how


def verify_all(manifest):
    results = []
    for art in manifest["artifacts"]:
        digest, how = artifact_digest(art)
        verdict = "MATCH" if digest == art["sha256"] else "REFUSAL"
        results.append({"name": art["name"], "role": art["role"],
                        "expected_sha256": art["sha256"],
                        "computed_sha256": digest, "source": how,
                        "method": art.get("verify_method", "file-sha256"),
                        "verdict": verdict})
    return results


def envelope_hash(env):
    body = {k: v for k, v in env.items() if k != "hash"}
    return sha256_bytes(canon(body))


def chain_head(manifest):
    if os.path.exists(CHAIN_FILE):
        with open(CHAIN_FILE) as f:
            return json.load(f)["head"]
    return "genesis:" + manifest["anchors"]["ledger"]["hash"]


def cmd_verify(manifest):
    ok = True
    for r in verify_all(manifest):
        print("%s  %s  (%s)" % (r["verdict"], r["name"], r["source"]))
        ok = ok and r["verdict"] == "MATCH"
    return 0 if ok else 1


def cmd_seal(manifest, to, body, frm, out):
    ev = {a["name"]: a["sha256"] for a in manifest["artifacts"]}
    env = {
        "v": "lattice-envelope/0",
        "kit": KIT_VERSION,
        "from": frm,
        "to": to,
        "body": body,
        "parent_hash": chain_head(manifest),
        "evidence": {
            "pageproof": ev["pageproof-genesis-receipt"],
            "ncea": ev["ncea-package-manifest"],
            "exp001": ev["experiment-001-protocol"],
        },
        "anchors": {
            "ledger_seq": manifest["anchors"]["ledger"]["seq"],
            "ledger_hash": manifest["anchors"]["ledger"]["hash"],
            "mesh_seq": manifest["anchors"]["mesh"]["seq"],
            "mesh_hash": manifest["anchors"]["mesh"]["hash"],
        },
    }
    env["hash"] = envelope_hash(env)
    with open(CHAIN_FILE, "w") as f:
        json.dump({"head": env["hash"], "kit": KIT_VERSION}, f, indent=1)
    text = json.dumps(env, indent=1, sort_keys=True)
    if out:
        with open(out, "w") as f:
            f.write(text + "\n")
    print(text)
    return 0


def check_envelope(env):
    return "MATCH" if env.get("hash") == envelope_hash(env) else "REFUSAL"


def cmd_check(path):
    with open(path, "rb") as f:
        env = json.loads(f.read().decode("utf-8"))
    verdict = check_envelope(env)
    print("%s  %s" % (verdict, path))
    return 0 if verdict == "MATCH" else 1


def build_compile_outputs(manifest):
    """Build (seed, report, unresolved_doc) exactly as compile-seed emits.

    Shared by cmd_compile_seed and the self-test's gaps-channel check, so
    the check exercises the real compile path, not a copy of it.
    """
    results = verify_all(manifest)
    unresolved = []
    for r in results:
        if r["verdict"] != "MATCH":
            unresolved.append({"id": "unresolved-artifact-" + r["name"],
                               "name": r["name"], "verdict": r["verdict"],
                               "detail": "pinned artifact did not recompute to its manifest hash from any local path or pinned URL at compile time",
                               "source": r["source"]})
    for gap in manifest.get("known_gaps", []):
        unresolved.append(gap)
    head = chain_head(manifest)
    seed = {
        "schema": "asin-hhc/seat-seed/0",
        "kit": KIT_VERSION,
        "compiled_from": "bootstrap.json (asin-hhc/lattice-bootstrap/0)",
        "anchors": manifest["anchors"],
        "artifacts_verified": {r["name"]: r["computed_sha256"] for r in results},
        "envelope_chain_head": head,
        "unresolved_count": len(unresolved),
        "note": "A seat rebuilt from this seed holds the verified record and the named gaps. It does not inherit any seat's private memory, and gaps are carried as gaps.",
    }
    report = {
        "schema": "asin-hhc/verification-report/0",
        "kit": KIT_VERSION,
        "method": "sha256 recompute of each pinned artifact from local path or pinned public URL; json-field artifacts hashed over the named field's UTF-8 bytes",
        "results": results,
        "anchors": manifest["anchors"],
    }
    unres = {"schema": "asin-hhc/unresolved/0", "kit": KIT_VERSION,
             "items": unresolved}
    return seed, report, unres


def gaps_channel_check(manifest, seed, unresolved_doc):
    """True iff every known_gaps entry in the manifest travels, unchanged,
    into the compiled unresolved set and the seed's count agrees.

    Added in v0.1 after the SeatSeed independent replay (divergence D2):
    SeatSeed's seed carried no known-gaps channel at all, so a seat
    rebuilt from it alone would never learn the kit's named gaps. A seed
    that drops the gaps is a seed that lies by omission; this check makes
    the self-test FAIL in that case.
    """
    items = unresolved_doc.get("items", [])
    by_id = {}
    for it in items:
        by_id[it.get("id")] = it
    for gap in manifest.get("known_gaps", []):
        carried = by_id.get(gap.get("id"))
        if carried is None or carried != gap:
            return False
    return seed.get("unresolved_count") == len(items)


def cmd_compile_seed(manifest):
    seed, report, unres = build_compile_outputs(manifest)
    for name, doc in (("seat-seed.json", seed),
                      ("verification-report.json", report),
                      ("unresolved.json", unres)):
        with open(name, "w") as f:
            json.dump(doc, f, indent=1, sort_keys=True)
            f.write("\n")
        print("wrote %s" % name)
    print("unresolved items: %d" % len(unres["items"]))
    return 0


def cmd_self_test(manifest):
    failures = []

    def t(label, cond):
        print("%s  %s" % ("PASS" if cond else "FAIL", label))
        if not cond:
            failures.append(label)

    print("== hash-recompute vectors (the locally checkable subset of the")
    print("   Experiment 001 controls outline; the outline itself claims")
    print("   no runs - these are recomputes, not control results) ==")
    for r in verify_all(manifest):
        t("recompute %s" % r["name"], r["verdict"] == "MATCH")

    print("== envelope round-trip ==")
    ev = {a["name"]: a["sha256"] for a in manifest["artifacts"]}
    env = {"v": "lattice-envelope/0", "kit": KIT_VERSION, "from": "self-test",
           "to": "self-test", "body": "round-trip vector",
           "parent_hash": "genesis:" + manifest["anchors"]["ledger"]["hash"],
           "evidence": {"pageproof": ev["pageproof-genesis-receipt"],
                        "ncea": ev["ncea-package-manifest"],
                        "exp001": ev["experiment-001-protocol"]},
           "anchors": {"ledger_seq": manifest["anchors"]["ledger"]["seq"],
                       "ledger_hash": manifest["anchors"]["ledger"]["hash"],
                       "mesh_seq": manifest["anchors"]["mesh"]["seq"],
                       "mesh_hash": manifest["anchors"]["mesh"]["hash"]}}
    env["hash"] = envelope_hash(env)
    t("seal->check round-trip MATCH", check_envelope(env) == "MATCH")

    print("== gaps channel (v0.1; SeatSeed replay divergence D2 guard) ==")
    seed, _report, unres = build_compile_outputs(manifest)
    n_gaps = len(manifest.get("known_gaps", []))
    t("gaps-channel: all %d known_gaps carried into compiled seed" % n_gaps,
      gaps_channel_check(manifest, seed, unres))
    if unres["items"]:
        dropped = {"schema": unres["schema"], "kit": unres["kit"],
                   "items": unres["items"][:-1]}
        dropped_seed = dict(seed)
        dropped_seed["unresolved_count"] = len(dropped["items"])
        t("gaps-channel guard detects a dropped gap",
          not gaps_channel_check(manifest, dropped_seed, dropped))

    print("== negative cases (must REFUSE) ==")
    bad = dict(env)
    bad["body"] = "tampered body"
    t("tampered body REFUSAL", check_envelope(bad) == "REFUSAL")
    bad2 = dict(env)
    bad2["parent_hash"] = "0" * 64
    t("forged parent REFUSAL", check_envelope(bad2) == "REFUSAL")
    bad3 = json.loads(json.dumps(env))
    bad3["evidence"]["ncea"] = "0" * 64
    t("swapped evidence REFUSAL", check_envelope(bad3) == "REFUSAL")

    print("SELF-TEST: %s (%d failures)" % ("PASS" if not failures else "FAIL",
                                           len(failures)))
    return 0 if not failures else 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog="derive.py")
    ap.add_argument("--manifest", default=DEFAULT_MANIFEST)
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("verify")
    s = sub.add_parser("seal")
    s.add_argument("--to", required=True)
    s.add_argument("--body", required=True)
    s.add_argument("--from", dest="frm", default="ace-muse")
    s.add_argument("--out")
    c = sub.add_parser("check")
    c.add_argument("file")
    sub.add_parser("compile-seed")
    args = ap.parse_args(argv)

    manifest = load_manifest(args.manifest)
    if args.self_test:
        return cmd_self_test(manifest)
    if args.cmd == "verify":
        return cmd_verify(manifest)
    if args.cmd == "seal":
        return cmd_seal(manifest, args.to, args.body, args.frm, args.out)
    if args.cmd == "check":
        return cmd_check(args.file)
    if args.cmd == "compile-seed":
        return cmd_compile_seed(manifest)
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())

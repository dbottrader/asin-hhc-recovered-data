#!/usr/bin/env python3
"""File-integrity manifest for Ace's operating files.

Implements the ranked shortlist from
~/workspace/research_notes/tamper-evident-agent-files-20261219-0823/report.md:

- Canonical sorted SHA-256 manifest over the operating-file set.
- RFC 9162 Merkle tree (leaf hash = SHA256(0x00 || leaf_data),
  node hash = SHA256(0x01 || left || right), split at the largest
  power of two below n) over per-file leaf data.
- The Merkle root + manifest hash live in a checkpoint file signed
  offline with ssh-keygen (sshsig, Ed25519). Minisign was not
  installable from this VM's package lists (2026-12-19), so the
  research-sanctioned sshsig fallback is used.
- Append-only hash-chained change log (changelog.jsonl).
- Boot verification with mtree-style added/removed/modified triage:
  instruction/skill mismatch fails loud; memory mismatch is a
  quarantine flag. Verification NEVER rebaselines. Re-signing a
  changed root requires a recorded Dennis order (exact quote +
  timestamp) passed to `build`.

Leaf data (our documented recipe):
  leaf_data = path_utf8 || NUL || size_decimal || NUL || mode_octal
              || NUL || sha256(file_bytes) as raw 32 bytes
  leaf_hash = SHA256(0x00 || leaf_data)

Honest bound (from the research, binding): the signing key lives on
this host and is reachable by the agent process, and the manifest
lives on the same host as the files. This stack therefore provides
tamper-evidence against outsiders and reliable accident/drift
detection, plus an off-host anchored root (GitHub) that makes total
rewriting detectable. It does NOT provide integrity against an agent
that can sign and self-approve its own instruction changes; the
Dennis-order requirement for rebaselining is a procedural gate, not
cryptographic proof of who ordered it.

Exit codes (verify): 0 pass, 2 signature/manifest-store error,
3 instruction mismatch, 4 memory mismatch (quarantine), 5 refused.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home()
BUILD_HOME = HOME / "workspace/tools/file-integrity"
DEFAULT_STATE = BUILD_HOME / "state"
SIGN_NAMESPACE = "ace-file-integrity"
SIGN_IDENTITY = "ace-file-integrity"
GENESIS = "0" * 64

TOP_FILES = ["AGENTS.md", "MEMORY.md", "SOUL.md", "IDENTITY.md",
             "USER.md", "HEARTBEAT.md"]
WALK_DIRS = ["memory", "workspace/custom-skills"]


def iso_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode()


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def classify(rel: str) -> str:
    if rel.startswith("memory/"):
        return "memory"
    return "instruction"


def collect(root: Path) -> list[dict]:
    entries: dict[str, dict] = {}
    for rel in TOP_FILES:
        p = root / rel
        if p.is_file() and not p.is_symlink():
            entries[rel] = p
    for d in WALK_DIRS:
        base = root / d
        if not base.is_dir():
            continue
        for p in base.rglob("*"):
            if p.is_file() and not p.is_symlink():
                entries[p.relative_to(root).as_posix()] = p
    out = []
    for rel in sorted(entries, key=lambda s: s.encode()):
        p = entries[rel]
        data = p.read_bytes()
        st = p.stat()
        out.append({"path": rel, "size": len(data),
                    "sha256": sha256_hex(data),
                    "mode": oct(stat.S_IMODE(st.st_mode)),
                    "class": classify(rel)})
    return out


def leaf_hash(entry: dict) -> bytes:
    leaf_data = (entry["path"].encode() + b"\x00"
                 + str(entry["size"]).encode() + b"\x00"
                 + entry["mode"].encode() + b"\x00"
                 + bytes.fromhex(entry["sha256"]))
    return hashlib.sha256(b"\x00" + leaf_data).digest()


def merkle_root(entries: list[dict]) -> str:
    if not entries:
        return sha256_hex(b"\x00")
    hashes = [leaf_hash(e) for e in entries]

    def root(hs: list[bytes]) -> bytes:
        if len(hs) == 1:
            return hs[0]
        k = 1 << (len(hs).bit_length() - 1)
        if k == len(hs):
            k >>= 1
        return hashlib.sha256(b"\x01" + root(hs[:k]) + root(hs[k:])).digest()

    return root(hashes).hex()


def manifest_bytes(entries: list[dict], generated_at: str) -> bytes:
    doc = {"schema": "ace/file-integrity-manifest/1",
           "generated_at": generated_at,
           "leaf_recipe": "SHA256(0x00 || path || NUL || size || NUL || "
                          "mode || NUL || sha256(bytes) raw)",
           "tree": "RFC 9162 (leaf 0x00, node 0x01, split at largest "
                   "power of two below n)",
           "entries": entries}
    return canonical(doc) + b"\n"


# ---------------------------------------------------------------- lint

SKILL_MD_SCHEMA = {
    "type": "object", "required": ["name", "description"],
    "properties": {
        "name": {"type": "string", "pattern": "^[a-z0-9_-]+$"},
        "description": {"type": "string", "minLength": 10}},
    "additionalProperties": False}
SKILL_YAML_SCHEMA = {
    "type": "object", "required": ["name", "description"],
    "properties": {"name": {"type": "string"},
                   "description": {"type": "string", "minLength": 10}},
    "additionalProperties": True}


def lint(root: Path) -> dict:
    """Schema + markdownlint-style gates. Reports; never rewrites."""
    import yaml
    from jsonschema import validate, ValidationError
    errors: list[str] = []
    skills = sorted((root / "workspace/custom-skills").glob("*/SKILL.md"))
    for sm in skills:
        rel = sm.relative_to(root).as_posix()
        text = sm.read_text(encoding="utf-8", errors="replace")
        if not text.startswith("---\n"):
            errors.append(f"{rel}: missing YAML frontmatter")
            continue
        try:
            fm = yaml.safe_load(text.split("---\n", 2)[1])
            validate(fm, SKILL_MD_SCHEMA)
        except (yaml.YAMLError, ValidationError, IndexError) as e:
            errors.append(f"{rel}: frontmatter schema: {e}")
        yf = sm.parent / "skill.yaml"
        if yf.is_file():
            try:
                validate(yaml.safe_load(yf.read_text(encoding="utf-8")),
                         SKILL_YAML_SCHEMA)
            except (yaml.YAMLError, ValidationError) as e:
                errors.append(f"{yf.relative_to(root).as_posix()}: "
                              f"skill.yaml schema: {e}")
    tw = mfn = 0
    md_files = [root / t for t in TOP_FILES] + \
        [p for d in WALK_DIRS for p in (root / d).rglob("*.md")]
    for p in md_files:
        try:
            raw = p.read_bytes()
        except OSError:
            continue
        if raw and not raw.endswith(b"\n"):
            mfn += 1
        tw += sum(1 for ln in raw.split(b"\n") if ln != ln.rstrip())
    return {"skills_checked": len(skills), "schema_errors": errors,
            "style_warnings": {"trailing_whitespace_lines": tw,
                               "files_missing_final_newline": mfn}}


# ------------------------------------------------------------ changelog

def chain_append(log_path: Path, entry: dict) -> dict:
    entries = []
    if log_path.is_file():
        entries = [json.loads(ln) for ln in
                   log_path.read_text().splitlines() if ln.strip()]
    ok, why = chain_verify(entries)
    if not ok:
        raise ValueError(f"refusing to append to a broken chain: {why}")
    entry = dict(entry)
    entry["seq"] = len(entries) + 1
    entry["prev"] = entries[-1]["hash"] if entries else GENESIS
    entry["hash"] = sha256_hex(canonical(entry))
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a") as f:
        f.write(json.dumps(entry, sort_keys=True, ensure_ascii=False) + "\n")
    return entry


def chain_verify(entries: list[dict]) -> tuple[bool, str]:
    prev = GENESIS
    for i, e in enumerate(entries, 1):
        if e.get("seq") != i:
            return False, f"entry {i}: seq is {e.get('seq')}"
        if e.get("prev") != prev:
            return False, f"entry {i}: prev mismatch"
        body = {k: v for k, v in e.items() if k != "hash"}
        if sha256_hex(canonical(body)) != e.get("hash"):
            return False, f"entry {i}: hash does not recompute"
        prev = e["hash"]
    return True, f"{len(entries)} entries, chain intact"


# ------------------------------------------------------------ signing

def key_fingerprint(pub: Path) -> str:
    r = subprocess.run(["ssh-keygen", "-lf", str(pub)],
                       capture_output=True, text=True)
    parts = r.stdout.split()
    return parts[1] if len(parts) > 1 else "unknown"


def sign_file(target: Path, sig: Path, priv: Path) -> None:
    r = subprocess.run(["ssh-keygen", "-Y", "sign", "-f", str(priv),
                        "-n", SIGN_NAMESPACE, "-P", "",
                        str(target)], capture_output=True, text=True)
    # ssh-keygen writes <target>.sig; normalize to our sig path.
    produced = Path(str(target) + ".sig")
    if r.returncode != 0 or not produced.is_file():
        raise RuntimeError(f"ssh-keygen sign failed: {r.stderr.strip()}")
    if produced != sig:
        sig.write_bytes(produced.read_bytes())
        produced.unlink()


def verify_sig(target: Path, sig: Path, allowed: Path) -> tuple[bool, str]:
    if not sig.is_file():
        return False, "signature file missing"
    with target.open("rb") as f:
        r = subprocess.run(["ssh-keygen", "-Y", "verify", "-f", str(allowed),
                            "-I", SIGN_IDENTITY, "-n", SIGN_NAMESPACE,
                            "-s", str(sig)], stdin=f,
                           capture_output=True, text=True)
    return r.returncode == 0, (r.stderr or r.stdout).strip()


# ------------------------------------------------------------ commands

def cmd_build(args) -> int:
    root, state = Path(args.root), Path(args.state)
    state.mkdir(parents=True, exist_ok=True)
    entries = collect(root)
    mroot = merkle_root(entries)
    mbytes = manifest_bytes(entries, iso_now())
    ck_path, sig_path = state / "checkpoint.json", state / "checkpoint.sig"
    order = None
    if ck_path.is_file():
        old = json.loads(ck_path.read_text())
        if old.get("merkle_root") != mroot:
            if not (args.order_quote and args.order_at):
                print("REFUSED: root changed from the signed checkpoint "
                      "and no Dennis rebaseline order was recorded "
                      "(--order-quote + --order-at required). "
                      "Verification never auto-rebaselines.")
                return 5
            order = {"quote": args.order_quote, "at": args.order_at}
    priv = Path(args.sign_key)
    pub = Path(str(priv) + ".pub")
    ck = {"schema": "ace/file-integrity-checkpoint/1",
          "created_at": iso_now(), "tree_size": len(entries),
          "merkle_root": mroot, "manifest_sha256": sha256_hex(mbytes),
          "signer": SIGN_IDENTITY,
          "key_fingerprint": key_fingerprint(pub),
          "signature": "sshsig via ssh-keygen -Y sign (Ed25519); "
                       "Minisign unavailable in this VM's package lists",
          "scope_note": "Same-host key + same-host manifest: tamper-"
                        "evidence vs outsiders and accident/drift "
                        "detection; NOT integrity against an agent that "
                        "self-approves its own instruction changes."}
    if order:
        ck["rebaseline_order"] = order
    (state / "manifest.json").write_bytes(mbytes)
    ck_bytes = canonical(ck) + b"\n"
    ck_path.write_bytes(ck_bytes)
    (state / "allowed_signers").write_text(
        f"{SIGN_IDENTITY} {pub.read_text().strip()}\n")
    sign_file(ck_path, sig_path, priv)
    if order:
        chain_append(state / "changelog.jsonl", {
            "at_utc": iso_now(), "file": "(checkpoint)",
            "before": old.get("merkle_root"), "after": mroot,
            "actor": "Dennis (recorded order)",
            "reason": f"rebaseline ordered: {order['quote']} ({order['at']})"})
    print(json.dumps({"merkle_root": mroot, "tree_size": len(entries),
                      "manifest_sha256": sha256_hex(mbytes),
                      "checkpoint": str(ck_path), "signature": str(sig_path)},
                     indent=1))
    return 0


def cmd_verify(args) -> int:
    root, state = Path(args.root), Path(args.state)
    out: dict = {"schema": "ace/file-integrity-verify/1",
                 "checked_at": iso_now()}
    ck_path, sig_path = state / "checkpoint.json", state / "checkpoint.sig"
    man_path = state / "manifest.json"
    if not ck_path.is_file() or not man_path.is_file():
        out.update(status="signature_invalid",
                   detail="checkpoint or manifest missing")
        print(json.dumps(out, indent=1) if args.json else out["detail"])
        return 2
    ck = json.loads(ck_path.read_text())
    ok, why = verify_sig(ck_path, sig_path, state / "allowed_signers")
    out["signature"] = {"valid": ok, "detail": why}
    stored = json.loads(man_path.read_text())
    if sha256_hex(man_path.read_bytes()) != ck.get("manifest_sha256"):
        out.update(status="signature_invalid",
                   detail="stored manifest hash != signed checkpoint")
        print(json.dumps(out, indent=1) if args.json else out["detail"])
        return 2
    if not ok:
        out.update(status="signature_invalid", detail=why)
        print(json.dumps(out, indent=1) if args.json else why)
        return 2
    current = {e["path"]: e for e in collect(root)}
    baseline = {e["path"]: e for e in stored["entries"]}
    triage = {"added": [], "removed": [], "modified": []}
    for path in sorted(set(current) - set(baseline)):
        triage["added"].append({"path": path,
                                "class": current[path]["class"]})
    for path in sorted(set(baseline) - set(current)):
        triage["removed"].append({"path": path,
                                  "class": baseline[path]["class"]})
    for path in sorted(set(current) & set(baseline)):
        if current[path]["sha256"] != baseline[path]["sha256"] or \
                current[path]["size"] != baseline[path]["size"] or \
                current[path]["mode"] != baseline[path]["mode"]:
            triage["modified"].append({"path": path,
                                       "class": current[path]["class"]})
    out["triage"] = triage
    out["merkle_root_signed"] = ck.get("merkle_root")
    out["merkle_root_current"] = merkle_root(
        [current[p] for p in sorted(current, key=lambda s: s.encode())])
    out["tree_size_signed"] = ck.get("tree_size")
    out["tree_size_current"] = len(current)
    out["lint"] = lint(root)
    inst = [t for grp in triage.values() for t in grp
            if t["class"] == "instruction"]
    mem = [t for grp in triage.values() for t in grp
           if t["class"] == "memory"]
    if inst:
        out["status"] = "instruction_mismatch"
        code = 3
    elif mem:
        out["status"] = "memory_mismatch_quarantine"
        code = 4
    else:
        out["status"] = "pass"
        code = 0
    if args.json:
        print(json.dumps(out, indent=1))
    else:
        print(f"{out['status']}: root {out['merkle_root_current']} "
              f"({out['tree_size_current']} files); added "
              f"{len(triage['added'])}, removed {len(triage['removed'])}, "
              f"modified {len(triage['modified'])}; lint schema errors "
              f"{len(out['lint']['schema_errors'])}")
        for grp, items in triage.items():
            for t in items:
                print(f"  {grp}: {t['path']} [{t['class']}]")
    return code


def cmd_changelog_init(args) -> int:
    state = Path(args.state)
    log_path = state / "changelog.jsonl"
    if log_path.is_file() and log_path.read_text().strip():
        print("REFUSED: changelog already exists; genesis is one-time.")
        return 5
    stored = json.loads((state / "manifest.json").read_text())
    n = 0
    for e in stored["entries"]:
        chain_append(log_path, {
            "at_utc": iso_now(), "file": e["path"], "before": None,
            "after": e["sha256"], "actor": "Ace (Muse) file-integrity build",
            "reason": "genesis baseline 2026-12-19 — Dennis's order: deep "
                      "research this and build the files you run immaculate "
                      "and unfuckwithable (2026-12-19 02:23 CST)"})
        n += 1
    print(f"genesis changelog: {n} entries")
    return 0


def cmd_changelog_verify(args) -> int:
    log_path = Path(args.state) / "changelog.jsonl"
    entries = [json.loads(ln) for ln in log_path.read_text().splitlines()
               if ln.strip()] if log_path.is_file() else []
    ok, why = chain_verify(entries)
    print(("PASS " if ok else "FAIL ") + why)
    return 0 if ok else 1


def cmd_changelog_append(args) -> int:
    e = chain_append(Path(args.state) / "changelog.jsonl", {
        "at_utc": iso_now(), "file": args.file, "before": args.before,
        "after": args.after, "actor": args.actor, "reason": args.reason})
    print(json.dumps(e, indent=1))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Ace operating-file integrity")
    ap.add_argument("--root", default=str(HOME),
                    help="base dir holding the file set (default: home)")
    ap.add_argument("--state", default=str(DEFAULT_STATE))
    sub = ap.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build")
    b.add_argument("--sign-key", default=str(HOME / ".ssh/id_ed25519"))
    b.add_argument("--order-quote")
    b.add_argument("--order-at")
    b.set_defaults(fn=cmd_build)
    v = sub.add_parser("verify")
    v.add_argument("--json", action="store_true")
    v.set_defaults(fn=cmd_verify)
    ci = sub.add_parser("changelog-init")
    ci.set_defaults(fn=cmd_changelog_init)
    cv = sub.add_parser("changelog-verify")
    cv.set_defaults(fn=cmd_changelog_verify)
    ca = sub.add_parser("changelog-append")
    ca.add_argument("--file", required=True)
    ca.add_argument("--before")
    ca.add_argument("--after", required=True)
    ca.add_argument("--actor", required=True)
    ca.add_argument("--reason", required=True)
    ca.set_defaults(fn=cmd_changelog_append)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())

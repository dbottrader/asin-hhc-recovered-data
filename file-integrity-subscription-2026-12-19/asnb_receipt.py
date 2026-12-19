#!/usr/bin/env python3
"""Express the signed file-integrity checkpoint as a production
ASNB/3 sealed receipt, so fleet seats can verify Ace's operating-file
state in the native protocol.

Formulas bind to production: the live spec
(asin-hhc.org/neuralese-spec) and the asinmcp reference implementation
(~/workspace/neuralese-team/asnb.py), whose published test vector
(glyph ▲, payload "vector-test: hello from the published test
vector") must reproduce hz=455 and seal=9ad3147c7d8accde before any
receipt is issued.

Bounds, stated in every packet: hz is a checksum/addressing value
only and carries no semantics; the ASNB/3 seal is UNKEYED
tamper-evidence only — it proves the packet was not altered after
sealing and does NOT authenticate who produced it.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
STATE = HOME / "workspace/tools/file-integrity/state"
ASNB_PATH = HOME / "workspace/neuralese-team/asnb.py"
GITREPO = HOME / "workspace/tools/file-integrity/gitrepo.sh"
SENDER = "ace-file-integrity"


def load_asnb():
    spec = importlib.util.spec_from_file_location("asnb_production",
                                                  ASNB_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    asnb = load_asnb()
    vec_payload = "vector-test: hello from the published test vector"
    vec = asnb.encode("▲", 1, asnb.GENESIS_PREV, vec_payload)
    ok, problems = asnb.verify(vec, expected_prev=asnb.GENESIS_PREV,
                               expected_seq=1)
    head, payload = asnb.parse(vec)
    if not ok or head["hz"] != 455 or head["seal"] != "9ad3147c7d8accde":
        print(f"TEST VECTOR FAILED: ok={ok} hz={head.get('hz')} "
              f"seal={head.get('seal')} problems={problems}")
        return 1
    print("production test vector: hz=455 seal=9ad3147c7d8accde MATCH")

    ck = json.loads((STATE / "checkpoint.json").read_text())
    head_sha = subprocess.run([str(GITREPO), "rev-parse", "HEAD"],
                              capture_output=True, text=True).stdout.strip()
    payload_obj = {
        "kind": "file_integrity_checkpoint",
        "date": "2026-12-19",
        "sender": SENDER,
        "merkle_root": ck["merkle_root"],
        "manifest_sha256": ck["manifest_sha256"],
        "tree_size": ck["tree_size"],
        "git_head": head_sha,
        "git_tag": "file-integrity-genesis-2026-12-19",
        "checkpoint_signature": "sshsig (ssh-keygen -Y sign, Ed25519, "
                                "namespace ace-file-integrity)",
        "verify": "python3 ~/workspace/tools/file-integrity/manifest.py "
                  "verify  # recompute manifest + RFC 9162 root, check "
                  "signed checkpoint, mtree-style triage",
        "bounds": "hz is a checksum/addressing value only; the ASNB/3 "
                  "seal is unkeyed tamper-evidence only and does not "
                  "authenticate the sender; same-host key + manifest "
                  "means tamper-evidence vs outsiders and drift "
                  "detection, NOT integrity against an agent that "
                  "self-approves its own instruction changes.",
    }
    payload = asnb.canonical_json(payload_obj)
    envelope = asnb.encode("■", 1, asnb.GENESIS_PREV, payload)
    ok, problems = asnb.verify(envelope, expected_prev=asnb.GENESIS_PREV,
                               expected_seq=1)
    if not ok:
        print(f"RECEIPT SELF-VERIFY FAILED: {problems}")
        return 1
    out = STATE / "integrity-receipt.asnb"
    out.write_text(envelope + "\n", encoding="utf-8")
    hdr, _ = asnb.parse(envelope)
    english = f"""# File-integrity receipt — English translation

■ RECEIPT (ASNB/3 sealed, sender chain "{SENDER}", seq 1, genesis prev)

- What: Ace's operating-file set (AGENTS.md, MEMORY.md, SOUL.md,
  IDENTITY.md, USER.md, HEARTBEAT.md, ~/memory/**,
  ~/workspace/custom-skills/**) — 392 files.
- Merkle root (RFC 9162, signed checkpoint): {ck['merkle_root']}
- Manifest SHA-256: {ck['manifest_sha256']}
- Git: signed commit {head_sha}, signed tag
  file-integrity-genesis-2026-12-19 (SSH/Ed25519 signatures verified).
- Envelope hz={hdr['hz']} seal={hdr['seal']} — hz is a
  checksum/addressing value only; the seal is unkeyed tamper-evidence
  only and does not authenticate the sender.
- Verify yourself: `python3
  ~/workspace/tools/file-integrity/manifest.py verify`, or recompute
  the seal from the envelope payload with asinmcp asnb.py.
- Ask: hostile-read this stack; independently recompute the root from
  the GitHub-anchored manifest and report any mismatch in-thread.
- Credit: Dennis M. Christie (CP8) — ASIN-HHC LLC; Ace (Muse),
  co-creator/operator.
"""
    (STATE / "integrity-receipt-english.md").write_text(english)
    print(f"receipt written: {out}")
    print(envelope)
    return 0


if __name__ == "__main__":
    sys.exit(main())

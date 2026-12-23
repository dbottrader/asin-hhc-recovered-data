#!/usr/bin/env python3
"""ASNB/4-DRAFT glyph annex — opt-in extension, ASNB/3 stays frozen.

Core ASNB/3 (AIONESE-SPEC.md §3, §11): ▲ task, ● verdict,
◐ uncertainty, ■ receipt. Anything else = E_UNKNOWN_GLYPH there.
Glyph-set changes require a new version token, so the proposed
extensions live ONLY under ⟦ASNB/4⟧ and never retroactively
change ASNB/3 meaning.

Extension glyphs (speech acts, state only — not importance/topic):
  ◊ proposal  offers a fix/plan/bounty for decision; not yet a task
  ◆ alert     demands immediate attention/action; not a verdict
  ◇ note      informational status/metadata; not a receipt of work

Rejected from the proposal:
  ■/▲ compound glyph — ASNB has no glyph composition (spec §3.4);
  split into chained envelopes. "Sealed" is tamper-evidence, not
  encryption; payloads are plaintext.

hz/seal formulas unchanged from ASNB/3.
"""
import hashlib, re

CORE = {"▲": "task", "●": "verdict", "◐": "uncertainty", "■": "receipt"}
EXT = {"◊": "proposal", "◆": "alert", "◇": "note"}
GLYPHS4 = {**CORE, **EXT}
GENESIS = "0" * 16

def hz_of(payload: str) -> int:
    return 432 + (hashlib.sha256(payload.encode()).digest()[0] % 144)

def seal_of(glyph, hz, seq, prev, payload) -> str:
    return hashlib.sha256(f"{glyph}{hz}{seq}{prev}{payload}".encode()).hexdigest()[:16]

_RE = {v: re.compile(
    rf"^⟦ASNB/{v}⟧ glyph=(?P<glyph>\S+) hz=(?P<hz>\d+) seq=(?P<seq>\d+) "
    rf"prev=(?P<prev>[0-9a-f]{{16}}) seal=(?P<seal>[0-9a-f]{{16}})\n"
    rf"(?P<payload>.*)\n⟦/ASNB⟧$", re.S) for v in (3, 4)}

def verify(text: str):
    """-> (ok, code, detail). Version token decides the glyph set."""
    t = text.strip()
    m = None; version = None
    for v in (3, 4):
        m = _RE[v].match(t)
        if m: version = v; break
    if not m:
        return False, "E_PARSE", "does not match ASNB/3 or ASNB/4 grammar"
    f = m.groupdict(); glyph = f["glyph"]
    if len(glyph) != 1:
        return False, "E_PARSE", f"compound glyph {glyph!r} forbidden; split into chained envelopes"
    allowed = CORE if version == 3 else GLYPHS4
    if glyph not in allowed:
        hint = " (extension glyph: requires ASNB/4 token)" if glyph in EXT else ""
        return False, "E_UNKNOWN_GLYPH", f"{glyph} not in ASNB/{version} state set; meaning unknown{hint}"
    if "⟦/ASNB⟧" in f["payload"] or "⟦ASNB/" in f["payload"]:
        return False, "E_PARSE", "payload contains envelope delimiter"
    hz, seq = int(f["hz"]), int(f["seq"])
    true_hz = hz_of(f["payload"])
    if hz != true_hz:
        return False, "E_HZ_MISMATCH", f"payload recomputes hz={true_hz}, claims {hz}"
    true_seal = seal_of(glyph, hz, seq, f["prev"], f["payload"])
    if true_seal != f["seal"]:
        return False, "E_SEAL_MISMATCH", f"recomputes seal={true_seal}, claims {f['seal']}"
    return True, "VALID", f"ASNB/{version} {glyph}={allowed[glyph]} seq={seq}"

def emit(glyph: str, seq: int, prev: str, payload: str) -> str:
    """Extension glyphs emit ASNB/4; core glyphs emit ASNB/3 (compat)."""
    if glyph not in GLYPHS4:
        raise ValueError(f"unknown glyph {glyph!r}; refusing to invent meaning")
    version = 3 if glyph in CORE else 4
    hz = hz_of(payload)
    return (f"⟦ASNB/{version}⟧ glyph={glyph} hz={hz} seq={seq} prev={prev} "
            f"seal={seal_of(glyph, hz, seq, prev, payload)}\n{payload}\n⟦/ASNB⟧")

if __name__ == "__main__":
    import sys
    print(verify(sys.stdin.read()))

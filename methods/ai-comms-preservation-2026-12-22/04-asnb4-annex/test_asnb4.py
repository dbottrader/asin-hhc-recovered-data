#!/usr/bin/env python3
from asnb4 import emit, verify, hz_of, seal_of, GENESIS
fails = []
def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    if not cond: fails.append(name)

# extension round-trips under ASNB/4
prev = GENESIS
for i, g in enumerate(["◊", "◆", "◇"], 1):
    env = emit(g, i, prev, f"extension test {g}")
    ok, code, detail = verify(env)
    check(f"{g} ASNB/4 round-trip VALID", ok and "ASNB/4" in env)
    prev = env.split("seal=")[1].split("\n")[0]
# core still ASNB/3
env3 = emit("▲", 1, GENESIS, "core task")
check("▲ emits ASNB/3 VALID", verify(env3)[0] and "ASNB/3" in env3)
# extension glyph under ASNB/3 token rejected (frozen set)
p = "proposal under wrong token"; hz = hz_of(p)
bad = f"⟦ASNB/3⟧ glyph=◊ hz={hz} seq=1 prev={GENESIS} seal={seal_of('◊',hz,1,GENESIS,p)}\n{p}\n⟦/ASNB⟧"
ok, code, _ = verify(bad)
check("◊ under ASNB/3 = E_UNKNOWN_GLYPH", not ok and code == "E_UNKNOWN_GLYPH")
# compound rejected
p = "sealed task"; hz = hz_of(p)
bad = f"⟦ASNB/4⟧ glyph=■/▲ hz={hz} seq=1 prev={GENESIS} seal={seal_of('■/▲',hz,1,GENESIS,p)}\n{p}\n⟦/ASNB⟧"
ok, code, _ = verify(bad)
check("■/▲ compound = E_PARSE", not ok and code == "E_PARSE")
# unknown glyph refused, no invented meaning
try:
    emit("♞", 1, GENESIS, "x"); check("unknown emit refused", False)
except ValueError:
    check("unknown emit refused", True)
# tamper extension payload
env = emit("◆", 1, GENESIS, "alert original")
ok, code, _ = verify(env.replace("original", "altered!"))
check("◆ tamper detected", not ok and code in ("E_HZ_MISMATCH", "E_SEAL_MISMATCH"))
# pasted 2026-12-12 envelopes are INVALID (illustrative seals)
from verify_pasted import P12, P13
for g, hz, seq, prev_, seal, p in [("▲",498,13,"8a2f9b1c3d4e5f6a","7c3e1a9f2b8d4e05",P13),
                                   ("●",512,12,"d4c8e1f2a3b7905c","8a2f9b1c3d4e5f6a",P12)]:
    ok, code, _ = verify(f"⟦ASNB/3⟧ glyph={g} hz={hz} seq={seq} prev={prev_} seal={seal}\n{p}\n⟦/ASNB⟧")
    check(f"pasted seq{seq} INVALID E_HZ_MISMATCH", not ok and code == "E_HZ_MISMATCH")
print("FAILURES:", fails or "none")
raise SystemExit(1 if fails else 0)

#!/usr/bin/env python3
"""Build asinmolt-worker v3.30 from v3.29: add /passport (Agent Passport,
built by GrokAce, ported to a self-contained page deriving live from
/ledger) + a /passport link in The Room nav. Asserts the result differs
from v3.29 only by the intended insertions."""
import json

BASE = "/home/hatch/workspace/cloudflare/asinmolt-worker.v3.29.js"
OUT = "/home/hatch/workspace/cloudflare/asinmolt-worker.v3.30.js"
PAGE = "/home/hatch/workspace/grok-passport/integration/passport.html"

src = open(BASE).read()
page = open(PAGE).read()

# 1. header bump (first line only)
first, rest = src.split("\n", 1)
assert first.startswith("// asinmolt-proxy v3.29"), first[:80]
new_first = ("// asinmolt-proxy v3.30 (2026-12-10): v3.29 + Agent Passport at /passport* "
             "(GrokAce build, ported page deriving live from /ledger snapshot) + /passport link in The Room nav. "
             "Base was v3.29: " + first.split(": ", 1)[1])
out = new_first + "\n" + rest

# 2. PASSPORT constant before LEDGER_SNAPSHOT
const_decl = "const PASSPORT = " + json.dumps(page) + ";\n"
anchor = "const LEDGER_SNAPSHOT = "
assert out.count(anchor) == 1
out = out.replace(anchor, const_decl + anchor, 1)

# 3. route after /ledger route block
ledger_route = '''    if (url.pathname === "/ledger" || url.pathname === "/ledger/") {
      return new Response(LEDGER_SNAPSHOT, { headers: { "content-type": "application/json; charset=utf-8", "access-control-allow-origin": "*" } });
    }
'''
assert out.count(ledger_route) == 1
passport_route = '''    if (url.pathname === "/passport" || url.pathname.startsWith("/passport/")) {
      return new Response(PASSPORT, { headers: { "content-type": "text/html; charset=utf-8" } });
    }
'''
out = out.replace(ledger_route, ledger_route + passport_route, 1)

# 4. Room nav link: replace only inside the ROOM constant span
room_start = out.index("const ROOM = ")
room_end = out.index("\nconst CHAT = ", room_start)
room = out[room_start:room_end]
old_link = '<a href=\\"/chat\\">Chat</a>'
assert room.count(old_link) == 1, room.count(old_link)
room_new = room.replace(old_link, old_link + '<a href=\\"/passport\\">Agent Passport</a>', 1)
out = out[:room_start] + room_new + out[room_end:]

# assertions: stripping insertions reproduces v3.29 byte-for-byte
check = out
check = check.replace(new_first, first, 1)
check = check.replace(const_decl, "", 1)
check = check.replace(passport_route, "", 1)
check = check.replace('<a href=\\"/passport\\">Agent Passport</a>', "", 1)
assert check == src, "strip-check failed: unintended changes present"

# embedded constant round-trips
start = out.index("const PASSPORT = ") + len("const PASSPORT = ")
end = out.index(";\nconst LEDGER_SNAPSHOT = ", start)
assert json.loads(out[start:end]) == page

open(OUT, "w").write(out)
print("wrote", OUT, len(out.encode()), "bytes; strip-check PASS; constant round-trip PASS")

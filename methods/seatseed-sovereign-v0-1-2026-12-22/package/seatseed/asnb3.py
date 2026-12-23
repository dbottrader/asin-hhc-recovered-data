
import hashlib
import re

GENESIS = "0" * 16
GLYPHS = {"▲", "●", "◐", "■"}
HEADER = re.compile(r"^⟦ASNB/3⟧ glyph=(.) hz=(\d+) seq=(\d+) prev=([0-9a-f]{16}) seal=([0-9a-f]{16})$")

def parse(packet):
    if not isinstance(packet, str):
        raise ValueError("packet must be text")
    lines = packet.split("\n")
    if len(lines) < 3 or lines[0] is None or lines[-1] != "⟦/ASNB⟧":
        raise ValueError("malformed canonical ASNB/3 envelope")
    m = HEADER.fullmatch(lines[0])
    if not m:
        raise ValueError("malformed ASNB/3 header")
    payload_lines = lines[1:-1]
    if not payload_lines:
        raise ValueError("empty payload is not accepted by this profile")
    payload = "\n".join(payload_lines)
    # Canonical envelope has exactly one framing newline before closing marker.
    return {"glyph": m.group(1), "hz": int(m.group(2)), "seq": int(m.group(3)),
            "prev": m.group(4), "seal": m.group(5)}, payload

def expected_hz(payload):
    return 432 + hashlib.sha256(payload.encode("utf-8")).digest()[0] % 144

def expected_seal(glyph, hz, seq, prev, payload):
    raw = f"{glyph}{hz}{seq}{prev}{payload}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]

def verify(packet, expected_seq=None, expected_prev=None):
    h, payload = parse(packet)
    problems = []
    if h["glyph"] not in GLYPHS:
        problems.append("unknown glyph")
    calc_hz = expected_hz(payload)
    if h["hz"] != calc_hz:
        problems.append(f"hz mismatch: expected {calc_hz}, got {h['hz']}")
    calc_seal = expected_seal(h["glyph"], h["hz"], h["seq"], h["prev"], payload)
    if h["seal"] != calc_seal:
        problems.append(f"seal mismatch: expected {calc_seal}, got {h['seal']}")
    if h["seq"] < 1:
        problems.append("sequence must start at 1 or greater")
    if expected_seq is not None and h["seq"] != expected_seq:
        problems.append(f"sequence mismatch: expected {expected_seq}, got {h['seq']}")
    if expected_prev is not None and h["prev"] != expected_prev:
        problems.append(f"previous seal mismatch: expected {expected_prev}, got {h['prev']}")
    return {"status": "MATCH" if not problems else "REJECT",
            "header": h, "payload_sha256": hashlib.sha256(payload.encode()).hexdigest(),
            "problems": problems}

def encode(glyph, seq, prev, payload):
    if glyph not in GLYPHS: raise ValueError("invalid glyph")
    if not isinstance(payload, str) or not payload or payload.endswith("\n"):
        raise ValueError("payload must be non-empty text without trailing newline")
    hz = expected_hz(payload)
    seal = expected_seal(glyph, hz, seq, prev, payload)
    return f"⟦ASNB/3⟧ glyph={glyph} hz={hz} seq={seq} prev={prev} seal={seal}\n{payload}\n⟦/ASNB⟧"

def verify_sender_chains(records):
    """records: iterable of {sender, envelope, artifact_ref}; never infer sender identity."""
    by_sender = {}
    for r in records:
        by_sender.setdefault(r["sender"], []).append(r)
    results, unresolved = [], []
    for sender in sorted(by_sender):
        rows = by_sender[sender]
        parsed = []
        for row in rows:
            try:
                h, _ = parse(row["envelope"])
                parsed.append((h["seq"], row, h))
            except Exception as e:
                unresolved.append({"sender": sender, "artifact_ref": row.get("artifact_ref"),
                                   "status": "PARSE_FAILURE", "reason": str(e)})
        parsed.sort(key=lambda x: x[0])
        seen = set()
        prev, expected = GENESIS, 1
        for seq, row, h in parsed:
            if seq in seen:
                results.append({"sender": sender, "seq": seq, "status": "DUPLICATE",
                                "artifact_ref": row.get("artifact_ref")})
                continue
            seen.add(seq)
            if seq > expected:
                unresolved.append({"sender": sender, "missing_seq": list(range(expected, seq)),
                                   "status": "GAP"})
            if seq < expected:
                results.append({"sender": sender, "seq": seq, "status": "OUT_OF_ORDER_OR_CONFLICT",
                                "artifact_ref": row.get("artifact_ref")})
                continue
            check = verify(row["envelope"], expected_seq=seq, expected_prev=prev)
            results.append({"sender": sender, "seq": seq, "artifact_ref": row.get("artifact_ref"),
                            "status": check["status"], "problems": check["problems"]})
            if check["status"] == "MATCH":
                prev = h["seal"]
            expected = seq + 1
    return results, unresolved

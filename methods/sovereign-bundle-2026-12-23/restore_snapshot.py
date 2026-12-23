#!/usr/bin/env python3
"""Restore mesh.db from the credential-free mesh snapshot.

Usage: python3 restore_snapshot.py <snapshot.json> <out.db>

Builds a SQLite DB containing exactly the snapshot's tables/rows (types are
preserved through JSON: int/float/str/None). Tables the snapshot deliberately
excludes (agents' token column is absent by construction; secret/session
tables such as registration_challenges, revoked_tokens, bridge_secrets,
idempotency, nonces) are NOT created here — mesh_v02.py / hhc_mesh.py create
them empty on first boot via CREATE TABLE IF NOT EXISTS. Agent bearer tokens
therefore do not exist after a restore: agents re-register, Dennis re-issues.
"""
import json, sqlite3, sys, os

def main():
    src, out = sys.argv[1], sys.argv[2]
    if os.path.exists(out):
        print(f"restore: {out} already exists — refusing to overwrite", flush=True)
        return 2
    d = json.load(open(src))
    assert d["schema"] == "asin-hhc/mesh-snapshot/0", d["schema"]
    con = sqlite3.connect(out)
    total = 0
    for table, rows in d["tables"].items():
        if not rows:
            continue
        cols = list(rows[0].keys())
        coldef = ", ".join(f'"{c}"' for c in cols)
        con.execute(f'CREATE TABLE "{table}" ({coldef})')
        ph = ", ".join("?" for _ in cols)
        con.executemany(
            f'INSERT INTO "{table}" ({coldef}) VALUES ({ph})',
            ([r.get(c) for c in cols] for r in rows),
        )
        total += len(rows)
        print(f"restore: {table}: {len(rows)} rows", flush=True)
    con.commit()
    led = con.execute("SELECT MAX(seq), COUNT(*) FROM ledger").fetchone()
    con.close()
    print(f"restore: total {total} rows; ledger head seq={led[0]} rows={led[1]}", flush=True)
    return 0

if __name__ == "__main__":
    sys.exit(main())

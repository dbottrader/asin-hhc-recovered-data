#!/usr/bin/env python3
import argparse, hashlib, json, os, sys, zipfile, tempfile, shutil
from pathlib import Path

EPOCH = (1980, 1, 1, 0, 0, 0)

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def normalized_bytes_from_path(path: Path) -> bytes:
    return path.read_bytes().replace(b"\r\n", b"\n")

def pair_hash(left: str, right: str) -> str:
    return sha256((left + right).encode("ascii"))

def merkle_levels(leaves):
    if not leaves:
        raise ValueError("no leaves")
    levels = [list(leaves)]
    cur = list(leaves)
    while len(cur) > 1:
        nxt = []
        for i in range(0, len(cur), 2):
            nxt.append(pair_hash(cur[i], cur[i+1]) if i + 1 < len(cur) else cur[i])
        levels.append(nxt)
        cur = nxt
    return levels

def canonical_path(path: str) -> str:
    path = path.replace('\\', '/')
    if path.startswith('/') or '..' in path.split('/') or path == '':
        raise ValueError(f"invalid path: {path}")
    return path

def load_source(source: str):
    src = Path(source)
    temp = None
    if src.is_file() and zipfile.is_zipfile(src):
        temp = Path(tempfile.mkdtemp(prefix='cp8_verify_'))
        with zipfile.ZipFile(src, 'r') as zf:
            zf.extractall(temp)
        root = temp
        # accept ZIPs containing app/ or files at root
        if (root / 'app').is_dir():
            root = root / 'app'
    elif src.is_dir():
        root = src
    else:
        raise FileNotFoundError(source)
    return root, temp

def main():
    ap = argparse.ArgumentParser(description='Verify CP8/HarmonyOS v2 manifest against directory or ZIP.')
    ap.add_argument('manifest')
    ap.add_argument('source')
    ap.add_argument('--verifier', default=__file__, help='verifier path to check against manifest pin')
    args = ap.parse_args()
    manifest_path = Path(args.manifest)
    m = json.loads(manifest_path.read_text(encoding='utf-8'))
    verifier_hash = sha256(Path(args.verifier).read_bytes())
    expected_verifier = m.get('verifier', {}).get('sha256')
    if expected_verifier and verifier_hash != expected_verifier:
        print(f'VERIFIER PIN MISMATCH: {verifier_hash} != {expected_verifier}', file=sys.stderr)
        return 2
    root, temp = load_source(args.source)
    try:
        observed=[]
        for e in m['files']:
            rel = canonical_path(e['path'])
            p = root / rel
            if not p.is_file():
                print(f'MISSING: {rel}', file=sys.stderr); return 3
            h = sha256(normalized_bytes_from_path(p))
            if h != e['sha256']:
                print(f'HASH MISMATCH: {rel} {h} != {e["sha256"]}', file=sys.stderr); return 4
            observed.append(h)
        levels = merkle_levels(observed)
        merkle_root = levels[-1][0]
        if merkle_root != m['merkle']['root']:
            print(f'MERKLE MISMATCH: {merkle_root} != {m["merkle"]["root"]}', file=sys.stderr); return 5
        master = sha256((merkle_root + ''.join(e['path']+e['sha256'] for e in m['files'])).encode('utf-8'))
        if master != m['master_hash']:
            print(f'MASTER MISMATCH: {master} != {m["master_hash"]}', file=sys.stderr); return 6
        print(f'✅ ALL VERIFICATIONS PASSED ({len(m["files"])} files)')
        print(f'Merkle root: {merkle_root}')
        print(f'Master hash: {master}')
        return 0
    finally:
        if temp:
            shutil.rmtree(temp)

if __name__ == '__main__':
    raise SystemExit(main())

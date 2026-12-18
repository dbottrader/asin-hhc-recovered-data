#!/usr/bin/env python3
import hashlib

def pair_hash(left, right):
    return hashlib.sha256((left + right).encode("ascii")).hexdigest()

def merkle_root(leaves):
    cur = list(leaves)
    while len(cur) > 1:
        nxt = []
        for i in range(0, len(cur), 2):
            nxt.append(pair_hash(cur[i], cur[i+1]) if i + 1 < len(cur) else cur[i])
        cur = nxt
    return cur[0] if cur else None

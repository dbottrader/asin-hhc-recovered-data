#!/usr/bin/env python3
"""Minimal BIP-340 Schnorr signing (pure Python, stdlib only) — needed
to register the Neuralese Team coordinator on the comms hub.
Verified against the hub's published test vector in tests.py."""
import hashlib

p = 2**256 - 2**32 - 977
n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
Gx = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
Gy = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8
G = (Gx, Gy)


def _inv(a, m):
    return pow(a, -1, m)


def point_add(P1, P2):
    if P1 is None:
        return P2
    if P2 is None:
        return P1
    x1, y1 = P1
    x2, y2 = P2
    if x1 == x2 and y1 != y2:
        return None
    if x1 == x2:
        lam = (3 * x1 * x1) * _inv(2 * y1, p) % p
    else:
        lam = (y2 - y1) * _inv(x2 - x1, p) % p
    x3 = (lam * lam - x1 - x2) % p
    y3 = (lam * (x1 - x3) - y1) % p
    return (x3, y3)


def point_mul(Pt, k):
    k %= n
    R = None
    addend = Pt
    while k:
        if k & 1:
            R = point_add(R, addend)
        addend = point_add(addend, addend)
        k >>= 1
    return R


def lift_x(x):
    if x >= p:
        return None
    y_sq = (pow(x, 3, p) + 7) % p
    y = pow(y_sq, (p + 1) // 4, p)
    if pow(y, 2, p) != y_sq:
        return None
    return (x, y if y % 2 == 0 else p - y)


def tagged_hash(tag, msg):
    tag_hash = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(tag_hash + tag_hash + msg).digest()


def pubkey_bytes(seckey_int):
    P = point_mul(G, seckey_int)
    return P[0].to_bytes(32, "big")


def sign(msg32, seckey_int, aux32=b"\x00" * 32):
    """BIP-340 sign a 32-byte message digest. Returns 64-byte signature."""
    assert len(msg32) == 32 and len(aux32) == 32
    d = seckey_int
    P = point_mul(G, d)
    d_bytes = d.to_bytes(32, "big")
    if P[1] % 2 != 0:
        d = n - d
    t = bytes(a ^ b for a, b in zip(d_bytes if P[1] % 2 == 0 else d.to_bytes(32, "big"),
                                    tagged_hash("BIP0340/aux", aux32)))
    rand = tagged_hash("BIP0340/nonce", t + P[0].to_bytes(32, "big") + msg32)
    k = int.from_bytes(rand, "big") % n
    assert k != 0
    R = point_mul(G, k)
    k_prime = k if R[1] % 2 == 0 else n - k
    e = int.from_bytes(tagged_hash(
        "BIP0340/challenge",
        R[0].to_bytes(32, "big") + P[0].to_bytes(32, "big") + msg32), "big") % n
    sig = R[0].to_bytes(32, "big") + ((k_prime + e * d) % n).to_bytes(32, "big")
    assert verify(msg32, P[0].to_bytes(32, "big"), sig)
    return sig


def verify(msg32, pubkey_x32, sig64):
    P = lift_x(int.from_bytes(pubkey_x32, "big"))
    if P is None:
        return False
    r = int.from_bytes(sig64[:32], "big")
    s = int.from_bytes(sig64[32:], "big")
    if r >= p or s >= n:
        return False
    e = int.from_bytes(tagged_hash(
        "BIP0340/challenge", sig64[:32] + pubkey_x32 + msg32), "big") % n
    R = point_add(point_mul(G, s), point_mul(P, n - e))
    return R is not None and R[1] % 2 == 0 and R[0] == r

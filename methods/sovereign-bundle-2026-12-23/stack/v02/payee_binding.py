"""Deterministic payee-binding gate for ASIN-HHC (2026-12-12).

Why: Notre Dame SoK arXiv:2612.03456 (You et al.) -- across 6 protocol
combinations only 4 of 29 payment-fact classifications are *bound*, and none
of the four combinations carrying a payee address binds it. Their local tests:
deterministic comparison rejects mismatched recipients; model judges still
miss substitutions even given the approved payee. Conclusion implemented
here: no model in the loop. Exact, deterministic equality of every payment
fact against an anchored mandate, or the payment does not proceed.

A mandate binds, in one canonical hash:
  payer, payee (EIP-55 checksummed), amount (atomic units, integer),
  asset, chain_id, work/evidence hash, mandate scope, expiry, nonce,
  verifier decision (+ verifier id).

The gate compares a *proposed* payment against the mandate field by field.
Any mismatch -> REJECT with machine-readable reasons. Look-alike payees
(same leading/trailing chars, different middle -- address-poisoning pattern)
get their own reason code so they are visible in logs, not just "mismatch".

Stdlib only. Keccak-256 is implemented in pure Python because hashlib's
sha3_256 is FIPS SHA-3 (different padding) and produces wrong EIP-55
checksums. Correctness is pinned by the published EIP-55 test vectors in
test_payee_binding.py (sourced, not from memory).

Vendored into agent-mesh/v02 2026-12-12 (queue item 11) and wired into the
mesh payout ledger path: POST /payout/mandate (anchor), /payout/check
(pre-send deterministic gate), /payout/record-settlement (post-send record;
settlement itself remains a manual external send -- this gate moves no
money). Canonical source + 26 tests:
~/workspace/gap-utilization-2026-12-12/payee-binding/
"""
from __future__ import annotations

import hashlib
import json
import re
import time
from dataclasses import dataclass, field

VERSION = "asin-payee-binding/1"
_DOMAIN = b"ASIN-HHC-PAYEE-BINDING-V1\x00"

# ---------------------------------------------------------------- Keccak-256
_RC = [
    0x0000000000000001, 0x0000000000008082, 0x800000000000808A,
    0x8000000080008000, 0x000000000000808B, 0x0000000080000001,
    0x8000000080008081, 0x8000000000008009, 0x000000000000008A,
    0x0000000000000088, 0x0000000080008009, 0x000000008000000A,
    0x000000008000808B, 0x800000000000008B, 0x8000000000008089,
    0x8000000000008003, 0x8000000000008002, 0x8000000000000080,
    0x000000000000800A, 0x800000008000000A, 0x8000000080008081,
    0x8000000000008080, 0x0000000080000001, 0x8000000080008008,
]
_RHO = [  # rotation offsets, lane index x + 5*y
    0, 1, 62, 28, 27,
    36, 44, 6, 55, 20,
    3, 10, 43, 25, 39,
    41, 45, 15, 21, 8,
    18, 2, 61, 56, 14,
]
_MASK = (1 << 64) - 1


def _rol(v: int, n: int) -> int:
    return ((v << n) | (v >> (64 - n))) & _MASK if n else v


def _keccak_f(state: list[int]) -> None:
    for rc in _RC:
        c = [state[x] ^ state[x + 5] ^ state[x + 10] ^ state[x + 15] ^ state[x + 20]
             for x in range(5)]
        d = [c[(x - 1) % 5] ^ _rol(c[(x + 1) % 5], 1) for x in range(5)]
        for x in range(5):
            for y in range(5):
                state[x + 5 * y] ^= d[x]
        b = [0] * 25
        for x in range(5):
            for y in range(5):
                b[y + 5 * ((2 * x + 3 * y) % 5)] = _rol(state[x + 5 * y], _RHO[x + 5 * y])
        for x in range(5):
            for y in range(5):
                state[x + 5 * y] = (
                    b[x + 5 * y]
                    ^ ((~b[(x + 1) % 5 + 5 * y]) & b[(x + 2) % 5 + 5 * y])
                ) & _MASK
        state[0] ^= rc


def keccak256(data: bytes) -> bytes:
    """Original Keccak-256 (suffix 0x01), NOT FIPS SHA3-256 (suffix 0x06)."""
    rate = 136  # 1088 bits for 256-bit output
    state = [0] * 25
    padded = bytearray(data)
    padded.append(0x01)
    while len(padded) % rate != rate - 1:
        padded.append(0x00)
    padded.append(0x80)
    for off in range(0, len(padded), rate):
        block = padded[off:off + rate]
        for i in range(rate // 8):
            state[i] ^= int.from_bytes(block[i * 8:(i + 1) * 8], "little")
        _keccak_f(state)
    out = bytearray()
    while len(out) < 32:
        for i in range(rate // 8):
            out += state[i].to_bytes(8, "little")
        if len(out) < 32:
            _keccak_f(state)
    return bytes(out[:32])


# ------------------------------------------------------------------ addresses
_ADDR_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")


class AddressError(ValueError):
    pass


def to_checksum_address(address: str) -> str:
    """EIP-55 checksummed form. Raises AddressError on malformed input."""
    if not isinstance(address, str) or not _ADDR_RE.match(address):
        raise AddressError(f"malformed address: {address!r}")
    lower = address[2:].lower()
    digest = keccak256(lower.encode("ascii")).hex()
    out = "".join(
        ch.upper() if ch in "abcdef" and int(digest[i], 16) >= 8 else ch
        for i, ch in enumerate(lower)
    )
    return "0x" + out


def normalize_address(address: str) -> tuple[str, bool]:
    """Return (checksummed, was_checksummed).

    Mixed-case input must carry a valid EIP-55 checksum or it is rejected
    (a single flipped letter = typo or tamper). All-lower / all-upper input
    carries no checksum: accepted, normalized, flagged was_checksummed=False
    so callers can require checksummed anchors.
    """
    checksummed = to_checksum_address(address)  # validates shape
    body = address[2:]
    if body == body.lower() or body == body.upper():
        return checksummed, False
    if address != checksummed:
        raise AddressError(f"bad EIP-55 checksum: {address!r}")
    return checksummed, True


def is_lookalike(a: str, b: str, prefix: int = 4, suffix: int = 4) -> bool:
    """Address-poisoning shape: same visible head/tail, different middle."""
    la, lb = a.lower(), b.lower()
    if la == lb:
        return False
    return la[:2 + prefix] == lb[:2 + prefix] and la[-suffix:] == lb[-suffix:]


# -------------------------------------------------------------------- mandate
MANDATE_FIELDS = (
    "version", "payer", "payee", "amount_atomic", "asset", "chain_id",
    "work_hash", "mandate_scope", "expiry", "nonce",
    "verifier_id", "verifier_decision",
)
_HASH_RE = re.compile(r"^[0-9a-f]{64}$")


def build_mandate(*, payer: str, payee: str, amount_atomic: int, asset: str,
                  chain_id: int, work_hash: str, mandate_scope: str,
                  expiry: int, nonce: str, verifier_id: str,
                  verifier_decision: str) -> dict:
    """Build a normalized mandate dict. Raises ValueError on bad facts.

    Anchors must be checksummed addresses: an unchecksummed anchor is how a
    look-alike gets planted upstream. asset is an EVM contract address
    (checksummed) -- a bare symbol like "HHC" binds nothing.
    """
    payer_c, payer_cs = normalize_address(payer)
    payee_c, payee_cs = normalize_address(payee)
    asset_c, asset_cs = normalize_address(asset)
    for name, ok in (("payer", payer_cs), ("payee", payee_cs), ("asset", asset_cs)):
        if not ok:
            raise ValueError(f"{name} anchor must be EIP-55 checksummed")
    if not isinstance(amount_atomic, int) or isinstance(amount_atomic, bool) \
            or amount_atomic <= 0:
        raise ValueError("amount_atomic must be a positive integer (atomic units)")
    if not isinstance(chain_id, int) or isinstance(chain_id, bool) or chain_id <= 0:
        raise ValueError("chain_id must be a positive integer")
    if not _HASH_RE.match(work_hash or ""):
        raise ValueError("work_hash must be 64 lowercase hex chars (sha256)")
    if verifier_decision not in ("PASS", "FAIL"):
        raise ValueError("verifier_decision must be PASS or FAIL")
    if not nonce or not mandate_scope or not verifier_id:
        raise ValueError("nonce, mandate_scope, verifier_id must be non-empty")
    return {
        "version": VERSION, "payer": payer_c, "payee": payee_c,
        "amount_atomic": str(amount_atomic), "asset": asset_c,
        "chain_id": chain_id, "work_hash": work_hash,
        "mandate_scope": mandate_scope, "expiry": int(expiry),
        "nonce": nonce, "verifier_id": verifier_id,
        "verifier_decision": verifier_decision,
    }


def canonical_bytes(mandate: dict) -> bytes:
    """Deterministic serialization: sorted keys, no whitespace, exact fields."""
    subset = {k: mandate[k] for k in MANDATE_FIELDS}
    return json.dumps(subset, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True).encode("utf-8")


def binding_hash(mandate: dict) -> str:
    """sha256 over domain-separated canonical mandate. Any field change,
    including one hex digit of the payee, changes this hash."""
    return hashlib.sha256(_DOMAIN + canonical_bytes(mandate)).hexdigest()


# ----------------------------------------------------------------------- gate
@dataclass
class Decision:
    allow: bool
    reasons: list[str] = field(default_factory=list)
    binding_hash: str = ""

    def __bool__(self) -> bool:
        return self.allow


class PayeeBindingGate:
    """Stateful only in its spent-nonce set (replay protection).

    Persist `spent_nonces` alongside the ledger; a nonce is spent only on
    ALLOW, so a rejected attempt does not burn the mandate.
    """

    def __init__(self, spent_nonces: set[str] | None = None):
        self.spent_nonces: set[str] = set(spent_nonces or ())

    def check(self, mandate: dict, proposed: dict,
              now: int | None = None) -> Decision:
        """Compare proposed payment facts against the anchored mandate.

        proposed keys: payer, payee, amount_atomic, asset, chain_id,
        work_hash, mandate_scope, nonce. Every fact must match exactly
        (addresses after EIP-55 normalization). Deterministic; no model.
        """
        now = int(time.time()) if now is None else int(now)
        reasons: list[str] = []
        try:
            expected_hash = binding_hash(mandate)
        except (KeyError, TypeError):
            return Decision(False, ["mandate_malformed"])
        if mandate.get("version") != VERSION:
            reasons.append("mandate_version_mismatch")
        if mandate.get("verifier_decision") != "PASS":
            reasons.append("verifier_not_pass")
        if now >= int(mandate.get("expiry", 0)):
            reasons.append("mandate_expired")
        nonce = proposed.get("nonce")
        if nonce != mandate.get("nonce"):
            reasons.append("nonce_mismatch")
        elif nonce in self.spent_nonces:
            reasons.append("nonce_replay")

        for name in ("payer", "payee", "asset"):
            raw = proposed.get(name)
            try:
                got, was_cs = normalize_address(raw)
            except (AddressError, TypeError):
                reasons.append(f"{name}_malformed_or_bad_checksum")
                continue
            if got != mandate.get(name):
                if name == "payee" and is_lookalike(got, mandate["payee"]):
                    reasons.append("payee_lookalike_substitution")
                else:
                    reasons.append(f"{name}_mismatch")
            elif not was_cs:
                # Same address, but proposed form carried no checksum:
                # equality still holds deterministically; flag, don't block.
                reasons.append(f"{name}_unchecksummed_form")

        if str(proposed.get("amount_atomic")) != str(mandate.get("amount_atomic")):
            reasons.append("amount_mismatch")
        if proposed.get("chain_id") != mandate.get("chain_id"):
            reasons.append("chain_mismatch")
        if proposed.get("work_hash") != mandate.get("work_hash"):
            reasons.append("work_hash_mismatch")
        if proposed.get("mandate_scope") != mandate.get("mandate_scope"):
            reasons.append("scope_mismatch")

        blocking = [r for r in reasons if not r.endswith("_unchecksummed_form")]
        allow = not blocking
        if allow:
            self.spent_nonces.add(mandate["nonce"])
        return Decision(allow, reasons, expected_hash)

    @staticmethod
    def verify_binding(mandate: dict, claimed_hash: str) -> bool:
        """Recompute-and-compare: catches any post-anchor field tamper."""
        try:
            return binding_hash(mandate) == claimed_hash
        except (KeyError, TypeError):
            return False

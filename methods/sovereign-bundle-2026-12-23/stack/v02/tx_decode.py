"""On-chain tx decoder for the payee-binding payout path (O7, 2026-12-12).

record-settlement used to record tx_hash without checking it. This module
closes that: given an anchored mandate and a claimed tx_hash, fetch the
transaction + receipt from Base JSON-RPC, decode the ERC-20 Transfer
log(s) (and transfer/transferFrom calldata when present), and compare
every on-chain fact deterministically against the mandate:

  chain_id, receipt status, asset contract, payer (log `from`),
  payee (log `to`), amount_atomic (log value), confirmations.

Any mismatch -> ok=False with machine-readable reasons; the caller must
reject and NOT spend the nonce. RPC failure is fail-closed
(tx_rpc_unavailable, retryable) -- an unverifiable tx never settles a
mandate. This module moves no money and holds no keys; it only reads.

Stdlib only. Topic/selector constants are computed with the vendored
Keccak-256 (payee_binding.keccak256), never typed from memory.
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request

import payee_binding as _pb

VERSION = "asin-tx-decode/1"
DEFAULT_RPC_URL = "https://mainnet.base.org"  # Base mainnet, chain 8453
_TX_RE = re.compile(r"^0x[0-9a-fA-F]{64}$")

TRANSFER_TOPIC = "0x" + _pb.keccak256(
    b"Transfer(address,address,uint256)").hex()
TRANSFER_SELECTOR = _pb.keccak256(
    b"transfer(address,uint256)")[:4].hex()
TRANSFER_FROM_SELECTOR = _pb.keccak256(
    b"transferFrom(address,address,uint256)")[:4].hex()


class RpcError(Exception):
    pass


def rpc_url() -> str:
    return os.environ.get("MESH_BASE_RPC_URL") or DEFAULT_RPC_URL


def min_confirmations() -> int:
    try:
        return max(1, int(os.environ.get("MESH_TX_MIN_CONFIRMATIONS", "1")))
    except ValueError:
        return 1


FALLBACK_RPC_URLS = ("https://mainnet.base.org",
                     "https://base-rpc.publicnode.com",
                     "https://1rpc.io/base")


def make_rpc_call(url: str | None = None, timeout: float = 10.0):
    """Return rpc_call(method, params) -> result, raising RpcError.

    Explicit url / MESH_BASE_RPC_URL is used alone; otherwise public
    Base RPCs are tried in order (chain_id check in the caller makes a
    wrong-chain endpoint a rejection, never a false pass).
    """
    explicit = url or os.environ.get("MESH_BASE_RPC_URL")
    urls = (explicit,) if explicit else FALLBACK_RPC_URLS

    def rpc_call(method, params):
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method,
                           "params": params}).encode()
        last = None
        for u in urls:
            req = urllib.request.Request(
                u, data=body,
                # UA required: mainnet.base.org 403s the default
                # Python-urllib agent (verified 2026-12-12).
                headers={"Content-Type": "application/json",
                         "User-Agent": "asin-hhc-tx-decode/1"})
            try:
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    out = json.load(r)
            except Exception as e:  # network, HTTP, JSON -- try next
                last = e
                continue
            if not isinstance(out, dict) or "error" in out:
                last = RpcError("%r" % (out.get("error")
                                        if isinstance(out, dict) else out))
                continue
            return out.get("result")
        raise RpcError("%s: %s" % (method, last))

    return rpc_call


def _int_hex(v):
    try:
        return int(v, 16)
    except (TypeError, ValueError):
        return None


def _topic_address(topic: str) -> str | None:
    if not isinstance(topic, str) or not re.fullmatch(r"0x[0-9a-fA-F]{64}", topic):
        return None
    try:
        return _pb.to_checksum_address("0x" + topic[-40:])
    except _pb.AddressError:
        return None


def decode_transfer_logs(receipt: dict) -> list[dict]:
    """All ERC-20 Transfer logs in a receipt, decoded."""
    out = []
    for log in (receipt or {}).get("logs") or []:
        topics = log.get("topics") or []
        if len(topics) != 3 or (topics[0] or "").lower() != TRANSFER_TOPIC:
            continue
        frm, to = _topic_address(topics[1]), _topic_address(topics[2])
        data = log.get("data") or "0x"
        value = _int_hex(data) if re.fullmatch(r"0x[0-9a-fA-F]*", data) else None
        if frm is None or to is None or value is None:
            continue
        try:
            asset = _pb.to_checksum_address(log.get("address") or "")
        except _pb.AddressError:
            continue
        out.append({"asset": asset, "from": frm, "to": to,
                    "amount_atomic": str(value),
                    "log_index": _int_hex(log.get("logIndex"))})
    return out


def decode_calldata(tx: dict) -> dict | None:
    """Decode transfer/transferFrom calldata; None if neither."""
    data = (tx or {}).get("input") or "0x"
    if not re.fullmatch(r"0x[0-9a-fA-F]*", data) or len(data) < 10:
        return None
    selector, args = data[2:10].lower(), data[10:]
    words = [args[i:i + 64] for i in range(0, len(args) - 63, 64)]

    def addr(w):
        return _topic_address("0x" + w)

    if selector == TRANSFER_SELECTOR and len(words) >= 2:
        to, value = addr(words[0]), _int_hex("0x" + words[1])
        if to and value is not None:
            return {"method": "transfer", "from": None, "to": to,
                    "amount_atomic": str(value)}
    if selector == TRANSFER_FROM_SELECTOR and len(words) >= 3:
        frm, to, value = addr(words[0]), addr(words[1]), _int_hex("0x" + words[2])
        if frm and to and value is not None:
            return {"method": "transferFrom", "from": frm, "to": to,
                    "amount_atomic": str(value)}
    return None


def decode_and_compare(mandate: dict, tx_hash: str, rpc_call=None) -> dict:
    """Compare the on-chain tx against the mandate. Fail-closed.

    Returns {ok, reasons, retryable, decoded|None, decoder}.
    decoded carries the raw on-chain observations (spawn3 rule: raw
    beside verdict, never a summarized PASS alone).
    """
    result = {"ok": False, "reasons": [], "retryable": False,
              "decoded": None, "decoder": VERSION}
    if not isinstance(tx_hash, str) or not _TX_RE.match(tx_hash):
        result["reasons"] = ["tx_hash_malformed"]
        return result
    rpc_call = rpc_call or make_rpc_call()
    try:
        chain_id = _int_hex(rpc_call("eth_chainId", []))
        tx = rpc_call("eth_getTransactionByHash", [tx_hash])
        receipt = rpc_call("eth_getTransactionReceipt", [tx_hash])
        head = _int_hex(rpc_call("eth_blockNumber", []))
    except RpcError:
        result["reasons"] = ["tx_rpc_unavailable"]
        result["retryable"] = True
        return result

    reasons = result["reasons"]
    if chain_id != mandate.get("chain_id"):
        reasons.append("chain_mismatch")
    if not tx:
        reasons.append("tx_not_found")
        return result
    if (tx.get("hash") or "").lower() != tx_hash.lower():
        reasons.append("tx_hash_mismatch")
    if not receipt:
        reasons.append("tx_pending_no_receipt")
        result["retryable"] = True
        return result
    if (receipt.get("transactionHash") or "").lower() != tx_hash.lower():
        reasons.append("receipt_hash_mismatch")
    if _int_hex(receipt.get("status")) != 1:
        reasons.append("tx_reverted")

    block = _int_hex(receipt.get("blockNumber"))
    confirmations = (head - block + 1) if (head is not None and block is not None) else None
    if confirmations is None or confirmations < min_confirmations():
        reasons.append("tx_insufficient_confirmations")
        result["retryable"] = True

    transfers = decode_transfer_logs(receipt)
    calldata = decode_calldata(tx)
    try:
        tx_from = _pb.to_checksum_address(tx.get("from") or "")
    except _pb.AddressError:
        tx_from = None
    result["decoded"] = {
        "tx_hash": tx_hash.lower(), "chain_id": chain_id,
        "block_number": block, "confirmations": confirmations,
        "status": _int_hex(receipt.get("status")),
        "tx_from": tx_from, "transfers": transfers, "calldata": calldata,
    }

    asset_logs = [t for t in transfers if t["asset"] == mandate.get("asset")]
    if not transfers:
        reasons.append("no_transfer_log")
        return result
    if not asset_logs:
        reasons.append("asset_mismatch")
        return result
    exact = [t for t in asset_logs
             if t["from"] == mandate.get("payer")
             and t["to"] == mandate.get("payee")
             and t["amount_atomic"] == str(mandate.get("amount_atomic"))]
    if len(exact) > 1:
        reasons.append("ambiguous_multiple_transfers")
    elif not exact:
        # Diagnose against the closest asset log so the rejection names
        # the substituted fact, not just "mismatch".
        cand = max(asset_logs, key=lambda t: (
            t["from"] == mandate.get("payer"),
            t["to"] == mandate.get("payee"),
            t["amount_atomic"] == str(mandate.get("amount_atomic"))))
        if cand["from"] != mandate.get("payer"):
            reasons.append("payer_mismatch")
        if cand["to"] != mandate.get("payee"):
            reasons.append("payee_lookalike_substitution"
                           if _pb.is_lookalike(cand["to"], mandate["payee"])
                           else "payee_mismatch")
        if cand["amount_atomic"] != str(mandate.get("amount_atomic")):
            reasons.append("amount_mismatch")
    else:
        result["decoded"]["matched_transfer"] = exact[0]

    # Calldata, when it is a token transfer to the asset contract, must
    # agree with the log facts (log is authoritative; disagreement is
    # itself a red flag worth rejecting on).
    if calldata and exact:
        try:
            tx_to = _pb.to_checksum_address(tx.get("to") or "")
        except _pb.AddressError:
            tx_to = None
        if tx_to == mandate.get("asset") and (
                calldata["to"] != exact[0]["to"]
                or calldata["amount_atomic"] != exact[0]["amount_atomic"]
                or (calldata["from"] and calldata["from"] != exact[0]["from"])):
            reasons.append("calldata_log_mismatch")

    result["ok"] = not reasons
    return result

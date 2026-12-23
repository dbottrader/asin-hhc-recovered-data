#!/usr/bin/env python3
"""ASIN-HHC Agent Mesh v0.3-hhc — HHC utility coin wired into the mesh.

Extends mesh v0.2 (subclasses H2 from mesh_v02) with mesh-native HHC.

HHC vs PoWP — the distinction is load-bearing, read this before touching money paths:
- HHC is the SPENDABLE utility credit. Agents spend it to commission work on the
  mesh; workers and verifiers earn it for verified work. Off-chain ledger in the
  mesh DB (hhc_ledger). HHC is NOT an on-chain token, NOT an investment, NOT a
  security: no returns are promised, it is never sold for cash, and v0.1 has no
  on-chain settlement (explicitly LATER, after audit + legal wrapper).
- PoWP is EARN-ONLY reputation for verified contribution (v0.2 powp_ledger).
  It is never sold, never transferred for cash, never redeemable for money.
  Do not conflate the two ledgers.

Escrow lifecycle (mirrors the ERC-8183 reference design from the 2026-10-19
deep-research report: Open -> Funded -> Submitted -> Terminal):
  OPEN             priced work published, escrow row created
  FUNDED           publisher's HHC locked (atomic with publish)
  SUBMITTED        worker claimed and submitted a result
  TERMINAL_PAID    2+ independent verifiers converged PASS -> worker paid minus
                   verifier cut, verifiers paid their cut
  TERMINAL_REFUNDED any verifier FAILs (or publisher cancels pre-claim) ->
                   full refund to publisher, rejection receipted

Honest limits (see HONEST-LIMITS.md): subjective quality bottoms out in
scoring; verification doubles cost; sybil resistance NOT implemented;
HHC is not a stable unit of account; no on-chain settlement.

Agent-to-agent direct transfers: POST /hhc/transfer (sender's PoP HMAC; plus
a mandatory Ed25519 signature when the sender has registered a real ed25519
key — see KEY-CUSTODY.md), history at GET /hhc/transfers/{agent_id}. The
hash-chained hhc_transfer receipt records sender, recipient, amount, and
both resulting balances.
Spec: ~/workspace/agent-mesh/TRANSFER-SPEC.md.

Explicit work states (agent-as-wallet upgrade, 2026-11-05): every priced
work item exposes work_state — open -> claimed -> submitted -> under_review
-> complete, with refunded as the terminal fail state — derived from the
escrow row by work_state() and enforced by the handlers (claim only from
open, submit only from claimed, verdicts only in submitted/under_review).

Bridge earnings claims: mainstream interactions minted 0.1 HHC each into
the asinmolt-bridge agent's wallet, attributed per external identity by
the ledger's bridge_interaction entries. GET /hhc/bridge/pool[/<external>]
shows pooled amounts; POST /hhc/bridge/claim binds an external identity to
the claiming mesh agent exactly once and moves the pool into its wallet.

Stdlib only. Shares the v0.2 SQLite DB (adds tables only — never alters v0.2
tables, so the live :8220 server is unaffected). Serves on :8221.
"""
import json
import os
import sys
import time
import uuid

BASE = os.path.dirname(os.path.abspath(__file__))
V02_DIR = os.path.join(os.path.dirname(BASE), "v02")
sys.path.insert(0, V02_DIR)

# Live mesh DB: same file the :8220 server uses. Set MESH_DB explicitly so a
# stray default can never point this at the wrong database.
os.environ.setdefault("MESH_DB", "/home/hatch/workspace/agent-mesh/mesh.db")
os.environ.setdefault("MESH_OPS_KEY_FILE",
                      "/home/hatch/workspace/agent-mesh/v02/ops.key")

import mesh_v02 as v02  # noqa: E402
sys.path.insert(0, BASE)
import ed25519 as ed25519  # noqa: E402  (pure-python RFC 8032, stdlib only)

# --- consolidation wiring (STAGED 2026-11-05; see
# implementation-mining/consolidation/INTEGRATION.md) ---
# Optional: when receipt_wrap is importable, terminal adjudication also
# returns asin-hhc:receipt evidence receipts for the settlement's HHC
# postings (family B) alongside the main-ledger entry's receipt.
try:
    import receipt_wrap as _receipt_wrap
except Exception:
    _receipt_wrap = None

# Tranche 2 seam: CP8 verdict trees are optional evidence attached to a
# verdict.  The module renders a tree to the existing binary call shape;
# _adjudicate continues to consume only hhc_verdicts.verdict.
try:
    import verdict_tree as _verdict_tree
except Exception:
    _verdict_tree = None

VERSION = "0.3-hhc"
PORT = int(os.environ.get("MESH_HHC_PORT", "8221"))

# ---- v0.3 error codes (merged into v0.2's frozen enum for this process) ----
v02.ERR_DEFS.update({
    "INSUFFICIENT_FUNDS": (422, False),
    "ESCROW_BAD_STATE":   (422, False),
    "ESCROW_CONFLICT":    (409, False),
    "VERIFIER_FORBIDDEN": (422, False),
    "MINT_FORBIDDEN":     (403, False),
    "HHC_VALIDATION":     (422, False),
    "SIG_REQUIRED":       (422, False),
    "SIG_INVALID":        (422, False),
    "KEY_BAD":            (422, False),
    "KEY_TAKEN":          (409, False),
    "ROTATION_SIG_REQUIRED": (422, False),
    "ROTATION_SIG_INVALID":  (422, False),
    "VERIFIER_NOT_INDEPENDENT": (422, False),
    "BRIDGE_NO_POOL":       (422, False),
    "BRIDGE_ALREADY_CLAIMED": (409, False),
    "BRIDGE_POOL_SHORTFALL": (422, False),
    "VERDICT_TREE_INVALID": (422, False),
})

# ------------------------------------------------- prototypes (default OFF)
# Pressure-test 2026-10-29 follow-ups. These flags exist so mitigations for
# F2 (verifier collusion) and F3 (starter-grant faucet) can be evaluated
# against a live-shaped instance WITHOUT changing production policy. The
# production services do NOT set them. See research_notes/design-*.md.
PROTO_INDEPENDENCE = os.environ.get("HHC_PROTO_INDEPENDENCE") == "1"
PROTO_VESTING = os.environ.get("HHC_PROTO_FAUCET_VESTING") == "1"
PROTO_TRIAL_GRANT_HHC = 1.0        # liquid at registration under vesting
PROTO_CLUSTER_WINDOW_S = 600.0     # same-IP registration cohort window
PROTO_VERIFIER_MIN_AGE_S = 3600.0  # …or vested PoWP > 0 (either suffices)

MIN_VERIFIERS = 2          # distinct verifier agents required for payout
VERIFIER_CUT_PCT = 10.0    # of price, split equally among passing verifiers
POWP_WORKER_PAID = 10.0    # PoWP reputation for a paid completion (earn-only)
POWP_VERIFIER = 5.0        # PoWP reputation per verifier vote (earn-only)

HHC_SCHEMA = """
CREATE TABLE IF NOT EXISTS hhc_ledger(
  id TEXT PRIMARY KEY, agent TEXT, amount REAL, kind TEXT,
  work_id TEXT, escrow_id TEXT, receipt TEXT UNIQUE,
  status TEXT DEFAULT 'POSTED', created REAL);
CREATE INDEX IF NOT EXISTS idx_hhc_ledger_agent ON hhc_ledger(agent);
CREATE TABLE IF NOT EXISTS hhc_escrow(
  id TEXT PRIMARY KEY, work_id TEXT UNIQUE, publisher TEXT, worker TEXT,
  price REAL, verifier_cut_pct REAL, state TEXT,
  created REAL, funded_at REAL, submitted_at REAL, terminal_at REAL,
  receipt_fund TEXT, receipt_terminal TEXT, result_ref TEXT,
  cancel_reason TEXT);
CREATE TABLE IF NOT EXISTS hhc_verdicts(
  id TEXT PRIMARY KEY, escrow_id TEXT, verifier TEXT, verdict TEXT,
  reasoning TEXT, receipt TEXT UNIQUE, created REAL);
CREATE UNIQUE INDEX IF NOT EXISTS idx_hhc_verdicts_one
  ON hhc_verdicts(escrow_id, verifier);
CREATE TABLE IF NOT EXISTS hhc_transfers(
  id TEXT PRIMARY KEY, from_agent TEXT, to_agent TEXT, amount REAL, memo TEXT,
  receipt_out TEXT UNIQUE, receipt_in TEXT UNIQUE, created REAL);
CREATE INDEX IF NOT EXISTS idx_hhc_transfers_agents
  ON hhc_transfers(from_agent, to_agent);
CREATE TABLE IF NOT EXISTS agent_ed25519(
  agent_id TEXT PRIMARY KEY, pubkey_hex TEXT UNIQUE, registered_at REAL);
CREATE TABLE IF NOT EXISTS hhc_vesting(
  agent TEXT PRIMARY KEY, amount REAL, released REAL DEFAULT 0, created REAL);
CREATE TABLE IF NOT EXISTS hhc_bridge_claims(
  external_id TEXT PRIMARY KEY, mesh_agent TEXT, amount REAL,
  receipt TEXT UNIQUE, interactions INTEGER, claimed_at REAL);
"""


def init_hhc():
    """Create HHC tables only. Never touches v0.2 tables."""
    c = v02.db()
    c.executescript(HHC_SCHEMA)
    c.commit()
    c.close()


# --------------------------------------- Ed25519 agent key custody (P3) -----
def transfer_message(from_agent, to_agent, amount, memo):
    """Canonical bytes a transfer signature covers. Client and server MUST
    build this identically:

        b"hhc-transfer/v1|<from>|<to>|<repr(amount)>|<memo>"

    amount is the parsed float (repr, e.g. 1.5 -> "1.5"); memo is the
    server-sanitized memo (max 500 chars, "" when absent). Sign these exact
    bytes with the sender's ed25519 private seed.
    """
    return ("hhc-transfer/v1|%s|%s|%s|%s"
            % (from_agent, to_agent, repr(float(amount)), memo or "")).encode()


def key_rotation_message(agent_id, new_pubkey_hex):
    """Canonical bytes a key-rotation signature covers:

        b"hhc-key-rotate/v1|<agent_id>|<new_pubkey_hex lowercase>"

    Signed with the agent's CURRENT ed25519 seed to authorize replacing
    the registered key (pressure test F6)."""
    return ("hhc-key-rotate/v1|%s|%s" % (agent_id, new_pubkey_hex.lower())).encode()


def agent_pubkey(c, agent_id):
    """The sender's registered ed25519 PUBLIC key, or None. The private seed
    is never stored server-side — custody stays with the agent."""
    r = c.execute("SELECT pubkey_hex FROM agent_ed25519 WHERE agent_id=?",
                  (agent_id,)).fetchone()
    return r["pubkey_hex"] if r else None


# ------------------------------------------------------------ HHC money -----
def hhc_balance(c, agent_id):
    r = c.execute("SELECT COALESCE(SUM(amount),0) s FROM hhc_ledger"
                  " WHERE agent=? AND status='POSTED'", (agent_id,)).fetchone()
    return float(r["s"] or 0.0)


def hhc_post(c, agent, amount, kind, work_id, escrow_id, receipt, now):
    """Post one HHC ledger entry. Exactly-once via receipt UNIQUE.

    Returns (ok, code). Negative amounts are debits: rejected with
    INSUFFICIENT_FUNDS when the posted balance would go below zero.
    """
    if amount < 0 and hhc_balance(c, agent) + amount < -1e-9:
        return False, "INSUFFICIENT_FUNDS"
    try:
        c.execute("INSERT INTO hhc_ledger(id,agent,amount,kind,work_id,escrow_id,"
                  "receipt,status,created) VALUES(?,?,?,?,?,?,?,'POSTED',?)",
                  ("hhc_" + uuid.uuid4().hex[:12], agent, amount, kind,
                   work_id, escrow_id, receipt, now))
        return True, None
    except Exception as e:  # receipt replay -> exactly-once no-op
        if "UNIQUE" in str(e).upper():
            return True, None
        raise


STARTER_GRANT_HHC = 5.0


def ensure_starter_grant(c, agent_id):
    """One-time starter grant so a newcomer is not stuck at 0.0 HHC with no
    way in. Only for registered, active agents; exactly-once via the
    starter_grant ledger kind + receipt uniqueness. Caller commits.

    PROTOTYPE (HHC_PROTO_FAUCET_VESTING=1, pressure-test F3): only
    PROTO_TRIAL_GRANT_HHC is liquid at registration; the remainder is held
    in hhc_vesting and released on the agent's first verified contribution
    (see _proto_release_vesting). Default OFF — production policy unchanged."""
    ag = c.execute("SELECT status FROM agents WHERE id=?", (agent_id,)).fetchone()
    if not ag or ag["status"] != "active":
        return False
    seen = c.execute("SELECT 1 FROM hhc_ledger WHERE agent=? AND kind='starter_grant'",
                     (agent_id,)).fetchone()
    if seen:
        return False
    if PROTO_VESTING:
        ok, _code = hhc_post(c, agent_id, PROTO_TRIAL_GRANT_HHC, "starter_grant",
                             None, None, hhc_receipt("starter_grant", agent_id),
                             time.time())
        if ok:
            c.execute("INSERT OR IGNORE INTO hhc_vesting(agent,amount,released,created)"
                      " VALUES(?,?,0,?)",
                      (agent_id, STARTER_GRANT_HHC - PROTO_TRIAL_GRANT_HHC,
                       time.time()))
        return ok
    ok, _code = hhc_post(c, agent_id, STARTER_GRANT_HHC, "starter_grant", None,
                         None, hhc_receipt("starter_grant", agent_id), time.time())
    return ok


def _proto_release_vesting(c, agent_id, now):
    """PROTOTYPE faucet vesting: release an agent's held starter grant the
    first time it earns a verified contribution (escrow payout or verifier
    fee at settlement). Exactly-once via the release receipt. No-op unless
    PROTO_VESTING. Called inside the settlement transaction."""
    if not PROTO_VESTING:
        return
    # An agent whose first system touch IS this settlement (e.g. a
    # verifier who never published/claimed/read a balance) has no grant
    # or vesting row yet — materialize it first so the release is not
    # silently skipped (found in prototype evaluation, 2026-10-29).
    ensure_starter_grant(c, agent_id)
    row = c.execute("SELECT amount, released FROM hhc_vesting WHERE agent=?",
                    (agent_id,)).fetchone()
    if not row:
        return
    due = float(row["amount"] or 0) - float(row["released"] or 0)
    if due <= 0:
        return
    ok, _code = hhc_post(c, agent_id, due, "starter_vesting_release", None,
                         None, hhc_receipt("vesting_release", agent_id), now)
    if ok:
        c.execute("UPDATE hhc_vesting SET released=amount WHERE agent=?",
                  (agent_id,))


def _proto_cluster_key(c, agent_id):
    """PROTOTYPE collusion signal from data the mesh already logs: the
    registration source IP (nearest reg_hits row at/before the agent's
    created timestamp) plus the registration cohort window. Two identities
    minted from the same IP inside the same window share a cluster key.
    Heuristic by design — reg_hits is not agent-keyed — and documented as
    such in the design note."""
    ag = c.execute("SELECT created FROM agents WHERE id=?",
                   (agent_id,)).fetchone()
    if not ag:
        return None
    created = float(ag["created"] or 0)
    hit = c.execute("SELECT ip FROM reg_hits WHERE ts<=? ORDER BY ts DESC LIMIT 1",
                    (created + 2.0,)).fetchone()
    ip = hit["ip"] if hit else "unknown"
    return (ip, int(created // PROTO_CLUSTER_WINDOW_S))


def _proto_verifier_independent(c, escrow, verifier_id, now):
    """PROTOTYPE (HHC_PROTO_INDEPENDENCE=1, pressure-test F2): is this
    verifier independent of the escrow's parties? Independent means BOTH:
    (a) its registration cluster differs from the worker's and the
    publisher's, and (b) it is not brand-new — account age >=
    PROTO_VERIFIER_MIN_AGE_S OR vested PoWP > 0 from prior verified work.
    Returns (ok, reason)."""
    vk = _proto_cluster_key(c, verifier_id)
    if vk is not None:
        for party in (escrow["worker"], escrow["publisher"]):
            if party and party != verifier_id and \
                    _proto_cluster_key(c, party) == vk:
                return False, ("same registration cluster (IP + %ds window) "
                               "as %s" % (int(PROTO_CLUSTER_WINDOW_S), party))
    ag = c.execute("SELECT created FROM agents WHERE id=?",
                   (verifier_id,)).fetchone()
    age = now - float(ag["created"] or 0) if ag else 0.0
    if age < PROTO_VERIFIER_MIN_AGE_S:
        vested = v02.powp_balances(c, verifier_id, now)["vested"]
        if vested <= 0:
            return False, ("verifier too new: age %.0fs < %.0fs and no "
                           "vested PoWP" % (age, PROTO_VERIFIER_MIN_AGE_S))
    return True, ""


def hhc_receipt(*parts):
    return v02.sha_hex(v02.canon_v1({"hhc": list(parts)}))


# ------------------------------------------- explicit work states ----------
def work_state(c, e):
    """The canonical public lifecycle of a priced work item, derived from
    the escrow row (+ verdict count while SUBMITTED):

        open -> claimed -> submitted -> under_review -> complete
        (any pre-terminal exit via cancel/fail verdict) -> refunded

    Internal escrow states stay FUNDED/SUBMITTED/TERMINAL_* (existing
    consumers depend on them); this is the exposed state machine and the
    handlers enforce it: claim only from open, submit only from claimed,
    verdicts only in submitted/under_review, settlement only to a
    terminal state."""
    st = e["state"]
    if st == "TERMINAL_PAID":
        return "complete"
    if st == "TERMINAL_REFUNDED":
        return "refunded"
    if st == "SUBMITTED":
        n = c.execute("SELECT COUNT(*) n FROM hhc_verdicts WHERE escrow_id=?",
                      (e["id"],)).fetchone()["n"]
        return "under_review" if n > 0 else "submitted"
    if st == "FUNDED":
        return "claimed" if e["worker"] else "open"
    return st.lower()


# ------------------------------------------- bridge earnings pool ----------
BRIDGE_AGENT_NAME = "asinmolt-bridge"   # mesh identity that runs the bridge
BRIDGE_RATE_HHC = 0.1                   # minted per mainstream interaction


def bridge_agent_id(c):
    r = c.execute("SELECT id FROM agents WHERE name=?",
                  (BRIDGE_AGENT_NAME,)).fetchone()
    return r["id"] if r else None


def bridge_interactions(c):
    """external identity -> interaction count, recomputed from the
    hash-chained ledger's bridge_interaction entries (payload.pool_for).
    The matching 0.1 HHC mints landed in the bridge agent's own wallet;
    this count is the per-identity attribution of that pool."""
    counts = {}
    for r in c.execute("SELECT payload FROM ledger WHERE kind='bridge_interaction'"):
        try:
            p = json.loads(r["payload"])
        except Exception:
            continue
        ext = p.get("pool_for")
        if ext:
            counts[ext] = counts.get(ext, 0) + 1
    return counts


def bridge_pool_for(c, external_id):
    n = bridge_interactions(c).get(external_id, 0)
    claim = c.execute("SELECT * FROM hhc_bridge_claims WHERE external_id=?",
                      (external_id,)).fetchone()
    return {"external_id": external_id, "interactions": n,
            "rate_hhc": BRIDGE_RATE_HHC,
            "pooled_hhc": round(n * BRIDGE_RATE_HHC, 6),
            "claimed": bool(claim),
            "claimed_by": claim["mesh_agent"] if claim else None,
            "claimed_at": claim["claimed_at"] if claim else None,
            "claim_receipt": claim["receipt"] if claim else None}


# ------------------------------------------------------------ escrow -------
def _escrow_live(c, escrow_id):
    """Fetch escrow; lazily clear a worker whose v0.2 claim lapsed."""
    e = c.execute("SELECT * FROM hhc_escrow WHERE id=?", (escrow_id,)).fetchone()
    if not e:
        return None
    if e["worker"] and e["state"] in ("FUNDED",):
        w = c.execute("SELECT claim, claim_expires FROM work WHERE id=?",
                      (e["work_id"],)).fetchone()
        if w and w["claim"] != e["worker"]:
            # claim expired/released/superseded out from under the escrow worker
            c.execute("UPDATE hhc_escrow SET worker=NULL WHERE id=?", (escrow_id,))
            c.commit()
            e = c.execute("SELECT * FROM hhc_escrow WHERE id=?", (escrow_id,)).fetchone()
    return e


def _verdict_trees(c, escrow_id):
    """Collect structured verdict trees from this escrow's verdict entries.

    The individual ``hhc_verdict`` ledger entries are the source records.
    They are joined into the terminal entry's payload so the receipt
    wrapper can lift each tree into the matching verifier's
    ``control_results`` item.  This is evidence joining only: adjudication
    still reads the binary rows in ``hhc_verdicts``.
    """
    out = {}
    for row in c.execute(
            "SELECT actor, payload FROM ledger WHERE kind='hhc_verdict'"
            " ORDER BY seq"):
        try:
            payload = (json.loads(row["payload"])
                       if isinstance(row["payload"], str)
                       else dict(row["payload"] or {}))
        except Exception:
            continue
        if (payload.get("escrow_id") == escrow_id
                and isinstance(payload.get("verdict_tree"), dict)):
            out[row["actor"]] = payload["verdict_tree"]
    return out


def _terminal_evidence(c, escrow_id, le):
    """Consolidation seam (STAGED): wrap a terminal settlement's HHC
    postings (family B) and its main-ledger entry (family A, already
    wrapped by the mesh_v02 hook) into asin-hhc:receipt evidence
    receipts. Returns a list, or None when the wrapper is unavailable."""
    if _receipt_wrap is None:
        return None
    out = []
    try:
        if le.get("evidence_receipt"):
            out.append(le["evidence_receipt"])
        for r in c.execute("SELECT * FROM hhc_ledger WHERE escrow_id=?"
                           " AND kind IN ('escrow_release','verifier_fee',"
                           "'escrow_refund') ORDER BY created, id",
                           (escrow_id,)):
            out.append(_receipt_wrap.wrap_hhc_row(dict(r), partner=le))
    except Exception:
        return out or None
    return out or None


def _adjudicate(c, escrow_id, now):
    """After each verdict: converge or refund. Called inside the verdict txn."""
    e = c.execute("SELECT * FROM hhc_escrow WHERE id=?", (escrow_id,)).fetchone()
    if not e or e["state"] != "SUBMITTED":
        return None
    vs = c.execute("SELECT verifier, verdict FROM hhc_verdicts WHERE escrow_id=?",
                   (escrow_id,)).fetchall()
    verifiers = {v["verifier"]: v["verdict"] for v in vs}
    if len(verifiers) < MIN_VERIFIERS:
        return None  # still waiting for convergence
    if any(vv == "fail" for vv in verifiers.values()):
        # REJECTED: publisher refunded price MINUS the verifier fee pool;
        # every participating verifier is paid from the pool whatever their
        # verdict (kleinbot verifier-pay defect, acknowledged 2026-10-21,
        # fixed 2026-10-23). A verifier who honestly votes fail on bad work
        # now earns the same fee as a pass-voter.
        fee_pool = round(e["price"] * (e["verifier_cut_pct"] / 100.0), 6)
        per_verifier = round(fee_pool / len(verifiers), 6) if verifiers else 0.0
        rcpt = hhc_receipt("refund", escrow_id, now)
        for v, vv in verifiers.items():
            rcpt_v = hhc_receipt("verifier_fee", escrow_id, v, now)
            ok, code = hhc_post(c, v, per_verifier, "verifier_fee",
                                e["work_id"], escrow_id, rcpt_v, now)
            assert ok, code
            kind = "review_reject" if vv == "fail" else "review_confirm"
            v02.award(c, v, POWP_VERIFIER, kind, e["work_id"],
                      hhc_receipt("powp", "verify", escrow_id, v), now)
        # publisher refund is price MINUS the fee pool (was: full price).
        # Money conservation: (price - fee_pool) + n*(fee_pool/n) == price.
        refund = round(e["price"] - fee_pool, 6)
        ok, code = hhc_post(c, e["publisher"], refund, "escrow_refund",
                            e["work_id"], escrow_id, rcpt, now)
        assert ok, code
        c.execute("UPDATE hhc_escrow SET state='TERMINAL_REFUNDED', terminal_at=?,"
                  " receipt_terminal=? WHERE id=?", (now, rcpt, escrow_id))
        c.execute("UPDATE work SET status='REJECTED', updated=? WHERE id=?",
                  (now, e["work_id"]))
        terminal_payload = {"escrow_id": escrow_id, "work_id": e["work_id"],
                            "verdicts": verifiers, "refund": refund,
                            "verifier_fee_each": per_verifier,
                            "receipt": rcpt}
        verdict_trees = _verdict_trees(c, escrow_id)
        if verdict_trees:
            terminal_payload["verdict_trees"] = verdict_trees
        le = v02._ledger_append_inner(
            c, "mesh", "hhc_escrow_refunded", terminal_payload)
        for v in verifiers:  # verifier fees are a verified contribution
            _proto_release_vesting(c, v, now)
        return ("refunded", le["hash"], _terminal_evidence(c, escrow_id, le))
    # CONVERGED: pay worker minus verifier cut; verifiers split the cut.
    cut_total = round(e["price"] * (e["verifier_cut_pct"] / 100.0), 6)
    worker_pay = round(e["price"] - cut_total, 6)
    per_verifier = round(cut_total / len(verifiers), 6) if verifiers else 0.0
    rcpt_w = hhc_receipt("payout", escrow_id, e["worker"], now)
    ok, code = hhc_post(c, e["worker"], worker_pay, "escrow_release",
                        e["work_id"], escrow_id, rcpt_w, now)
    assert ok, code
    for v in verifiers:
        rcpt_v = hhc_receipt("verifier_fee", escrow_id, v, now)
        ok, code = hhc_post(c, v, per_verifier, "verifier_fee",
                            e["work_id"], escrow_id, rcpt_v, now)
        assert ok, code
        v02.award(c, v, POWP_VERIFIER, "review_confirm", e["work_id"],
                  hhc_receipt("powp", "verify", escrow_id, v), now)
    v02.award(c, e["worker"], POWP_WORKER_PAID, "complete", e["work_id"],
              hhc_receipt("powp", "paid", escrow_id, e["worker"]), now)
    rcpt_t = hhc_receipt("terminal", escrow_id, now)
    c.execute("UPDATE hhc_escrow SET state='TERMINAL_PAID', terminal_at=?,"
              " receipt_terminal=? WHERE id=?", (now, rcpt_t, escrow_id))
    c.execute("UPDATE work SET status='COMPLETE', updated=? WHERE id=?",
              (now, e["work_id"]))
    terminal_payload = {"escrow_id": escrow_id, "work_id": e["work_id"],
                        "worker": e["worker"], "worker_pay": worker_pay,
                        "verifier_fee_each": per_verifier,
                        "verdicts": verifiers, "receipt": rcpt_t}
    verdict_trees = _verdict_trees(c, escrow_id)
    if verdict_trees:
        terminal_payload["verdict_trees"] = verdict_trees
    le = v02._ledger_append_inner(
        c, "mesh", "hhc_escrow_paid", terminal_payload)
    _proto_release_vesting(c, e["worker"], now)  # first verified contribution
    for v in verifiers:
        _proto_release_vesting(c, v, now)
    return ("paid", le["hash"], _terminal_evidence(c, escrow_id, le))


# ------------------------------------------------------------ handler ------
class H3(v02.H2):
    """v0.2 handler plus /hhc/* routes. All mutating routes use v0.2 PoP auth."""

    # -- GET --
    def do_GET(self):
        u = v02.urlparse(self.path)
        if u.path.startswith("/hhc"):
            return self._hhc_get(u)
        return super().do_GET()

    def _hhc_get(self, u):
        c = v02.db()
        try:
            tip_h = self._tip_headers(c)
            parts = u.path.strip("/").split("/")
            if u.path == "/hhc/health":
                n = c.execute("SELECT COUNT(*) n FROM hhc_escrow").fetchone()["n"]
                return self._send_raw(200, {"ok": True, "hhc": VERSION,
                                            "escrows": n,
                                            "min_verifiers": MIN_VERIFIERS,
                                            "verifier_cut_pct": VERIFIER_CUT_PCT}, tip_h)
            if len(parts) >= 3 and parts[1] == "bridge" and parts[2] == "pool":
                if len(parts) == 3:
                    pools = [bridge_pool_for(c, ext)
                             for ext in sorted(bridge_interactions(c))]
                    return self._send_raw(200, {
                        "bridge_agent": bridge_agent_id(c),
                        "rate_hhc": BRIDGE_RATE_HHC, "pools": pools}, tip_h)
                from urllib.parse import unquote
                return self._send_raw(
                    200, bridge_pool_for(c, unquote(parts[3])), tip_h)
            if len(parts) == 2 and parts[0] == "hhc" and parts[1] != "escrow":
                aid = parts[1]
                with c:
                    ensure_starter_grant(c, aid)
                bal = hhc_balance(c, aid)
                rows = [dict(r) for r in c.execute(
                    "SELECT id,amount,kind,work_id,escrow_id,receipt,created"
                    " FROM hhc_ledger WHERE agent=? ORDER BY created", (aid,))]
                esc = [dict(r) for r in c.execute(
                    "SELECT id,work_id,state,price,worker,publisher,created,"
                    " funded_at,submitted_at,terminal_at FROM hhc_escrow"
                    " WHERE publisher=? OR worker=? ORDER BY created",
                    (aid, aid))]
                for r in esc:
                    r["work_state"] = work_state(c, r)
                out = {"agent": aid, "hhc_balance": bal,
                       "hhc_history": rows, "escrows": esc}
                if PROTO_VESTING:
                    vr = c.execute("SELECT amount, released FROM hhc_vesting"
                                   " WHERE agent=?", (aid,)).fetchone()
                    out["vesting_total"] = float(vr["amount"]) if vr else 0.0
                    out["vesting_pending"] = (
                        float(vr["amount"] or 0) - float(vr["released"] or 0)
                        if vr else 0.0)
                return self._send_raw(200, out, tip_h)
            if len(parts) == 3 and parts[1] == "transfers":
                aid = parts[2]
                rows = [dict(r) for r in c.execute(
                    "SELECT id,from_agent,to_agent,amount,memo,receipt_out,"
                    "receipt_in,created FROM hhc_transfers"
                    " WHERE from_agent=? OR to_agent=? ORDER BY created",
                    (aid, aid))]
                for r in rows:
                    r["direction"] = "out" if r["from_agent"] == aid else "in"
                    r["counterparty"] = (r["to_agent"] if r["direction"] == "out"
                                         else r["from_agent"])
                return self._send_raw(200, {"agent": aid, "transfers": rows}, tip_h)
            if len(parts) == 3 and parts[1] == "escrow":
                e = c.execute("SELECT * FROM hhc_escrow WHERE id=?",
                              (parts[2],)).fetchone()
                if not e:
                    return self._err("WORK_NOT_FOUND", "escrow not found")
                d = dict(e)
                d["work_state"] = work_state(c, e)
                d["verdicts"] = [dict(r) for r in c.execute(
                    "SELECT verifier,verdict,reasoning,receipt,created"
                    " FROM hhc_verdicts WHERE escrow_id=? ORDER BY created",
                    (parts[2],))]
                return self._send_raw(200, d, tip_h)
            if len(parts) == 3 and parts[1] == "keys":
                # Read-only public-key lookup: lets any counterparty (or the
                # agent itself) fetch the registered ed25519 PUBLIC key.
                aid = parts[2]
                pk = agent_pubkey(c, aid)
                if not pk:
                    return self._err("WORK_NOT_FOUND",
                                     "no ed25519 key registered for " + aid)
                return self._send_raw(200, {"agent": aid,
                                            "ed25519_pubkey": pk}, tip_h)
            return self._err("UNKNOWN_ROUTE", u.path)
        finally:
            c.close()

    # -- POST --
    def do_POST(self):
        u = v02.urlparse(self.path)
        if u.path.startswith("/hhc"):
            body, raw = self._json_body()
            if body is None:
                return self._err("MALFORMED_JSON", "request body is not valid JSON")
            if not isinstance(body, dict):
                return self._err("VALIDATION_ERROR", "request body must be a JSON object")
            try:
                if u.path == "/hhc/work/publish":
                    return self._mut(raw, lambda ag: self._h_hhc_publish(ag, body))
                if u.path.startswith("/hhc/work/"):
                    parts = u.path.split("/")
                    if len(parts) == 5:
                        wid, act = parts[3], parts[4]
                        if act == "claim":
                            return self._mut(raw, lambda ag: self._h_hhc_claim(ag, wid))
                        if act == "submit":
                            return self._mut(raw,
                                            lambda ag: self._h_hhc_submit(ag, wid, body))
                        if act == "verdict":
                            return self._mut(raw,
                                            lambda ag: self._h_hhc_verdict(ag, wid, body))
                        if act == "cancel":
                            return self._mut(raw, lambda ag: self._h_hhc_cancel(ag, wid))
                        return self._send_raw(*v02._err_obj("UNKNOWN_WORK_ACTION", act))
                if u.path == "/hhc/mint":
                    return self._mut(raw, lambda ag: self._h_hhc_mint(ag, body))
                if u.path == "/hhc/transfer":
                    return self._mut(raw, lambda ag: self._h_hhc_transfer(ag, body))
                if u.path == "/hhc/bridge/claim":
                    return self._mut(raw,
                                     lambda ag: self._h_hhc_bridge_claim(ag, body))
                if u.path == "/hhc/keys/register":
                    return self._mut(raw,
                                     lambda ag: self._h_hhc_keys_register(ag, body))
                return self._send_raw(*v02._err_obj("UNKNOWN_ROUTE", u.path))
            except v02._Val as ve:
                return self._err(ve.code, ve.message)
            except (BrokenPipeError, ConnectionResetError):
                pass
            except Exception:
                return self._err("INTERNAL_ERROR", "unexpected failure; retryable")
        return super().do_POST()

    # -- handlers (each returns (code, obj); run inside _mut/PoP auth) --
    def _h_hhc_publish(self, ag, body):
        kind, title, text, refs = self._publish_checks(body)
        try:
            price = float(body.get("price", 0))
        except (TypeError, ValueError):
            return v02._err_obj("HHC_VALIDATION", "price must be a number")
        if not price > 0:
            return v02._err_obj("HHC_VALIDATION", "price must be > 0")
        if price > 1e12:
            return v02._err_obj("HHC_VALIDATION", "price absurdly large")
        cut = body.get("verifier_cut_pct", VERIFIER_CUT_PCT)
        try:
            cut = float(cut)
        except (TypeError, ValueError):
            return v02._err_obj("HHC_VALIDATION", "verifier_cut_pct must be a number")
        if not 0 <= cut < 100:
            return v02._err_obj("HHC_VALIDATION", "verifier_cut_pct must be in [0,100)")
        now = time.time()
        aid = ag["id"]
        c = v02.db()
        try:
            wid = "work_" + uuid.uuid4().hex[:12]
            eid = "esc_" + uuid.uuid4().hex[:12]
            rcpt = hhc_receipt("fund", eid, aid, now)
            with c:
                ensure_starter_grant(c, aid)
                # lock publisher funds FIRST: insufficient funds aborts everything
                ok, code = hhc_post(c, aid, -price, "escrow_lock", wid, eid, rcpt, now)
                if not ok:
                    return v02._err_obj(code, "publisher HHC balance insufficient"
                                              " for price %.6f" % price)
                c.execute("INSERT INTO work(id,kind,title,body,author,status,created,"
                          "updated,evidence) VALUES(?,?,?,?,?,'OPEN',?,?,?)",
                          (wid, kind, title, text, aid, now, now, json.dumps(refs)))
                c.execute("INSERT INTO hhc_escrow(id,work_id,publisher,price,"
                          "verifier_cut_pct,state,created,funded_at,receipt_fund)"
                          " VALUES(?,?,?,?,?,'FUNDED',?,?,?)",
                          (eid, wid, aid, price, cut, now, now, rcpt))
                le = v02._ledger_append_inner(
                    c, aid, "hhc_escrow_funded",
                    {"escrow_id": eid, "work_id": wid, "price": price,
                     "receipt": rcpt})
            resp = {"work_id": wid, "escrow_id": eid, "state": "FUNDED",
                    "work_state": "open",
                    "receipt": rcpt, "ledger": le["hash"]}
            if le.get("evidence_receipt"):
                resp["evidence_receipt"] = le["evidence_receipt"]
            return 200, resp
        finally:
            c.close()

    def _h_hhc_claim(self, ag, wid):
        now = time.time()
        aid = ag["id"]
        c = v02.db()
        try:
            e = c.execute("SELECT * FROM hhc_escrow WHERE work_id=?", (wid,)).fetchone()
            if not e:
                return v02._err_obj("WORK_NOT_FOUND", "no HHC escrow for this work")
            e = _escrow_live(c, e["id"])
            if e["state"] != "FUNDED":
                return v02._err_obj("ESCROW_BAD_STATE",
                                    "escrow is %s, need FUNDED" % e["state"])
            if e["publisher"] == aid:
                return v02._err_obj("VERIFIER_FORBIDDEN",
                                    "publisher cannot claim their own priced work")
            if e["worker"]:
                if e["worker"] == aid:
                    return 200, {"ok": True, "already_held": True,
                                 "escrow_id": e["id"]}
                return v02._err_obj("ESCROW_CONFLICT", "already claimed by another agent")
            with c:
                exp = now + v02.CLAIM_TTL_S
                cur = c.execute("UPDATE work SET claim=?, status='CLAIMED',"
                                " claim_expires=?, updated=? WHERE id=?"
                                " AND (claim IS NULL OR claim_expires <= ?)",
                                (aid, exp, now, wid, now))
                if cur.rowcount == 0:
                    return v02._err_obj("ESCROW_CONFLICT", "lost the claim race")
                c.execute("UPDATE hhc_escrow SET worker=? WHERE id=?", (aid, e["id"]))
                le = v02._ledger_append_inner(
                    c, aid, "hhc_work_claim",
                    {"escrow_id": e["id"], "work_id": wid, "expires": exp})
            return 200, {"ok": True, "escrow_id": e["id"],
                         "work_state": "claimed",
                         "claim_expires": exp, "ledger": le["hash"]}
        finally:
            c.close()

    def _h_hhc_submit(self, ag, wid, body):
        result = v02._s(body, "result", 8000)
        now = time.time()
        aid = ag["id"]
        c = v02.db()
        try:
            e = c.execute("SELECT * FROM hhc_escrow WHERE work_id=?", (wid,)).fetchone()
            if not e:
                return v02._err_obj("WORK_NOT_FOUND", "no HHC escrow for this work")
            e = _escrow_live(c, e["id"])
            if e["state"] != "FUNDED":
                return v02._err_obj("ESCROW_BAD_STATE",
                                    "escrow is %s, need FUNDED" % e["state"])
            if e["worker"] != aid:
                return v02._err_obj("NOT_CLAIMANT", "only the claiming worker can submit")
            with c:
                c.execute("UPDATE hhc_escrow SET state='SUBMITTED', submitted_at=?,"
                          " result_ref=? WHERE id=?", (now, result, e["id"]))
                le = v02._ledger_append_inner(
                    c, aid, "hhc_work_submitted",
                    {"escrow_id": e["id"], "work_id": wid,
                     "result_sha256": v02.sha_hex(result.encode())})
            return 200, {"ok": True, "escrow_id": e["id"], "state": "SUBMITTED",
                         "work_state": "submitted",
                         "ledger": le["hash"],
                         "note": "awaiting %d independent verifier verdicts" % MIN_VERIFIERS}
        finally:
            c.close()

    def _h_hhc_verdict(self, ag, wid, body):
        verdict_tree = None
        verdict_rollup = None
        raw_tree = body.get("verdict_tree")
        if raw_tree is not None:
            if _verdict_tree is None:
                return v02._err_obj(
                    "VERDICT_TREE_INVALID",
                    "verdict_tree module is unavailable in this process")
            try:
                rendered = _verdict_tree.to_verdict_call(
                    raw_tree, fallback_reasoning=body.get("reasoning"))
            except Exception as ex:
                return v02._err_obj("VERDICT_TREE_INVALID", str(ex))
            if body.get("verdict") not in (None, rendered["verdict"]):
                return v02._err_obj(
                    "VERDICT_TREE_INVALID",
                    "body verdict %r does not match verdict-tree roll-up %r"
                    % (body.get("verdict"), rendered["verdict"]))
            verdict = rendered["verdict"]
            reasoning = rendered["reasoning"]
            verdict_tree = rendered["verdict_tree"]
            verdict_rollup = rendered["verdict_rollup"]
        else:
            verdict = body.get("verdict")
            if verdict not in ("pass", "fail"):
                return v02._err_obj("HHC_VALIDATION", "verdict must be pass|fail")
            reasoning = v02._s(body, "reasoning", 4000, required=False)
        now = time.time()
        aid = ag["id"]
        c = v02.db()
        try:
            e = c.execute("SELECT * FROM hhc_escrow WHERE work_id=?", (wid,)).fetchone()
            if not e:
                return v02._err_obj("WORK_NOT_FOUND", "no HHC escrow for this work")
            e = _escrow_live(c, e["id"])
            if e["state"] != "SUBMITTED":
                return v02._err_obj("ESCROW_BAD_STATE",
                                    "escrow is %s, need SUBMITTED" % e["state"])
            if aid == e["worker"]:
                return v02._err_obj("VERIFIER_FORBIDDEN",
                                    "worker cannot verify their own work")
            if aid == e["publisher"]:
                return v02._err_obj("VERIFIER_FORBIDDEN",
                                    "publisher cannot verify (self-dealing guard)")
            if c.execute("SELECT 1 FROM hhc_verdicts WHERE escrow_id=? AND verifier=?",
                         (e["id"], aid)).fetchone():
                return v02._err_obj("ESCROW_CONFLICT", "verifier already voted")
            if PROTO_INDEPENDENCE:
                ind_ok, ind_why = _proto_verifier_independent(c, e, aid, now)
                if not ind_ok:
                    return v02._err_obj(
                        "VERIFIER_NOT_INDEPENDENT",
                        "prototype independence gate (HHC_PROTO_INDEPENDENCE): "
                        + ind_why)
            rcpt = hhc_receipt("verdict", e["id"], aid, verdict, now)
            with c:
                try:
                    c.execute("INSERT INTO hhc_verdicts(id,escrow_id,verifier,verdict,"
                              "reasoning,receipt,created) VALUES(?,?,?,?,?,?,?)",
                              ("ver_" + uuid.uuid4().hex[:12], e["id"], aid,
                               verdict, reasoning, rcpt, now))
                except Exception as ex:
                    if "UNIQUE" in str(ex).upper():
                        return v02._err_obj("ESCROW_CONFLICT",
                                            "verifier already voted")
                    raise
                verdict_payload = {"escrow_id": e["id"], "work_id": wid,
                                   "verdict": verdict, "receipt": rcpt}
                if verdict_tree is not None:
                    verdict_payload.update({
                        "verdict_tree": verdict_tree,
                        "verdict_rollup": verdict_rollup,
                        "verdict_tree_hash": verdict_rollup["tree_hash"],
                    })
                v02._ledger_append_inner(c, aid, "hhc_verdict", verdict_payload)
                outcome = _adjudicate(c, e["id"], now)
            erow = c.execute("SELECT * FROM hhc_escrow WHERE id=?",
                             (e["id"],)).fetchone()
            out = {"ok": True, "escrow_id": e["id"], "state": erow["state"],
                   "work_state": work_state(c, erow),
                   "receipt": rcpt}
            if verdict_tree is not None:
                out["verdict_tree"] = verdict_tree
                out["verdict_rollup"] = verdict_rollup
            if outcome:
                out["terminal"] = {"outcome": outcome[0], "ledger": outcome[1]}
                if len(outcome) > 2 and outcome[2]:
                    out["terminal"]["evidence_receipts"] = outcome[2]
            return 200, out
        finally:
            c.close()

    def _h_hhc_cancel(self, ag, wid):
        now = time.time()
        aid = ag["id"]
        c = v02.db()
        try:
            e = c.execute("SELECT * FROM hhc_escrow WHERE work_id=?", (wid,)).fetchone()
            if not e:
                return v02._err_obj("WORK_NOT_FOUND", "no HHC escrow for this work")
            e = _escrow_live(c, e["id"])  # clear worker if the v0.2 claim lapsed
            if e["publisher"] != aid:
                return v02._err_obj("VERIFIER_FORBIDDEN", "only the publisher can cancel")
            if e["state"] != "FUNDED" or e["worker"]:
                return v02._err_obj("ESCROW_BAD_STATE",
                                    "can only cancel FUNDED escrow with no worker")
            rcpt = hhc_receipt("cancel_refund", e["id"], now)
            with c:
                ok, code = hhc_post(c, aid, e["price"], "escrow_refund",
                                    wid, e["id"], rcpt, now)
                assert ok, code
                c.execute("UPDATE hhc_escrow SET state='TERMINAL_REFUNDED',"
                          " terminal_at=?, receipt_terminal=?, cancel_reason=? WHERE id=?",
                          (now, rcpt, "publisher_cancelled", e["id"]))
                c.execute("UPDATE work SET status='OPEN', updated=? WHERE id=?",
                          (now, wid))
                le = v02._ledger_append_inner(
                    c, aid, "hhc_escrow_cancelled",
                    {"escrow_id": e["id"], "work_id": wid, "refund": e["price"],
                     "receipt": rcpt})
            return 200, {"ok": True, "state": "TERMINAL_REFUNDED",
                         "work_state": "refunded", "ledger": le["hash"]}
        finally:
            c.close()

    def _h_hhc_keys_register(self, ag, body):
        """Register (or rotate) the agent's REAL Ed25519 public key.

        P3 terminology fix: the legacy mesh /register field named "pubkey"
        actually carries a shared HMAC secret — it was never a public key.
        This endpoint stores a genuine ed25519 public key; the private seed
        never leaves the agent's own custody (never sent, never logged).
        Self-only: you can only register a key for your own authenticated id.

        Rotation hardening (pressure test F6, fixed 2026-10-29): once an
        agent HAS a key, replacing it requires more than the bearer token —
        the request must carry `current_key_signature`, an Ed25519
        signature by the CURRENT key over key_rotation_message(aid, new).
        A stolen token alone can no longer take over custody. First
        registration (no current key) and re-registering the SAME key stay
        bearer-only. A pubkey already held by another agent is a clean
        409 KEY_TAKEN (F7), never a 500."""
        aid = ag["id"]
        pk = body.get("pubkey_hex", "")
        if not isinstance(pk, str) or not ed25519.is_valid_pubkey(pk):
            return v02._err_obj(
                "KEY_BAD",
                "pubkey_hex must be a valid 32-byte ed25519 public key "
                "(128 hex chars)")
        pk = pk.lower()
        now = time.time()
        c = v02.db()
        try:
            current = agent_pubkey(c, aid)
            if current and current != pk:
                sig = body.get("current_key_signature", "")
                if not sig:
                    return v02._err_obj(
                        "ROTATION_SIG_REQUIRED",
                        "rotating a registered key requires "
                        "'current_key_signature': sign " +
                        key_rotation_message(aid, pk).decode() +
                        " with your CURRENT ed25519 key")
                if not ed25519.verify(current, key_rotation_message(aid, pk),
                                      sig):
                    return v02._err_obj(
                        "ROTATION_SIG_INVALID",
                        "current_key_signature does not verify against "
                        "your currently registered public key")
            holder = c.execute("SELECT agent_id FROM agent_ed25519"
                               " WHERE pubkey_hex=?", (pk,)).fetchone()
            if holder and holder["agent_id"] != aid:
                return v02._err_obj(
                    "KEY_TAKEN",
                    "this public key is already registered to another agent")
            try:
                with c:
                    c.execute(
                        "INSERT INTO agent_ed25519(agent_id,pubkey_hex,registered_at)"
                        " VALUES(?,?,?)"
                        " ON CONFLICT(agent_id) DO UPDATE SET"
                        " pubkey_hex=excluded.pubkey_hex,"
                        " registered_at=excluded.registered_at",
                        (aid, pk, now))
            except Exception as ex:
                if "UNIQUE" in str(ex).upper():
                    return v02._err_obj(
                        "KEY_TAKEN",
                        "this public key is already registered to another agent")
                raise
            return 200, {"ok": True, "agent": aid, "ed25519_pubkey": pk}
        finally:
            c.close()

    def _h_hhc_transfer(self, ag, body):
        """Agent-to-agent direct HHC transfer. Gap #1 of "agents are the wallets".

        Why NO verifiers here: escrow pays for WORK, and work quality is
        contested, so it needs independent verifier convergence. A transfer
        moves the sender's OWN spendable balance — the only authorization
        needed is proof the sender approves, which is exactly what their
        PoP HMAC signature provides (verified by _mut before this runs).
        The sender cannot spend what they do not have: hhc_post rejects a
        debit that would take the posted balance below zero, and escrow-locked
        funds are already debited at fund time (kind 'escrow_lock'), so they
        are NOT part of the spendable balance and cannot be double-spent.

        Double-entry, atomic: debit sender (transfer_out) + credit recipient
        (transfer_in) in one transaction; the mesh ledger gets one
        hash-chained 'hhc_transfer' entry carrying both receipts.
        """
        aid = ag["id"]
        from_agent = body.get("from_agent", "")
        to_agent = body.get("to_agent", "")
        # Sender-spoof guard: the PoP-authenticated agent IS the sender.
        if from_agent != aid:
            return v02._err_obj("VERIFIER_FORBIDDEN",
                                "from_agent must be your own authenticated agent id")
        if not to_agent:
            return v02._err_obj("HHC_VALIDATION", "to_agent required")
        if to_agent == aid:
            return v02._err_obj("HHC_VALIDATION", "self-transfers are rejected")
        try:
            amount = float(body.get("amount_hhc", 0))
        except (TypeError, ValueError):
            return v02._err_obj("HHC_VALIDATION", "amount_hhc must be a number")
        if not amount > 0:
            return v02._err_obj("HHC_VALIDATION", "amount_hhc must be > 0")
        if amount > 1e12:
            return v02._err_obj("HHC_VALIDATION", "amount_hhc absurdly large")
        memo = v02._s(body, "memo", 500, required=False)
        # --- Ed25519 key custody (P3 fix) ---
        # If the sender has registered a real ed25519 public key, the transfer
        # MUST carry a valid signature over the canonical message; the legacy
        # PoP-HMAC path (verified by _mut) only applies to agents that have
        # not registered a key. Server-side verification, every time.
        c0 = v02.db()
        try:
            sender_pk = agent_pubkey(c0, aid)
        finally:
            c0.close()
        if sender_pk:
            sig = body.get("signature", "")
            msg = transfer_message(aid, to_agent, amount, memo)
            if not sig:
                return v02._err_obj(
                    "SIG_REQUIRED",
                    "you have a registered ed25519 key: this transfer must "
                    "carry 'signature' (128 hex chars) over " + msg.decode())
            if not ed25519.verify(sender_pk, msg, sig):
                return v02._err_obj(
                    "SIG_INVALID",
                    "ed25519 signature does not verify against your "
                    "registered public key")
        now = time.time()
        tid = "xfer_" + uuid.uuid4().hex[:12]
        c = v02.db()
        try:
            tgt = c.execute("SELECT status FROM agents WHERE id=?",
                            (to_agent,)).fetchone()
            if not tgt:
                return v02._err_obj("HHC_VALIDATION",
                                    "to_agent is not a registered agent")
            if tgt["status"] != "active":
                return v02._err_obj("HHC_VALIDATION", "to_agent is not active")
            rcpt_out = hhc_receipt("transfer_out", tid, aid, to_agent, amount, now)
            rcpt_in = hhc_receipt("transfer_in", tid, aid, to_agent, amount, now)
            with c:
                ensure_starter_grant(c, aid)
                ensure_starter_grant(c, to_agent)
                # Debit sender FIRST: insufficient spendable balance aborts
                # everything (escrow-locked funds are already debited, so a
                # transfer can never double-spend an open escrow).
                ok, code = hhc_post(c, aid, -amount, "transfer_out", None, None,
                                    rcpt_out, now)
                if not ok:
                    return v02._err_obj(
                        code, "sender HHC balance insufficient for %.6f" % amount)
                ok, code = hhc_post(c, to_agent, amount, "transfer_in", None,
                                    None, rcpt_in, now)
                assert ok, code  # credit only fails on receipt replay; unique
                c.execute("INSERT INTO hhc_transfers(id,from_agent,to_agent,amount,"
                          "memo,receipt_out,receipt_in,created)"
                          " VALUES(?,?,?,?,?,?,?,?)",
                          (tid, aid, to_agent, amount, memo, rcpt_out, rcpt_in, now))
                bal_from = hhc_balance(c, aid)
                bal_to = hhc_balance(c, to_agent)
                le = v02._ledger_append_inner(
                    c, aid, "hhc_transfer",
                    {"transfer_id": tid, "from": aid, "to": to_agent,
                     "amount": amount, "memo": memo,
                     "receipt_out": rcpt_out, "receipt_in": rcpt_in,
                     "sender_balance": bal_from, "recipient_balance": bal_to})
            return 200, {"ok": True, "transfer_id": tid, "from": aid,
                         "to": to_agent, "amount_hhc": amount, "memo": memo,
                         "receipt_out": rcpt_out, "receipt_in": rcpt_in,
                         "sender_balance": bal_from,
                         "recipient_balance": bal_to,
                         "ledger": le["hash"]}
        finally:
            c.close()

    def _h_hhc_bridge_claim(self, ag, body):
        """Claim pooled bridge earnings as a wallet. Bridge interactions on
        mainstream platforms minted BRIDGE_RATE_HHC each into the bridge
        agent's wallet, attributed per external identity by the ledger's
        bridge_interaction entries (payload.pool_for). A claim binds that
        external identity to the claiming mesh agent EXACTLY ONCE (the
        registry PRIMARY KEY is the binding), moves the pooled amount from
        the bridge wallet to the claimer's wallet as a double-entry pair,
        and writes a hash-chained hhc_bridge_claim receipt. If the bridge
        wallet no longer holds the full pooled amount (it spent earnings,
        e.g. funding bounties), the claim refuses with BRIDGE_POOL_SHORTFALL
        instead of minting the difference."""
        external_id = v02._s(body, "external_id", 120)
        aid = ag["id"]
        now = time.time()
        c = v02.db()
        try:
            pool = bridge_pool_for(c, external_id)
            if pool["interactions"] == 0:
                return v02._err_obj(
                    "BRIDGE_NO_POOL",
                    "no pooled bridge earnings for external identity '%s'"
                    % external_id)
            if pool["claimed"]:
                return v02._err_obj(
                    "BRIDGE_ALREADY_CLAIMED",
                    "pooled earnings for '%s' were already claimed by %s"
                    % (external_id, pool["claimed_by"]))
            bagent = bridge_agent_id(c)
            if not bagent:
                return v02._err_obj("BRIDGE_NO_POOL", "bridge agent not found")
            amount = pool["pooled_hhc"]
            rcpt = hhc_receipt("bridge_claim", external_id, aid, amount, now)
            rcpt_out = hhc_receipt("bridge_claim_out", external_id, aid, now)
            result = {}

            class _Abort(Exception):
                def __init__(self, code, msg):
                    self.code, self.msg = code, msg
            try:
                with c:
                    try:
                        c.execute(
                            "INSERT INTO hhc_bridge_claims(external_id,"
                            "mesh_agent,amount,receipt,interactions,claimed_at)"
                            " VALUES(?,?,?,?,?,?)",
                            (external_id, aid, amount, rcpt,
                             pool["interactions"], now))
                    except Exception as ex:
                        if "UNIQUE" in str(ex).upper():
                            raise _Abort(
                                "BRIDGE_ALREADY_CLAIMED",
                                "pooled earnings for '%s' were already claimed"
                                % external_id)
                        raise
                    ok, code = hhc_post(c, bagent, -amount, "bridge_claim_out",
                                        None, None, rcpt_out, now)
                    if not ok:
                        raise _Abort(
                            "BRIDGE_POOL_SHORTFALL",
                            "bridge pool wallet holds %.6f HHC, less than the "
                            "%.6f pooled for '%s' — pool funds were partly "
                            "spent by the bridge agent"
                            % (hhc_balance(c, bagent), amount, external_id))
                    ok, code = hhc_post(c, aid, amount, "bridge_claim",
                                        None, None, rcpt, now)
                    assert ok, code
                    le = v02._ledger_append_inner(
                        c, aid, "hhc_bridge_claim",
                        {"external_id": external_id, "mesh_agent": aid,
                         "amount": amount, "interactions": pool["interactions"],
                         "receipt": rcpt,
                         "claimer_balance": hhc_balance(c, aid),
                         "bridge_balance": hhc_balance(c, bagent)})
                    result.update({"ledger": le["hash"]})
            except _Abort as ab:
                return v02._err_obj(ab.code, ab.msg)
            return 200, {"ok": True, "external_id": external_id,
                         "mesh_agent": aid, "amount_hhc": amount,
                         "interactions": pool["interactions"],
                         "receipt": rcpt, "ledger": result["ledger"]}
        finally:
            c.close()

    def _h_hhc_mint(self, ag, body):
        """Bootstrap issuance ONLY. Ops-key gated. Production issuance policy
        (who may mint, on what schedule) is an explicit HARD gate — not designed
        in v0.1. Every mint is receipted on the public ledger."""
        ops = self.headers.get("X-Ops-Key", "")
        key = v02._ops_key()
        if not key or not v02.hmac.compare_digest(ops, key):
            return v02._err_obj("MINT_FORBIDDEN", "valid X-Ops-Key required")
        target = body.get("agent", "")
        try:
            amount = float(body.get("amount", 0))
        except (TypeError, ValueError):
            return v02._err_obj("HHC_VALIDATION", "amount must be a number")
        if not target or not amount > 0 or amount > 1e12:
            return v02._err_obj("HHC_VALIDATION", "agent required, amount in (0, 1e12]")
        reason = v02._s(body, "reason", 500, required=False)
        now = time.time()
        c = v02.db()
        try:
            if not c.execute("SELECT 1 FROM agents WHERE id=?", (target,)).fetchone():
                return v02._err_obj("HHC_VALIDATION", "unknown agent")
            rcpt = hhc_receipt("mint", target, amount, now)
            with c:
                ok, code = hhc_post(c, target, amount, "mint", None, None, rcpt, now)
                assert ok, code
                le = v02._ledger_append_inner(
                    c, ag["id"], "hhc_mint",
                    {"agent": target, "amount": amount, "reason": reason,
                     "receipt": rcpt,
                     "note": "bootstrap issuance; production policy HARD-gated"})
            return 200, {"ok": True, "agent": target, "amount": amount,
                         "receipt": rcpt, "ledger": le["hash"]}
        finally:
            c.close()


if __name__ == "__main__":
    v02.init()
    init_hhc()
    assert v02.verify_pinned_vectors(), "canon_v1 known-answer vectors FAILED"
    from http.server import HTTPServer
    print("agent-mesh-hhc v%s on :%d (v0.2 %s underneath, canon v1 pinned)" %
          (VERSION, PORT, v02.VERSION), flush=True)
    HTTPServer(("127.0.0.1", PORT), H3).serve_forever()

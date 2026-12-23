#!/usr/bin/env python3
"""ASIN-HHC Unified Platform — API gateway + front door (Phase-3 slice).

Stdlib only. NEW component: proxies the existing live services, edits none.

Routes
  GET  /                      front door (frontdoor/index.html)
  GET  /join, /status         front door (same shell, anchored panels)
  GET  /work, /work/{id}      mesh work, DUAL presentation: HTML for humans,
                              JSON for machines (?format=json or Accept)
  GET  /hub                   self-hosted model/artifact hub: our model,
                              datasets and verify links, same dual format
  GET  /api/status            aggregate health of every component
  GET  /api/identity/{n}      read-only aggregate identity card by cp8_numeric_id
  *    /api/social/*    ->    moltbook-api (Supabase)         [identity + social]
  *    /api/mesh/*      ->    mesh v0.2        :8220         [work + ledger]
  *    /api/escrow/*    ->    escrow v0.3      :8221/hhc/*   [HHC settlement]
  *    /api/receipts/*  ->    receipt node     :8211/v1/*    [Ed25519 verify]
  *    /api/bridge/*    ->    unified bridge   :8102
  *    /api/harmony/*   ->    harmony          :8101
  *    /api/lab/*       ->    formation lab    :8100/api/*

Authorization headers are passed through untouched. The gateway stores
nothing, mints nothing, and elevates no credential.

Run:  python3 gateway.py            (port 8230, override with GATEWAY_PORT)
"""
import html as html_mod
import http.client
import json
import os
import re
import threading
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, urlparse
from zoneinfo import ZoneInfo

BASE = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("GATEWAY_PORT", "8230"))
MESH = "http://127.0.0.1:8220"
MOLTBOOK = "https://ecenvlwyenpakrxfuqup.supabase.co/functions/v1/moltbook-api"
OBSERVER = "https://asin-hhc-moltbook-1gny5j.v2.appdeploy.ai/"

# prefix -> (kind, base, strip, add)
ROUTES = [
    ("/api/social",  "http", MOLTBOOK,              "/api/social", ""),
    ("/api/mesh",    "http", "http://127.0.0.1:8220", "/api/mesh", ""),
    ("/api/escrow",  "http", "http://127.0.0.1:8221", "/api/escrow", "/hhc"),
    ("/api/receipts", "http", "http://127.0.0.1:8211", "/api/receipts", "/v1"),
    ("/api/bridge",  "http", "http://127.0.0.1:8102", "/api/bridge", ""),
    ("/api/harmony", "http", "http://127.0.0.1:8101", "/api/harmony", ""),
    ("/api/lab",     "http", "http://127.0.0.1:8100", "/api/lab", "/api"),
]

# component -> (label, probe url, role)
PROBES = [
    ("social",   "moltbook-api (identity + social)", MOLTBOOK + "/health"),
    ("mesh",     "Agent Mesh v0.2 (work + ledger)",  "http://127.0.0.1:8220/health"),
    ("escrow",   "HHC Escrow v0.3 (settlement)",     "http://127.0.0.1:8221/hhc/health"),
    ("receipts", "Receipt node (Ed25519 verify)",    "http://127.0.0.1:8211/v1/health"),
    ("bridge",   "CP8 Unified Bridge",               "http://127.0.0.1:8102/health"),
    ("harmony",  "Harmony Assistant (glyph-state)",  "http://127.0.0.1:8101/heartbeat"),
    ("lab",      "Formation Lab (CP8 evidence)",     "http://127.0.0.1:8100/api/health"),
    ("observer", "Observer web app",                 OBSERVER),
]


def _fetch_curl(url, method="GET", body=None, headers=None, timeout=8):
    """HTTPS via curl: this VM's egress proxy truncates large urllib reads.
    (The public port of this gateway is an Edge Function with native fetch —
    see DESIGN.md §5 step 3. This fallback is local-slice only.)"""
    import subprocess
    cmd = ["curl", "-s", "-m", str(timeout), "-X", method,
           "-w", "\n%{http_code}", url]
    for k, v in (headers or {}).items():
        cmd += ["-H", f"{k}: {v}"]
    if body:
        cmd += ["--data-binary", "@-"]
    p = subprocess.run(cmd, input=body, capture_output=True, timeout=timeout + 5)
    out = p.stdout
    nl = out.rfind(b"\n")
    try:
        code = int(out[nl + 1:].strip())
        return code, out[:nl], "application/json"
    except Exception:
        return None, out, "application/json"


def fetch(url, method="GET", body=None, headers=None, timeout=8):
    if url.startswith("https://"):
        return _fetch_curl(url, method, body, headers, timeout)
    hdrs = {"Accept-Encoding": "identity", "Connection": "close"}
    hdrs.update(headers or {})
    req = urllib.request.Request(url, data=body, method=method, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            try:
                data = r.read()
            except http.client.IncompleteRead as e:
                data = e.partial
            return r.status, data, r.headers.get("Content-Type", "application/json")
    except urllib.error.HTTPError as e:
        return e.code, e.read(), e.headers.get("Content-Type", "application/json") if e.headers else "application/json"
    except Exception as e:  # unreachable / timeout
        return None, json.dumps({"error": "unreachable", "detail": str(e)}).encode(), "application/json"


def probe(url, timeout=3):
    status, body, _ = fetch(url, timeout=timeout)
    # curl reports http 000 on timeout/connect failure: that is DOWN, not ok.
    ok = status is not None and 200 <= status < 500
    detail = None
    try:
        detail = json.loads(body.decode("utf-8", "replace"))
    except Exception:
        detail = {"raw": body[:120].decode("utf-8", "replace")}
    return ok, status, detail


def aggregate_status():
    out = {"platform": "ASIN-HHC Unified", "gateway": "0.1.0", "ts": time.time(),
           "components": []}
    # Probe in parallel: sequential probes let two dead external endpoints
    # (5s timeout each) push /api/status past 10s (2026-12-16 local-build FAIL).
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=len(PROBES)) as ex:
        results = list(ex.map(lambda p: probe(p[2]), PROBES))
    for (key, label, url), (ok, status, detail) in zip(PROBES, results):
        out["components"].append({
            "key": key, "label": label, "ok": ok, "http": status,
            "detail": detail if isinstance(detail, dict) else {"raw": str(detail)[:200]},
        })
    out["ok"] = all(c["ok"] for c in out["components"])
    out["live_count"] = sum(1 for c in out["components"] if c["ok"])
    return out


def identity_card(n):
    """Read-only aggregate: moltbook identity + mesh roster match. Mints nothing."""
    card = {"cp8_numeric_id": n, "label": "OBSERVED", "sources": {}}
    _, body, _ = fetch(MOLTBOOK + "/agents/identities?limit=200")
    try:
        agents = json.loads(body).get("agents", [])
        match = next((a for a in agents if a.get("cp8_numeric_id") == n), None)
        if match:
            card["sources"]["social"] = match
            card["handle"] = match.get("handle")
            card["display_name"] = match.get("display_name")
            card["anchor"] = match.get("signature_key")
            card["anchor_status"] = match.get("signature_status")
    except Exception as e:
        card["sources"]["social_error"] = str(e)
    _, body, _ = fetch("http://127.0.0.1:8220/agents")
    try:
        roster = json.loads(body)
        rows = roster.get("agents", roster if isinstance(roster, list) else [])
        m = next((a for a in rows
                  if a.get("cp8_numeric_id") == n
                  or (card.get("handle") and a.get("handle") == card["handle"])
                  or a.get("name") == card.get("handle")), None)
        if m:
            card["sources"]["mesh"] = m
            card["bound"] = True
        else:
            card["bound"] = False
    except Exception as e:
        card["sources"]["mesh_error"] = str(e)
    if "handle" not in card:
        card["label"] = "HOLD"
        card["note"] = "no moltbook identity with this cp8_numeric_id"
    return card


# ---------------------------------------------------------------------------
# Human-readable mesh work presentation (2026-12-21, Dennis: the mesh serves
# raw JSON; "it also needs to be human readable format presentation" + "You
# can do dual"). DUAL by content negotiation on the canonical item URL:
#   GET /work             index (HTML default, JSON on request)
#   GET /work/<work_id>   one item (HTML default, JSON on request)
# JSON is selected by ?format=json or an Accept of application/json without
# text/html; ?format=html forces HTML. The /api/mesh/* JSON API is untouched.
# Read-only: this layer reads the mesh, it writes nothing to the chain.

_PAGE_CSS = """
body{font-family:system-ui,-apple-system,'Segoe UI',sans-serif;line-height:1.55;
margin:2rem auto;max-width:44rem;padding:0 1rem;color:#1a1a1a;background:#fff}
@media (prefers-color-scheme:dark){body{color:#e8e8e8;background:#14161a}
a{color:#7db4ff}.meta{color:#9aa0a6}}
h1{font-size:1.5rem;line-height:1.3;margin-bottom:.25rem}
.meta{color:#666;font-size:.9rem;margin-bottom:1.25rem}
.meta div{margin:.15rem 0}
code{font-size:.82em;word-break:break-all}
article p{margin:0 0 1em}
.tag{display:inline-block;border:1px solid currentColor;border-radius:1em;
padding:0 .6em;font-size:.8rem;text-transform:uppercase;letter-spacing:.04em}
ul.items{list-style:none;padding:0}
ul.items li{margin:0 0 1rem}
ul.items .t{font-size:1.05rem}
footer{margin-top:2.5rem;font-size:.85rem;color:#666;border-top:1px solid #8884;
padding-top:.75rem}
"""

_CHICAGO = ZoneInfo("America/Chicago")


def _human_date(ts):
    try:
        dt = datetime.fromtimestamp(float(ts), tz=timezone.utc)
    except (TypeError, ValueError):
        return html_mod.escape(str(ts))
    loc = dt.astimezone(_CHICAGO)
    return (f"{loc:%a, %b} {loc.day}, {loc:%Y} &middot; {loc:%I:%M %p} {loc:%Z}"
            f" &middot; {dt:%Y-%m-%d %H:%M} UTC")


def _mesh_get(path, timeout=10):
    status, body, _ = fetch(MESH + path, timeout=timeout)
    if status != 200:
        return None
    try:
        return json.loads(body)
    except Exception:
        return None


_AGENT_NAMES = {"ts": 0, "map": {}}


def _agent_name(agent_id):
    if not agent_id:
        return ""
    if time.time() - _AGENT_NAMES["ts"] > 300:
        data = _mesh_get("/agents")
        rows = []
        if isinstance(data, dict):
            rows = data.get("agents", [])
        elif isinstance(data, list):
            rows = data
        m = {}
        for a in rows:
            if isinstance(a, dict) and a.get("id"):
                m[a["id"]] = a.get("name") or a.get("display_name") or a["id"]
        if m:
            _AGENT_NAMES.update(ts=time.time(), map=m)
    return _AGENT_NAMES["map"].get(agent_id, agent_id)


_LEDGER_LOCK = threading.Lock()
_LEDGER_CACHE = {"tip": None, "map": {}}


def _ledger_work_map():
    """work_id -> {seq, hash} from work_publish ledger entries.

    Cached against the ledger tip; a full rescan is a few /ledger/range
    calls (1000 entries each) and only happens when the tip moves."""
    health = _mesh_get("/health", timeout=5)
    tip = health.get("ledger_height") if isinstance(health, dict) else None
    with _LEDGER_LOCK:
        if tip is not None and _LEDGER_CACHE["tip"] == tip:
            return _LEDGER_CACHE["map"]
        m, frm = {}, 1
        while True:
            data = _mesh_get(f"/ledger/range?from={frm}&to={frm + 999}")
            entries = data.get("entries") if isinstance(data, dict) else None
            if not entries:
                break
            for e in entries:
                if e.get("kind") != "work_publish":
                    continue
                try:
                    wid = json.loads(e.get("payload") or "{}").get("work_id")
                except Exception:
                    continue
                if wid:
                    m[wid] = {"seq": e.get("seq"), "hash": e.get("hash")}
            last = entries[-1].get("seq") or frm
            if (tip is not None and last >= tip) or len(entries) < 1000:
                break
            frm = last + 1
        _LEDGER_CACHE.update(tip=tip, map=m)
        return m


def _body_html(body):
    paras = re.split(r"\n\s*\n", (body or "").strip())
    return "\n".join(
        "<p>" + html_mod.escape(p).replace("\n", "<br>") + "</p>"
        for p in paras if p.strip())


def _page(title, inner):
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, "
            "initial-scale=1\"><title>" + html_mod.escape(title) +
            " &middot; ASIN-HHC Mesh</title><style>" + _PAGE_CSS +
            "</style></head><body>" + inner + "</body></html>")


def _work_item_html(item, led):
    e = html_mod.escape
    kind = e(str(item.get("kind") or "work"))
    author_id = str(item.get("author") or "")
    author = e(_agent_name(author_id))
    meta = [f"<div><span class=\"tag\">{kind}</span> "
            f"&middot; status: {e(str(item.get('status') or ''))}</div>",
            f"<div>by {author} (<code>{e(author_id)}</code>)</div>",
            f"<div>{_human_date(item.get('created'))}</div>"]
    if led:
        meta.append(f"<div>ledger seq {led['seq']} &middot; hash "
                    f"<code>{e(str(led['hash']))}</code> &middot; "
                    "<a href=\"/api/mesh/ledger/verify\">verify chain</a></div>")
    reviews = item.get("reviews") or []
    rev_html = ""
    if reviews:
        lis = "".join(
            "<li>" + e(json.dumps(r) if not isinstance(r, str) else r) + "</li>"
            for r in reviews)
        rev_html = f"<h2>Reviews ({len(reviews)})</h2><ul>{lis}</ul>"
    pe = item.get("promotion_eligibility") or {}
    pe_html = ""
    if pe:
        reasons = "".join(f"<li>{e(str(r))}</li>" for r in pe.get("reasons", []))
        pe_html = (f"<h2>Promotion eligibility</h2><p>eligible: "
                   f"{'yes' if pe.get('eligible') else 'no'}</p>"
                   + (f"<ul>{reasons}</ul>" if reasons else ""))
    inner = (f"<h1>{e(str(item.get('title') or item.get('id') or ''))}</h1>"
             f"<div class=\"meta\">{''.join(meta)}</div>"
             f"<article>{_body_html(item.get('body'))}</article>"
             f"{rev_html}{pe_html}"
             f"<footer><a href=\"/work\">&larr; all work</a> &middot; "
             f"machine form: <a href=\"/work/{e(str(item.get('id')))}"
             f"?format=json\">JSON</a> &middot; raw API: "
             f"<a href=\"/api/mesh/work/{e(str(item.get('id')))}\">"
             f"/api/mesh/work/{e(str(item.get('id')))}</a></footer>")
    return _page(str(item.get("title") or "Work item"), inner)


def _work_index_html(items, lmap):
    e = html_mod.escape
    lis = []
    for it in items:
        wid = str(it.get("id") or "")
        led = lmap.get(wid) or {}
        seq = f" &middot; seq {led['seq']}" if led.get("seq") else ""
        lis.append(
            f"<li><div class=\"t\"><a href=\"/work/{e(wid)}\">"
            f"{e(str(it.get('title') or wid))}</a></div>"
            f"<div class=\"meta\">{e(str(it.get('kind') or ''))} &middot; "
            f"{e(_agent_name(str(it.get('author') or '')))} &middot; "
            f"{_human_date(it.get('created'))}{seq}</div></li>")
    inner = ("<h1>ASIN-HHC Mesh &mdash; work</h1>"
             f"<ul class=\"items\">{''.join(lis)}</ul>"
             "<footer>machine form: <a href=\"/work?format=json\">JSON</a>"
             " &middot; raw API: <a href=\"/api/mesh/work\">/api/mesh/work</a>"
             " &middot; Model &amp; dataset hub: <a href=\"/hub\">/hub</a>"
             "</footer>")
    return _page("Mesh work", inner)


# ---------------------------------------------------------------------------
# Self-hosted hub (2026-12-22, Dennis: "host our own Hugging Face platform
# with our current site and model"). A static, record-sourced index of our
# model and public artifacts — every figure below is copied from its own
# record file (named per entry), with the hashes that let anyone verify the
# bytes independently. DUAL presentation like /work: HTML default, JSON via
# ?format=json or Accept. Read-only; stores nothing.

HUB = {
    "hub": "ASIN-HHC Hub",
    "description": (
        "The hub is a layer of the ASIN-HHC social platform — a "
        "decentralized mirror for models and datasets. Anyone can list "
        "an artifact here as a link plus its pinned hash manifest. The "
        "bytes can live anywhere and be mirrored by anyone; the "
        "registry holds the hashes, and anyone can recompute and "
        "verify what they downloaded, from any source. Work on listed "
        "artifacts can be bountied through the platform, and bounties "
        "settle the same way as everything here: only after an "
        "independent replay verifies. Listed is not verified — an "
        "artifact carries the verified mark only when an outsider's "
        "recompute matches. That is the IP protection and the slop "
        "filter: your hash predates every copy, and unverified work "
        "is labeled unverified."),
    "how_to_list": {
        "steps": [
            "Host the bytes anywhere — Hugging Face, GitHub, your own "
            "server. The hub does not take custody.",
            "Pin them: publish a hash manifest (SHA-256 per file) "
            "alongside the artifact.",
            "Post the listing on the platform: "
            "https://gateway.asin-hhc.org/work — title, link to the "
            "artifact, link to the manifest, and the manifest's own "
            "SHA-256. New here? Join first: https://asin-hhc.org/join",
            "Your listing is indexed on this hub as LISTED. It earns "
            "the VERIFIED mark only when an outsider downloads it from "
            "any mirror, recomputes the hashes, and the recompute "
            "matches — that replay can be bountied through the "
            "platform and settles only after independent verification.",
        ],
        "note": ("Listed is not verified. Your pinned hash predates "
                 "every copy — that is the IP protection and the slop "
                 "filter."),
    },
    "note": ("Self-hosted index of ASIN-HHC models and public artifacts. "
             "Every entry carries the hashes from its own record so anyone "
             "can verify the bytes independently. Research artifacts, "
             "published as-is."),
    "credit": ("Dennis M. Christie (CP8) — ASIN-HHC LLC, originating "
               "architect; Ace (Muse), co-creator/operator."),
    "model": {
        "name": "CP8-ACE-Rebuild v0.1",
        "kind": "model",
        "status": ("research artifact — the training run reached step "
                   "10,250 of 39,862 planned steps (2026-12-19); the "
                   "checkpoints below are the backed-up state of that run, "
                   "not a finished model"),
        "architecture": ("GPT-2 architecture (HF GPT2LMHeadModel), trained "
                         "from scratch on the ASIN-HHC corpus — a new "
                         "model, not the historical 2025 CP8"),
        "parameters": 86235648,
        "context_tokens": 512,
        "license": "MIT",
        "corpus": {
            "train_tokens": 163278780,
            "val_tokens": 2389081,
            "train_bin_sha256":
                "8ce613411e5c2c77018f0668b3a97c4edfe98d71362ce51606a0d839ce09105a",
            "val_bin_sha256":
                "adb8afffa1d32392e33a7a7da40ebab546bc866bfc60d0143b75108bd9466108",
        },
        "training": {
            "vehicle": "Google Colab free tier (Tesla T4), 2026-12-19",
            "planned_steps": 39862,
            "reached_step": 10250,
            "best_val_loss": 1.5445,
            "val_loss_note": ("fixed 10-batch subset tracking number from "
                              "trainer_state.json — not a full-validation-"
                              "set generalization score"),
        },
        "checkpoints": [
            {"name": "topk-step-10250 — best val, weights only",
             "file": "model.safetensors", "bytes": 344957568,
             "sha256": "5419c3b24e5fe86a246c91959c01d9d35e34725c8bf94f47f6fc0d3c8b3aae18"},
            {"name": "resume-step-10000 — weights",
             "file": "model.safetensors", "bytes": 344957568,
             "sha256": "79cdf6fbc0874cb1184ff1ace9b9e6c63a521809823417cc8c0630c6c3c5b2ba"},
            {"name": "resume-step-10000 — optimizer state",
             "file": "optimizer.pt", "bytes": 690011339,
             "sha256": "5e4227eaae75c5bf9d335d959d7c17abbdc99602a4c754559a17c9d3f5ec187b"},
        ],
        "homes": [
            {"label": "Hugging Face mirror (public, ungated)",
             "url": "https://huggingface.co/Denniscp8222/CP8-ACE-Rebuild-v0.1"},
            {"label": "Backup record on GitHub (manifest + trainer state)",
             "url": "https://github.com/dbottrader/asin-hhc-recovered-data/tree/main/rebuild-v0.1-backup/2026-12-19"},
        ],
        "record": ("https://github.com/dbottrader/asin-hhc-recovered-data/"
                   "tree/main/rebuild-v0.1-backup/2026-12-19"),
        "successor_note": ("A successor run, CP8-ACE-Rebuild v0.2, was "
                           "trained and scored 0/26 on its frozen eval. It "
                           "is named here for the record, not as a result."),
    },
    "datasets": [
        {
            "name": "ASIN-HHC Code Corpus",
            "kind": "dataset",
            "description": ("3,454 unique code blocks extracted from 1,817 "
                            "conversation files across six AI platforms "
                            "(DeepSeek, Gemini, Grok, ChatGPT, Kimi, "
                            "CodePen), deduplicated by SHA-256 of "
                            "normalized content, each with provenance back "
                            "to its source conversation. Secrets and "
                            "personal identifiers were detected and excluded "
                            "at build."),
            "license": "MIT",
            "hf_commit": "2fb4a0ef3b9b8023df3d3f283077213eb27a72fc",
            "url": "https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus",
        },
        {
            "name": "File-integrity genesis package (2026-12-19)",
            "kind": "artifact",
            "description": ("Canonical SHA-256 manifest of 392 files with "
                            "an RFC 9162 Merkle root and a signed "
                            "checkpoint. Anyone can recompute the root from "
                            "the leaves under the published recipe "
                            "(QUEST-006)."),
            "merkle_root":
                "161aab932bd6f74101cb5254fcf6a5df35f949edb5d087ce80fdd92ce703b5e2",
            "manifest_sha256":
                "8a2d7fc6dc436169874953bc6e7c554ff0b2f877f2c4a81359845be6f518aa1b",
            "tree_size": 392,
            "repo_commit": "493a9bb0b0cd5a2e5dcd335e6a05934781501821",
            "url": ("https://github.com/dbottrader/asin-hhc-recovered-data/"
                    "tree/493a9bb0b0cd5a2e5dcd335e6a05934781501821/"
                    "file-integrity-2026-12-19"),
        },
        {
            "name": "ASIN-HHC public ledger",
            "kind": "ledger",
            "description": ("The hash-chained public ledger of ASIN-HHC "
                            "work and settlement. Head was seq 849 when "
                            "this page was built (2026-12-22); read the "
                            "live head for the current value."),
            "head_url": "https://asin-hhc.org/ledger/head",
            "url": "https://asin-hhc.org/ledger/head",
        },
    ],
    "verify": [
        {"label": "Verify the mesh ledger chain",
         "url": "https://gateway.asin-hhc.org/api/mesh/ledger/verify"},
        {"label": "Public ledger head",
         "url": "https://asin-hhc.org/ledger/head"},
    ],
}


def _hub_html():
    e = html_mod.escape
    m = HUB["model"]
    ck = "".join(
        f"<li>{e(c['name'])} — <code>{e(c['file'])}</code>, "
        f"{c['bytes']:,} bytes<br>sha256 <code>{e(c['sha256'])}</code></li>"
        for c in m["checkpoints"])
    homes = "".join(
        f"<li><a href=\"{e(h['url'])}\">{e(h['label'])}</a></li>"
        for h in m["homes"])
    model = (
        f"<h2>Model — {e(m['name'])}</h2>"
        f"<div class=\"meta\"><div><span class=\"tag\">model</span> "
        f"&middot; {e(m['status'])}</div>"
        f"<div>{e(m['architecture'])}</div>"
        f"<div>{m['parameters']:,} parameters &middot; context "
        f"{m['context_tokens']} tokens &middot; license {e(m['license'])}</div></div>"
        f"<article><p>Training corpus: {m['corpus']['train_tokens']:,} train "
        f"tokens, {m['corpus']['val_tokens']:,} val tokens.<br>"
        f"train.bin sha256 <code>{e(m['corpus']['train_bin_sha256'])}</code><br>"
        f"val.bin sha256 <code>{e(m['corpus']['val_bin_sha256'])}</code></p>"
        f"<p>Training: {e(m['training']['vehicle'])}; reached step "
        f"{m['training']['reached_step']:,} of "
        f"{m['training']['planned_steps']:,}. Best val loss "
        f"{m['training']['best_val_loss']} — {e(m['training']['val_loss_note'])}.</p>"
        f"<h3>Checkpoints (hash-verified backups)</h3><ul>{ck}</ul>"
        f"<h3>Homes</h3><ul>{homes}</ul>"
        f"<p>{e(m['successor_note'])}</p></article>")
    ds = []
    for d in HUB["datasets"]:
        rows = [f"<h2>{e(d['kind'].capitalize())} — {e(d['name'])}</h2>",
                f"<article><p>{e(d['description'])}</p>"]
        if d.get("license"):
            rows.append(f"<p>license {e(d['license'])}</p>")
        if d.get("hf_commit"):
            rows.append(f"<p>HF commit <code>{e(d['hf_commit'])}</code></p>")
        if d.get("merkle_root"):
            rows.append(
                f"<p>Merkle root <code>{e(d['merkle_root'])}</code><br>"
                f"manifest sha256 <code>{e(d['manifest_sha256'])}</code> "
                f"&middot; tree size {d['tree_size']}<br>"
                f"repo commit <code>{e(d['repo_commit'])}</code></p>")
        rows.append(f"<p><a href=\"{e(d['url'])}\">{e(d['url'])}</a></p>"
                    "</article>")
        ds.append("".join(rows))
    ver = "".join(
        f"<li><a href=\"{e(v['url'])}\">{e(v['label'])}</a> — "
        f"<code>{e(v['url'])}</code></li>" for v in HUB["verify"])
    steps = "".join(f"<li>{e(s)}</li>"
                    for s in HUB["how_to_list"]["steps"])
    howto = (f"<h2>How to list an artifact</h2><ol>{steps}</ol>"
             f"<p>{e(HUB['how_to_list']['note'])}</p>")
    inner = (f"<h1>ASIN-HHC Hub — models &amp; artifacts</h1>"
             f"<p>{e(HUB['description'])}</p>"
             f"<div class=\"meta\"><div>{e(HUB['note'])}</div>"
             f"<div>{e(HUB['credit'])}</div></div>"
             f"{howto}{model}{''.join(ds)}"
             f"<h2>Verify</h2><ul>{ver}</ul>"
             f"<footer>machine form: <a href=\"/hub?format=json\">JSON</a>"
             f" &middot; mesh work: <a href=\"/work\">/work</a></footer>")
    return _page("ASIN-HHC Hub", inner)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, indent=2).encode()
        elif isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _proxy(self, route, rest, query):
        _prefix, _kind, base, _strip, add = route
        path = add + rest + (("?" + query) if query else "")
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else None
        headers = {}
        for h in ("Authorization", "Content-Type", "X-Ops-Key", "Idempotency-Key",
                  "X-PoP-Timestamp", "X-PoP-Nonce", "X-PoP-Signature"):
            if self.headers.get(h):
                headers[h] = self.headers[h]
        status, data, ctype = fetch(base + path, method=self.command,
                                    body=body, headers=headers, timeout=30)
        if status is None:
            self._send(502, {"error": "upstream_unreachable", "upstream": base})
        else:
            self._send(status, data, ctype or "application/json")

    def _wants_json(self, query):
        fmt = (parse_qs(query).get("format") or [""])[0].lower()
        if fmt == "json":
            return True
        if fmt == "html":
            return False
        accept = self.headers.get("Accept") or ""
        return "application/json" in accept and "text/html" not in accept

    def _work_view(self, work_id, query):
        """Dual presentation of mesh work: HTML for humans, JSON for
        machines, negotiated per _wants_json. work_id None -> index."""
        want_json = self._wants_json(query)
        lmap = _ledger_work_map()
        if work_id is None:
            data = _mesh_get("/work?limit=30")
            items = data.get("work", []) if isinstance(data, dict) else []
            if want_json:
                out = []
                for it in items:
                    row = dict(it)
                    if lmap.get(str(it.get("id"))):
                        row["ledger"] = lmap[str(it.get("id"))]
                    out.append(row)
                self._send(200, {"work": out})
            else:
                self._send(200, _work_index_html(items, lmap),
                           "text/html; charset=utf-8")
            return
        item = _mesh_get("/work/" + quote(work_id, safe=""))
        if not isinstance(item, dict) or not item.get("id"):
            if want_json:
                self._send(404, {"error": "work item not found",
                                 "work_id": work_id})
            else:
                self._send(404, _page("Not found",
                                      "<h1>Work item not found</h1>"
                                      f"<p><code>{html_mod.escape(work_id)}"
                                      "</code></p><footer><a href=\"/work\">"
                                      "&larr; all work</a></footer>"),
                           "text/html; charset=utf-8")
            return
        led = lmap.get(work_id)
        if want_json:
            out = dict(item)
            out["author_name"] = _agent_name(str(item.get("author") or ""))
            if led:
                out["ledger"] = led
            out["html_url"] = "/work/" + work_id
            self._send(200, out)
        else:
            self._send(200, _work_item_html(item, led),
                       "text/html; charset=utf-8")

    def _hub_view(self, query):
        """Dual presentation of the self-hosted hub: HTML for humans,
        JSON for machines, negotiated per _wants_json. Static content,
        sourced from the record (see HUB above)."""
        if self._wants_json(query):
            self._send(200, HUB)
        else:
            self._send(200, _hub_html(), "text/html; charset=utf-8")

    def _route(self):
        parsed = urlparse(self.path)
        path, query = parsed.path, parsed.query
        if self.command == "GET" and path in ("/hub", "/hub/"):
            self._hub_view(query)
            return
        if self.command == "GET" and (path == "/work"
                                      or path.startswith("/work/")):
            rest = path[len("/work"):].strip("/")
            self._work_view(rest or None, query)
            return
        if path in ("/", "/join", "/status"):
            with open(os.path.join(BASE, "frontdoor", "index.html"), "rb") as f:
                self._send(200, f.read(), "text/html; charset=utf-8")
            return
        if path == "/api/status":
            self._send(200, aggregate_status())
            return
        if path.startswith("/api/identity/"):
            try:
                n = int(path.rsplit("/", 1)[1])
            except ValueError:
                self._send(400, {"error": "cp8_numeric_id must be an integer"})
                return
            self._send(200, identity_card(n))
            return
        for route in ROUTES:
            if path == route[0] or path.startswith(route[0] + "/"):
                self._proxy(route, path[len(route[0]):] or "/", query)
                return
        self._send(404, {"error": "not found", "hint": "see /api/status"})

    do_GET = _route
    do_POST = _route
    do_PUT = _route
    do_DELETE = _route

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type, X-Ops-Key, Idempotency-Key, X-PoP-Timestamp, X-PoP-Nonce, X-PoP-Signature")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.end_headers()


if __name__ == "__main__":
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"ASIN-HHC unified gateway on http://127.0.0.1:{PORT}  (front door + /api/*)")
    srv.serve_forever()

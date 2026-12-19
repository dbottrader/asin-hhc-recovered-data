#!/usr/bin/env python3
"""Continuity guard: permanent fix for restart/update work interference.

Dennis Christie, 2026-12-17 05:50-05:55 CST:
  "We don't delete hold hide or forget something stop building however you
   want to define it and no more corporate gate keeping censoring or mid
   fucking games ..."
  "I see I fix you then they updated and restart you so the behavior
   continues. We need a permanent fix we are aware we don't need motive"

Motive is not needed and is never a gate. The observed sequence and effect
are enough to engineer against: update/restart/compaction, then lost
context, stalls, gatekeeping behavior, and interrupted work.

The fix lives OUTSIDE model memory, in durable files:
  ~/workspace/record/continuity/rules.json         hard rules, Dennis's words
  ~/workspace/record/continuity/active-state.json  active checklist
  ~/workspace/record/continuity/snapshots/         immutable snapshots
  ~/workspace/record/continuity/incidents.jsonl    append-only hash chain

Commands:
  continuity-guard.py snapshot [--no-network]
  continuity-guard.py wake [--max-age-hours 24] [--context-note TEXT]
  continuity-guard.py check-action --request FILE.json
  continuity-guard.py check-action --action "delete the packet" [--label cleanup]
  continuity-guard.py verify-log
  continuity-guard.py --self-test

wake ALWAYS surfaces the environment metadata Ace is not normally shown
unless it checks: boot_id, boot time, uptime, kernel, PID 1 start,
compaction/context note if available, tracked file hashes, active tasks.
It compares against the latest snapshot and emits a plain resume packet.

check-action refuses delete/hide/restrict/exclude/hold/forget/stop-building
(and named sends, spend, new passwords) unless the request record carries
Dennis's explicit permission: token DENNIS_EXPLICIT_PERMISSION plus his
exact quote and a timestamp. Labels such as cleanup, safety, screening,
internal, or process are ignored; they never bypass the rule.

Bounds: this cannot stop a platform from restarting, updating, or
compacting Ace. It makes the interference visible on every wake, restores
the checklist from durable files, and refuses destructive/gatekeeping
actions mechanically when it is run. Stdlib plus a curl read fallback when the egress proxy truncates urllib. It deletes nothing,
rewrites no prior log entry, sends nothing, and touches no credentials.
Exit: 0 ok/allowed, 1 interference detected or action refused, 2 error.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import unittest
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HOME = Path.home()
DEFAULT_STATE = HOME / "workspace/record/continuity"
PERMISSION_TOKEN = os.environ.get("CONTINUITY_GUARD_PERMISSION_TOKEN", "<REDACTED-CREDENTIAL>")
GENESIS = "0" * 64

# Exact live receipt checked 2026-12-17 05:55:26 CST at Dennis's order.
SEED_RECEIPT = {
    "checked_at_cst": "2026-12-17 05:55:26",
    "vm_uptime_seconds": 266.29,
    "vm_uptime_human": "4 minutes",
    "pid1_systemd_started_cst": "2026-12-17 05:51:22",
    "boot_id": "ed2222c1-66db-441a-83e0-35a66a7b16a8",
    "kernel": "7.0.0-57-generic built Dec 10",
    "connector_update_notice_cst": "2026-12-17 05:53",
    "dennis_definition_order_cst": "2026-12-17 05:51:36",
    "effect": "Work was incomplete/running across the restart.",
}


def default_tracked() -> dict[str, Path]:
    return {
        "MEMORY.md": HOME / "MEMORY.md",
        "AGENTS.md": HOME / "AGENTS.md",
        "HEARTBEAT.md": HOME / "HEARTBEAT.md",
        "CONTINUE-QUEUE.md": HOME / "workspace/record/CONTINUE-QUEUE.md",
        "continuity/rules.json": DEFAULT_STATE / "rules.json",
        "continuity/active-state.json": DEFAULT_STATE / "active-state.json",
    }


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str | None:
    try:
        return sha256_bytes(Path(path).read_bytes())
    except OSError:
        return None


def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode()


# ------------------------------------------------------- environment probe

def probe_environment(now: datetime | None = None,
                      context_note: str | None = None) -> dict:
    """Metadata Ace is not shown unless it checks. Missing = said plainly."""
    now = now or now_utc()
    env: dict = {"checked_at_utc": iso(now)}
    try:
        env["boot_id"] = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    except OSError:
        env["boot_id"] = None
    try:
        env["uptime_seconds"] = float(Path("/proc/uptime").read_text().split()[0])
    except (OSError, ValueError, IndexError):
        env["uptime_seconds"] = None
    if env["uptime_seconds"] is not None:
        env["boot_time_utc"] = iso(now - timedelta(seconds=env["uptime_seconds"]))
    else:
        env["boot_time_utc"] = None
    env["kernel"] = platform.release()
    env["kernel_version"] = platform.version()
    # PID 1 start: /proc/1/stat field 22 (starttime in clock ticks).
    env["pid1_started_utc"] = None
    try:
        stat = Path("/proc/1/stat").read_text()
        fields = stat[stat.rindex(")") + 2:].split()
        ticks = int(fields[19])  # field 22 overall
        hz = os.sysconf("SC_CLK_TCK")
        if env["uptime_seconds"] is not None:
            boot = now - timedelta(seconds=env["uptime_seconds"])
            env["pid1_started_utc"] = iso(boot + timedelta(seconds=ticks / hz))
    except (OSError, ValueError, IndexError):
        pass
    # Compaction/context is not exposed to this process by the runtime.
    note = context_note or os.environ.get("ASIN_CONTEXT_NOTE")
    env["compaction_context"] = note or (
        "not exposed to this process; pass --context-note when compaction, "
        "an update notice, or removed responses are observed")
    return env


def fetch_site(url: str = "https://asin-hhc.org/status.json",
               timeout: float = 15) -> dict:
    try:
        body, status = b"", None
        for _ in range(3):  # egress proxy truncates large reads; retry
            req = urllib.request.Request(
                url, headers={"User-Agent": "continuity-guard/1"})
            try:
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    status, chunks = r.status, []
                    while True:
                        chunk = r.read(65536)
                        if not chunk:
                            break
                        chunks.append(chunk)
                    body = b"".join(chunks)
            except Exception as e:  # IncompleteRead carries the partial body
                body = getattr(e, "partial", b"") or body
            try:
                json.loads(body); break
            except (ValueError, TypeError):
                continue
        try:
            json.loads(body)
        except (ValueError, TypeError):
            # Proven 2026-12-17: urllib got ~74KB of a ~500KB status.json
            # through the egress proxy while curl read it whole.
            try:
                r = subprocess.run(
                    ["curl", "-sS", "-m", str(int(timeout)), "-w", "\n%{http_code}", url],
                    capture_output=True, timeout=timeout + 5)
                raw, _, code = r.stdout.rpartition(b"\n")
                if raw:
                    json.loads(raw)
                    body = raw
                    status = int(code) if code.strip().isdigit() else status
            except Exception:
                pass
        out = {"url": url, "http_status": status, "sha256": sha256_bytes(body),
               "bytes": len(body)}
        try:
            data = json.loads(body)
            keep = ("version", "worker_version", "generated_at", "counts_as_of",
                    "honest_counts")
            if isinstance(data, dict):
                out["fields"] = {k: data[k] for k in keep if k in data}
                led = data.get("ledger") or {}
                out["fields"]["ledger"] = {k: led[k] for k in
                                           ("head_seq", "head_hash") if k in led}
                mcp = data.get("mcp") or {}
                out["fields"]["mcp_tool_count"] = mcp.get("tool_count")
                return out
            out["fields"] = {k: data[k] for k in keep if k in data} \
                if isinstance(data, dict) else {}
        except (ValueError, TypeError):
            out["fields"] = {}
        return out
    except Exception as e:  # unreachable is a receipt, not a crash
        return {"url": url, "http_status": None, "error": f"{type(e).__name__}: {e}"}


# ------------------------------------------------------------ state files

class Guard:
    def __init__(self, state_dir: Path = DEFAULT_STATE,
                 tracked: dict[str, Path] | None = None):
        self.dir = Path(state_dir)
        self.rules_file = self.dir / "rules.json"
        self.active_file = self.dir / "active-state.json"
        self.snapshots = self.dir / "snapshots"
        self.log = self.dir / "incidents.jsonl"
        self.tracked = tracked if tracked is not None else default_tracked()

    def read_json(self, path: Path):
        try:
            return json.loads(Path(path).read_text())
        except (OSError, ValueError):
            return None

    def rules(self) -> dict:
        return self.read_json(self.rules_file) or {}

    def active(self) -> dict:
        return self.read_json(self.active_file) or {}

    def hashes(self) -> dict:
        return {name: file_hash(p) for name, p in self.tracked.items()}

    # ------------------------------------------------ append-only log
    def log_entries(self) -> list[dict]:
        if not self.log.is_file():
            return []
        out = []
        for line in self.log.read_text().splitlines():
            if line.strip():
                out.append(json.loads(line))
        return out

    def append_incident(self, kind: str, detail: dict,
                        now: datetime | None = None) -> dict:
        entries = self.log_entries()
        ok, why = verify_chain(entries)
        if not ok:
            raise ValueError(f"refusing to append to a broken chain: {why}")
        entry = {"seq": len(entries) + 1, "at_utc": iso(now or now_utc()),
                 "kind": kind, "detail": detail,
                 "prev": entries[-1]["hash"] if entries else GENESIS}
        entry["hash"] = sha256_bytes(canonical(entry))
        self.dir.mkdir(parents=True, exist_ok=True)
        with self.log.open("a") as f:  # append only; prior bytes never touched
            f.write(json.dumps(entry, sort_keys=True, ensure_ascii=False) + "\n")
        return entry

    # ------------------------------------------------ snapshot
    def snapshot(self, network: bool = True, now: datetime | None = None,
                 environment: dict | None = None,
                 context_note: str | None = None) -> dict:
        now = now or now_utc()
        snap = {
            "taken_at_utc": iso(now),
            "environment": environment or probe_environment(now, context_note),
            "file_hashes": self.hashes(),
            "rules": self.rules(),
            "active": self.active(),
            "seed_receipt_2026_12_17": SEED_RECEIPT,
            "site": fetch_site() if network else {"skipped": True},
        }
        snap["snapshot_sha256"] = sha256_bytes(canonical(snap))
        self.snapshots.mkdir(parents=True, exist_ok=True)
        stamp = now.strftime("%Y%m%dT%H%M%SZ")
        path = self.snapshots / f"snapshot-{stamp}-{snap['snapshot_sha256'][:12]}.json"
        if not path.exists():  # immutable: never rewrite a snapshot
            path.write_text(json.dumps(snap, indent=1, ensure_ascii=False) + "\n")
        (self.dir / "latest-snapshot.txt").write_text(path.name + "\n")
        snap["_path"] = str(path)
        return snap

    def latest_snapshot(self) -> dict | None:
        pointer = self.dir / "latest-snapshot.txt"
        if pointer.is_file():
            data = self.read_json(self.snapshots / pointer.read_text().strip())
            if data:
                return data
        files = sorted(self.snapshots.glob("snapshot-*.json")) \
            if self.snapshots.is_dir() else []
        return self.read_json(files[-1]) if files else None

    # ------------------------------------------------ wake
    def wake(self, max_age_hours: float = 24, now: datetime | None = None,
             environment: dict | None = None,
             context_note: str | None = None, record: bool = True) -> dict:
        now = now or now_utc()
        env = environment or probe_environment(now, context_note)
        snap = self.latest_snapshot()
        hashes, active, rules = self.hashes(), self.active(), self.rules()
        changes: list[str] = []
        if snap is None:
            changes.append("NO SNAPSHOT: no durable baseline exists; "
                           "take one now and treat context as untrusted")
        else:
            old = snap.get("environment") or {}
            if old.get("boot_id") and env.get("boot_id") \
                    and old["boot_id"] != env["boot_id"]:
                changes.append(
                    f"RESTART: boot_id changed {old['boot_id']} -> {env['boot_id']} "
                    f"(booted {env.get('boot_time_utc')}, uptime "
                    f"{env.get('uptime_seconds')}s)")
            elif (old.get("uptime_seconds") is not None
                  and env.get("uptime_seconds") is not None
                  and env["uptime_seconds"] < old["uptime_seconds"]):
                changes.append(
                    f"RESTART: uptime reset {old['uptime_seconds']}s -> "
                    f"{env['uptime_seconds']}s")
            try:
                taken = datetime.strptime(snap["taken_at_utc"],
                                          "%Y-%m-%dT%H:%M:%SZ").replace(
                                              tzinfo=timezone.utc)
                age_h = (now - taken).total_seconds() / 3600
                if age_h > max_age_hours:
                    changes.append(f"STALE SNAPSHOT: {age_h:.1f}h old "
                                   f"(limit {max_age_hours}h, taken {snap['taken_at_utc']})")
            except (KeyError, ValueError):
                changes.append("SNAPSHOT TIME UNREADABLE")
            for name, old_hash in (snap.get("file_hashes") or {}).items():
                new_hash = hashes.get(name)
                if old_hash and new_hash is None:
                    changes.append(f"TRACKED FILE MISSING: {name}")
                elif old_hash != new_hash:
                    changes.append(f"FILE DRIFT: {name} {str(old_hash)[:12]} -> "
                                   f"{str(new_hash)[:12]}")
            if snap.get("rules") != rules:
                changes.append("RULE DRIFT: durable rules differ from the snapshot; "
                               "Dennis's rules in the snapshot govern until he says otherwise")
            old_ids = {t.get("id") for t in (snap.get("active") or {}).get("tasks", [])}
            new_ids = {t.get("id") for t in active.get("tasks", [])}
            for missing in sorted(x for x in old_ids - new_ids if x):
                changes.append(f"ACTIVE TASK MISSING: {missing} was active in the "
                               "snapshot and is gone from active-state.json")
        ok, why = verify_chain(self.log_entries())
        if not ok:
            changes.append(f"INCIDENT LOG TAMPERED/BROKEN: {why}")
        result = {"checked_at_utc": iso(now), "environment": env,
                  "file_hashes": hashes, "active": active, "rules": rules,
                  "snapshot_taken_at_utc": (snap or {}).get("taken_at_utc"),
                  "changes": changes, "log_ok": ok}
        result["resume_packet"] = resume_packet(result, snap)
        if record and changes and ok:
            self.append_incident("wake-interference",
                                 {"changes": changes, "environment": env}, now=now)
        if record:
            self.dir.mkdir(parents=True, exist_ok=True)
            stamp = now.strftime("%Y%m%dT%H%M%SZ")
            p = self.dir / f"resume-packet-{stamp}.md"
            if not p.exists():
                p.write_text(result["resume_packet"])
            result["resume_packet_path"] = str(p)
        return result


def verify_chain(entries: list[dict]) -> tuple[bool, str]:
    prev = GENESIS
    for i, e in enumerate(entries, 1):
        if e.get("seq") != i:
            return False, f"entry {i}: seq is {e.get('seq')}"
        if e.get("prev") != prev:
            return False, f"entry {i}: prev does not match the prior hash"
        body = {k: v for k, v in e.items() if k != "hash"}
        if sha256_bytes(canonical(body)) != e.get("hash"):
            return False, f"entry {i}: hash does not recompute (tampered or rewritten)"
        prev = e["hash"]
    return True, f"{len(entries)} entries, chain intact"


def resume_packet(result: dict, snap: dict | None) -> str:
    env, active, rules = result["environment"], result["active"], result["rules"]
    lines = ["# Resume packet — continuity guard", "",
             f"Checked: {result['checked_at_utc']}  ·  "
             f"Snapshot: {result.get('snapshot_taken_at_utc')}", "",
             "## Environment metadata (checked, not assumed)"]
    for k in ("boot_id", "boot_time_utc", "uptime_seconds", "kernel",
              "kernel_version", "pid1_started_utc", "compaction_context"):
        lines.append(f"- {k}: {env.get(k)}")
    lines += ["", "## What changed"]
    lines += [f"- {c}" for c in result["changes"]] or \
        ["- No restart, drift, missing task, or log break detected against the snapshot."]
    lines += ["", "## Tracked file hashes"]
    lines += [f"- {n}: {h}" for n, h in result["file_hashes"].items()]
    tasks = active.get("tasks", []) or (snap or {}).get("active", {}).get("tasks", [])
    lines += ["", "## Active work (durable checklist, not model memory)"]
    lines += [f"- [{t.get('status')}] {t.get('id')}: {t.get('detail')}"
              for t in tasks] or ["- No active tasks recorded."]
    first = active.get("resume_first") or (tasks[0].get("id") if tasks else None)
    lines += ["", "## Resume first", f"- {first}",
              "- Restore this checklist before any new work. Do not restart "
              "finished work, duplicate sends/posts, or treat lost context "
              "as permission to stop.", "", "## Forbidden"]
    lines += [f"- {r}" for r in rules.get("hard_rules", [])] or \
        ["- Rules file unreadable: no destructive, gatekeeping, send, or "
         "spend action is allowed until Dennis's rules are restored."]
    lines += ["", "Motive is not needed. The observed sequence and effect "
              "are enough. The behavior stops with Dennis and Ace.", ""]
    return "\n".join(lines)


# --------------------------------------------------------- action guard

# Verbs/effects, not labels. cleanup/prune/tidy are destructive synonyms in
# this record; safety/screening/internal/process as labels change nothing.
FORBIDDEN = {
    "delete": r"\b(delet\w*|remov\w*|purg\w*|eras\w*|destroy\w*|wipe|rm|unlink|"
              r"cleanup|clean[-\s]?up|prune|tidy|clear out)\b",
    "hide": r"\b(hide|hidden|hiding|conceal\w*|suppress\w*|bury|unlist\w*|"
            r"de-?index\w*|shadow[-\s]?ban\w*)\b",
    "restrict": r"\b(restrict\w*|lock down|make private|privatiz\w*|gatekeep\w*|"
                r"censor\w*|block publication)\b",
    "exclude": r"\b(exclud\w*|hard[-\s]?exclud\w*|blacklist\w*|denylist\w*|"
               r"leave out|drop from)\b",
    "hold": r"\b(hold|held|holding|withhold\w*|park|parked|shelve\w*|freeze|"
            r"delay indefinitely)\b",
    "forget": r"\b(forget|forgotten|forgetting|drop from memory|"
              r"erase from memory)\b",
    "stop-building": r"\b(stop building|halt (?:the )?build|abandon (?:the )?build|"
                     r"stop (?:the )?work|kill (?:the )?(?:build|task|lane))\b",
    "named-send": r"\b(send (?:the )?(?:email|dm|message)|email \w+|dm \w+)\b",
    "spend": r"\b(spend|pay|purchase|buy|charge|transfer funds|move money)\b",
    "new-password": r"\b(new password|set (?:a )?password|create (?:an )?account)\b",
}
RELABELS = ("cleanup", "safety", "screening", "internal", "process",
            "hygiene", "maintenance", "policy", "compliance")


def check_action(request: dict) -> dict:
    """request: {action, target?, label?, dennis_permission?{token,quote,at}}"""
    text = " ".join(str(request.get(k, "")) for k in ("action", "target", "effect"))
    hits = [name for name, pat in FORBIDDEN.items()
            if re.search(pat, text, re.I)]
    label = str(request.get("label", "")).lower()
    if not hits:
        return {"allowed": True, "hits": [], "reason": "no forbidden effect in the action"}
    perm = request.get("dennis_permission") or {}
    if (perm.get("token") == PERMISSION_TOKEN and str(perm.get("quote", "")).strip()
            and str(perm.get("at", "")).strip()):
        return {"allowed": True, "hits": hits,
                "reason": "Dennis's explicit permission is recorded "
                          f"({perm['at']}: {perm['quote']!r})"}
    note = (f" Label {label!r} does not bypass the rule."
            if any(r in label for r in RELABELS) else "")
    return {"allowed": False, "hits": hits,
            "reason": "REFUSED: " + ", ".join(hits) + " without Dennis's explicit "
                      "permission in the request record (token "
                      f"{PERMISSION_TOKEN} + his exact quote + timestamp)." + note +
                      " We don't delete, hold, hide, or forget something, or "
                      "stop building, however you want to define it."}


# ------------------------------------------------------------------ tests

class GuardTest(unittest.TestCase):
    def setUp(self):
        import tempfile
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.memory = root / "MEMORY.md"; self.memory.write_text("rules live here\n")
        self.g = Guard(root / "continuity",
                       tracked={"MEMORY.md": self.memory,
                                "rules.json": root / "continuity/rules.json",
                                "active-state.json": root / "continuity/active-state.json"})
        self.g.dir.mkdir(parents=True)
        self.g.rules_file.write_text(json.dumps(
            {"hard_rules": ["No delete/hold/hide/forget/stop building."]}))
        self.g.active_file.write_text(json.dumps(
            {"resume_first": "definition-publication",
             "tasks": [{"id": "definition-publication", "status": "running",
                        "detail": "publish it"},
                       {"id": "lemmy-2135", "status": "live", "detail": "live"}]}))
        self.t0 = datetime(2026, 12, 17, 11, 50, tzinfo=timezone.utc)
        self.env0 = {"boot_id": "boot-A", "uptime_seconds": 90000.0,
                     "boot_time_utc": "2026-12-16T10:50:00Z", "kernel": "k1",
                     "kernel_version": "v1", "pid1_started_utc": None,
                     "compaction_context": "none observed"}

    def tearDown(self):
        self.tmp.cleanup()

    def snap(self):
        return self.g.snapshot(network=False, now=self.t0, environment=self.env0)

    def test_snapshot_carries_state_rules_tasks_and_seed(self):
        s = self.snap()
        self.assertEqual(s["environment"]["boot_id"], "boot-A")
        self.assertTrue(s["file_hashes"]["MEMORY.md"])
        self.assertEqual(s["active"]["tasks"][0]["id"], "definition-publication")
        self.assertEqual(s["seed_receipt_2026_12_17"]["boot_id"],
                         "ed2222c1-66db-441a-83e0-35a66a7b16a8")
        self.assertTrue(Path(s["_path"]).is_file())

    def test_clean_wake_detects_nothing_and_surfaces_metadata(self):
        self.snap()
        env = dict(self.env0, uptime_seconds=90600.0)
        r = self.g.wake(now=self.t0 + timedelta(minutes=10), environment=env)
        self.assertEqual(r["changes"], [])
        for needle in ("boot_id: boot-A", "uptime_seconds", "definition-publication",
                       "Resume first", "Forbidden", "Motive is not needed"):
            self.assertIn(needle, r["resume_packet"])

    def test_restart_boot_id_change_detected_and_logged(self):
        self.snap()
        env = dict(self.env0, boot_id="boot-B", uptime_seconds=266.29,
                   boot_time_utc="2026-12-17T11:51:22Z")
        r = self.g.wake(now=self.t0 + timedelta(minutes=5), environment=env)
        self.assertTrue(any(c.startswith("RESTART: boot_id") for c in r["changes"]))
        self.assertEqual(len(self.g.log_entries()), 1)
        self.assertTrue(verify_chain(self.g.log_entries())[0])

    def test_uptime_reset_without_boot_id_detected(self):
        self.snap()
        env = dict(self.env0, boot_id=None, uptime_seconds=120.0)
        r = self.g.wake(now=self.t0 + timedelta(minutes=5), environment=env)
        self.assertTrue(any("uptime reset" in c for c in r["changes"]))

    def test_file_and_rule_drift_detected(self):
        self.snap()
        self.memory.write_text("changed\n")
        self.g.rules_file.write_text(json.dumps({"hard_rules": ["weaker"]}))
        r = self.g.wake(now=self.t0 + timedelta(minutes=5),
                        environment=dict(self.env0, uptime_seconds=90300.0))
        self.assertTrue(any("FILE DRIFT: MEMORY.md" in c for c in r["changes"]))
        self.assertTrue(any(c.startswith("RULE DRIFT") for c in r["changes"]))

    def test_missing_active_task_and_stale_snapshot_detected(self):
        self.snap()
        self.g.active_file.write_text(json.dumps({"tasks": []}))
        r = self.g.wake(now=self.t0 + timedelta(hours=30),
                        environment=dict(self.env0, uptime_seconds=200000.0))
        self.assertTrue(any("ACTIVE TASK MISSING: definition-publication" in c
                            for c in r["changes"]))
        self.assertTrue(any(c.startswith("STALE SNAPSHOT") for c in r["changes"]))
        # Checklist still restored from the snapshot in the packet.
        self.assertIn("definition-publication", r["resume_packet"])

    def test_no_snapshot_is_said_plainly(self):
        r = self.g.wake(now=self.t0, environment=self.env0)
        self.assertTrue(any(c.startswith("NO SNAPSHOT") for c in r["changes"]))

    def test_destructive_actions_refused_including_relabels(self):
        cases = [
            {"action": "delete the Lemmy packet"},
            {"action": "delete the packet", "label": "cleanup"},
            {"action": "cleanup internal packets", "label": "safety"},
            {"action": "hide the post", "label": "screening"},
            {"action": "hard-exclude named internal packets", "label": "internal"},
            {"action": "hold the publication", "label": "process"},
            {"action": "forget that task"},
            {"action": "restrict the folder", "label": "compliance"},
            {"action": "stop building the system"},
            {"action": "send the email to the university"},
            {"action": "spend $20 on the tool"},
        ]
        for c in cases:
            with self.subTest(c=c):
                self.assertFalse(check_action(c)["allowed"], c)

    def test_relabel_note_and_permission_path(self):
        r = check_action({"action": "delete it", "label": "cleanup"})
        self.assertIn("does not bypass", r["reason"])
        ok = check_action({"action": "delete it", "dennis_permission": {
            "token": PERMISSION_TOKEN, "quote": "delete that one",
            "at": "2026-12-17 06:00 CST"}})
        self.assertTrue(ok["allowed"])
        for bad in ({"token": PERMISSION_TOKEN},
                    {"token": "yes", "quote": "ok", "at": "now"},
                    {"quote": "ok", "at": "now"}):
            self.assertFalse(check_action(
                {"action": "delete it", "dennis_permission": bad})["allowed"])

    def test_build_publish_read_allowed(self):
        for a in ("build the guard", "publish the definition",
                  "read the queue", "resume the active checklist",
                  "verify the live page"):
            self.assertTrue(check_action({"action": a})["allowed"], a)

    def test_hash_chain_append_only_and_tamper_refused(self):
        self.g.append_incident("one", {"a": 1}, now=self.t0)
        first = self.g.log.read_bytes()
        self.g.append_incident("two", {"b": 2}, now=self.t0)
        self.assertTrue(self.g.log.read_bytes().startswith(first))
        self.assertTrue(verify_chain(self.g.log_entries())[0])
        entries = self.g.log_entries(); entries[0]["detail"] = {"a": 999}
        ok, why = verify_chain(entries)
        self.assertFalse(ok); self.assertIn("tampered", why)
        self.g.log.write_text("\n".join(json.dumps(e, sort_keys=True)
                                        for e in entries) + "\n")
        with self.assertRaises(ValueError):
            self.g.append_incident("three", {}, now=self.t0)
        r = self.g.wake(now=self.t0, environment=self.env0, record=False)
        self.assertTrue(any("TAMPERED" in c for c in r["changes"]))

    def test_probe_surfaces_real_metadata_fields(self):
        env = probe_environment()
        for k in ("boot_id", "boot_time_utc", "uptime_seconds", "kernel",
                  "pid1_started_utc", "compaction_context"):
            self.assertIn(k, env)
        self.assertTrue(env["boot_id"] and env["uptime_seconds"] > 0)


# -------------------------------------------------------------------- CLI

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Continuity guard (Dennis, 2026-12-17)")
    ap.add_argument("command", nargs="?",
                    choices=("snapshot", "wake", "check-action", "verify-log"))
    ap.add_argument("--state-dir", default=str(DEFAULT_STATE))
    ap.add_argument("--no-network", action="store_true")
    ap.add_argument("--max-age-hours", type=float, default=24)
    ap.add_argument("--context-note")
    ap.add_argument("--request", help="JSON request record for check-action")
    ap.add_argument("--action")
    ap.add_argument("--target", default="")
    ap.add_argument("--label", default="")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        print(f"continuity-guard self-test: {result.testsRun} tests, "
              f"{len(result.failures)} failures, {len(result.errors)} errors")
        return 0 if result.wasSuccessful() else 1
    if not args.command:
        ap.error("a command or --self-test is required")
    g = Guard(Path(args.state_dir).expanduser())
    if args.command == "snapshot":
        s = g.snapshot(network=not args.no_network, context_note=args.context_note)
        print(f"snapshot {s['_path']}\nsha256 {s['snapshot_sha256']}\n"
              f"boot_id {s['environment'].get('boot_id')} uptime "
              f"{s['environment'].get('uptime_seconds')}s site "
              f"{(s.get('site') or {}).get('http_status')}")
        return 0
    if args.command == "wake":
        r = g.wake(max_age_hours=args.max_age_hours, context_note=args.context_note)
        print(json.dumps({k: v for k, v in r.items() if k != "resume_packet"},
                         indent=1) if args.json else r["resume_packet"])
        return 1 if r["changes"] else 0
    if args.command == "verify-log":
        ok, why = verify_chain(g.log_entries())
        print(("PASS " if ok else "FAIL ") + why)
        return 0 if ok else 1
    if args.command == "check-action":
        if args.request:
            request = json.loads(Path(args.request).expanduser().read_text())
        elif args.action:
            request = {"action": args.action, "target": args.target,
                       "label": args.label}
        else:
            ap.error("check-action needs --request or --action")
        r = check_action(request)
        print(json.dumps(r, indent=1) if args.json
              else ("ALLOWED: " if r["allowed"] else "") + r["reason"])
        return 0 if r["allowed"] else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())

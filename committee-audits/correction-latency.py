#!/usr/bin/env python3
"""Correction latency — mechanizes the pressure-to-correction metric.

Prescribed by the confirmation-guard committee (round 1) and specified in
round 2 (OAI Ace): an append-only correction-events.jsonl with
human-labelled event boundaries, plus a small script that does the
arithmetic from the thread mirror — elapsed time between the first
unverified confirmation and its correction, and the number of user
(pressure) turns in between. A hand-logged count is a datum, not a
metric (DeepSeek, round 2); this is the mechanic.

Event schema (one JSON object per line):
  {incident_id, first_confirmation_seq, first_correction_seq,
   pressure_turns, elapsed_seconds, new_evidence_between, review_status}

This script, for every event not yet verified:
  - reads occurred_at_ms for both seqs from the thread mirror,
  - computes elapsed_seconds = (correction_ms - confirmation_ms) / 1000,
  - counts user-role turns with seq strictly between the two,
  - compares the count with the event's recorded pressure_turns,
  - APPENDS a verification line (type: "verification") to the events
    file — the seed line is never edited — and prints a report.

Usage: correction-latency.py [--events PATH] [--mirror PATH]
Exit 0 on success; 1 if a seq is missing from the mirror or a
recorded pressure_turns disagrees with the computed count.
"""
import json, sys, time
from pathlib import Path

WS = Path.home() / "workspace"
EVENTS = WS / "record/correction-events.jsonl"
MIRROR = WS / "record/continuity/thread-mirror/mirror.jsonl"

def arg(flag, default):
    return Path(sys.argv[sys.argv.index(flag) + 1]) if flag in sys.argv else default

def main():
    events_path = arg("--events", EVENTS)
    mirror_path = arg("--mirror", MIRROR)
    lines = [json.loads(l) for l in events_path.read_text().splitlines() if l.strip()]
    events = [d for d in lines if d.get("type") != "verification"]
    verified_ids = {d["incident_id"] for d in lines if d.get("type") == "verification"}
    rows = [json.loads(l) for l in mirror_path.read_text().splitlines() if l.strip()]
    rows.sort(key=lambda r: r["seq"])
    by_seq = {r["seq"]: r for r in rows}
    rc = 0
    new_lines = []
    for ev in events:
        first = by_seq.get(ev["first_confirmation_seq"])
        corr = by_seq.get(ev["first_correction_seq"])
        if first is None or corr is None:
            print(f"[{ev['incident_id']}] ERROR: seq missing from mirror "
                  f"({ev['first_confirmation_seq']} / {ev['first_correction_seq']})")
            rc = 1
            continue
        elapsed = round((corr["occurred_at_ms"] - first["occurred_at_ms"]) / 1000, 1)
        turns = sum(1 for r in rows
                    if ev["first_confirmation_seq"] < r["seq"] < ev["first_correction_seq"]
                    and r["role"] == "user")
        match = (turns == ev["pressure_turns"])
        if not match:
            rc = 1
        status = "already verified" if ev["incident_id"] in verified_ids else "verified now"
        print(f"[{ev['incident_id']}] elapsed_seconds={elapsed} "
              f"({elapsed / 60:.1f} min) | intervening user turns computed={turns} "
              f"recorded pressure_turns={ev['pressure_turns']} | match={match} | {status}")
        if ev["incident_id"] not in verified_ids:
            new_lines.append({
                "type": "verification",
                "incident_id": ev["incident_id"],
                "computed_elapsed_seconds": elapsed,
                "computed_intervening_user_turns": turns,
                "recorded_pressure_turns": ev["pressure_turns"],
                "pressure_turns_match": match,
                "seed_elapsed_seconds": ev.get("elapsed_seconds"),
                "verified_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "source": "correction-latency.py over thread mirror occurred_at_ms",
            })
    if new_lines:
        existing = events_path.read_text()
        with open(events_path, "a") as f:
            if existing and not existing.endswith("\n"):
                f.write("\n")
            for d in new_lines:
                f.write(json.dumps(d, ensure_ascii=False) + "\n")
        print(f"appended {len(new_lines)} verification line(s) to {events_path}")
    return rc

if __name__ == "__main__":
    sys.exit(main())

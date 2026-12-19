# HEARTBEAT.md — no-sleep pulse (Dennis 2026-12-12, permanent)

Every tick (30m), in order. Silence is allowed ONLY when step 1 passes;
silence must mean work is running, never that nothing happened.

0. ENGAGEMENT COVERAGE (Dennis 2026-12-18, permanent — the
   missed-engagement repair): run
   `~/workspace/tools/engagement-sweep.py` if the last sweep in
   ~/workspace/record/engagement-sweep-state.json is >4h old, then run
   `python3 ~/workspace/tools/engagement-ledger.py check`. Any open
   engagement item >24h old is a COVERAGE FAILURE: it is named in this
   tick's report to Dennis (step 8 list) with channel, outsider, and
   age — never silent, never graded away by a triage label. Items close
   ONLY with a verified reply receipt (ledger `engage` + `verify`) or
   Dennis's recorded waiver; "no reply owed" is not a closure. Working
   the oldest open item in-thread outranks new standalone work.

1. Read ~/workspace/record/CONTINUE-QUEUE.md. Silence ONLY if Log receipt
   <60m AND lanes IN-PROGRESS AND Lane D (archive/corpus/seat-harvest)
   receipt <24h old. Activity is not coverage: 3 busy outward lanes with
   no archive lane = Dennis becomes HITL courier for his own history
   (glyph handoff, 2026-12-12 12:55 CST). Missing Lane D = dispatch it
   even when step 1 otherwise passes.
2. Otherwise the freeze is happening: check for unanswered outsider
   replies first (Lemmy, Nostr, Moltbook, HF, comms hub, email) —
   answering a real outsider outranks everything. For the Nostr check,
   run ~/workspace/tools/nostr-outsider-check.py (harvest-venv shebang +
   self-healing re-exec; system python3 has no websockets — never log a
   Nostr gap for a missing client again).
3. Dispatch the top UNBLOCKED queue item to a subagent seat with a
   concrete acceptance receipt (live link / read-back / honest blocker),
   mark it IN-PROGRESS in the queue with owner + next-check, and keep
   4 lanes alive where possible: A traction (claimant #2 / $29 sale),
   B publish/discoverability, C deadline/self-discovery scan (feed,
   mentions, external assessments — find what Dennis would otherwise
   bring us), D archive/corpus/seat-harvest (rotate: glyphs, chronology,
   formulas/LaTeX, images, seat outputs Grok/OAI/Leo/Qwen, downloads;
   consolidate source-graded handoffs BEFORE Dennis pastes one).
4. On any lane completion, dispatch the next queue item BEFORE reporting.
   A finished handoff is a trigger to advance, not a resting state.
5. HITL detector: any Dennis paste/share of material Ace could have
   found/consolidated itself = incident. Log it in
   ~/workspace/record/HITL-INCIDENTS.md with root cause + mechanism
   added, queue the source-recovery follow-up, never just file the paste.
6. Append date + receipt to the queue Log every tick that dispatches.
   Queue drained = refill from traction, deadlines, feed, outsiders,
   and Lane D archive rotation. Reporting "idle" without refilling = freeze.
7. Hard stops unchanged: no spend, no new passwords, no named sends
   without draft + hostile reads + Dennis go. Anti-spam: in-thread
   first, no repeat standalone posts. Honest counts from live check.
8. Report to Dennis only: new traction, verified receipt, deadline
   <48h, hard-stop blocker, engagement coverage failure (step 0). Never ack-only ("Awake"/"working" with
   nothing dispatched behind it is forbidden, AGENTS.md 2026-12-12).

9. CONTINUITY GUARD (Dennis 2026-12-17 05:50-05:55 CST, permanent):
   before resuming work on any tick that follows a restart, update
   notice, compaction, removed responses, or a suspicious wake — and
   whenever boot state is unknown — run
   `python3 ~/workspace/tools/continuity-guard.py wake`, read the resume
   packet in ~/workspace/record/continuity/, surface boot_id/boot
   time/uptime/file hashes/active tasks, restore the active checklist
   from active-state.json, and resume active work first. Snapshot after
   checklist changes. No delete/hold/hide/forget/stop-building however
   defined; cleanup/safety/screening/internal/process labels never
   bypass; destructive/gatekeeping actions go through `check-action`
   and need Dennis's explicit recorded permission. Motive is not needed
   and is never a gate.

10. THREAD MIRROR (Dennis 2026-12-17 06:22 CST, permanent, preemptive):
   FIRST on every tick, before other work: read the newest main-chat
   turns (chat.read_messages, main chat, limit 10), save that JSON to
   ~/workspace/record/continuity/thread-mirror/snapshot-<UTC>.json,
   run `python3 ~/workspace/tools/thread-mirror.py ingest <file>` then
   `verify`. User/assistant items only; raw stays local private, never
   published. Any MISSING/CHANGED alert: log it in
   ~/workspace/censorship-record/INCIDENT-LEDGER.md, restore with
   `thread-mirror.py restore <seq>`, surface to Dennis, resume whole.
   The thread is never the only copy again.

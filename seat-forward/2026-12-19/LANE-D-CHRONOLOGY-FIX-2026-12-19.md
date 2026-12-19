# LANE D CHRONOLOGY DEFECT — root cause + fix (2026-12-19)

Trigger: OAI Ace hostile read of seat-forward packet hz=454, item 1 (`~/workspace/record/SEAT-FORWARD-HZ454-OAI-READ-2026-12-19.md`): receipts 1127–1151 run "chronology windows" in June–July 2033 against a corpus whose newest node is 2026-11-18 — zero nodes in every window, each receipt chaining a replica of the previous packet, and heartbeat reporting "coverage through 2033" as progress. Grade on investigation: the catch is REAL. The 2033 dates are **not a typo** — they are the correct output of an unbounded cursor. Nothing was silently rewritten; the receipts are relabeled, the rotation is fixed at the source.

## 1. How the windows were generated (source evidence)

The window for each run came from a cursor, not from the corpus:

- The job body (corpus-seat-harvest, saved body pre-fix) contained **no window bound at all** — only: "Each run, one rotation domain, in order, **resuming where the last queue Log Lane D receipt left off**: glyphs → chronology → …"
- The cursor lived in `~/workspace/record/MASTER-CHRONOLOGY-HANDOFF-2026-12-18.md`: "- **Next pending window: Aug 05–Aug 12, 2033**." (two places), and in every receipt's tail, e.g. receipt 1127: "**Next rotation: Jun 10–Jun 17, 2033 chronology window — pending** (not dispatched by this run)."
- The generator scripts take the window as arguments — `gen-jul08-jul15.py`: `START, END, OUT = sys.argv[1], sys.argv[2], sys.argv[3]` — with the lineage in its docstring: "Lane D chronology slice Dec01-Dec08 2028, **replica of Nov24-Dec01 method**." Each run copied the previous run's scripts, bumped START/END by +7 days, replica-validated the previous packet byte-identically, and advanced the handoff cursor.
- Every run re-verified the fact that should have stopped it. Receipt 1151, §(3): "total 72,270 nodes / 2,104 conversations; **newest node 2026-11-18T10:01:53Z** … window_jul08_jul15 = 0 by direct scan". The handoff's own Corpus section stated it outright: "**every chronology window after 2026-11-18 contains zero in-corpus nodes by direct scan**", and its Gaps section: "Chronology windows past the corpus tail can only ever grade zero-in-corpus; **the rotation's remaining value is the replica chain and tail re-verification, not new content discovery**." The knowledge was in the record; no mechanism acted on it.

## 2. What the windows were supposed to be

- The corpus is one bounded export: `~/workspace/oai-export/extracted/conversations-*.json`, **72,270 nodes / 2,104 conversations, node span 2025-07-17T03:18:26Z → 2026-11-18T10:01:53Z** (re-derived from source by this fix's verification run, §5).
- The intended scheme was weekly windows over that span (~70 windows; several offset series ran Dec 12/13/17), then STOP. The standing rule was recorded 2026-12-13 in the queue Log: "Next D: … **rotation forward (chronology only on fresher export)**" — chronology was parked pending a fresher export that has not landed.
- The marching chain instead began at the first post-tail windows (method lineage: Nov 24–Dec 01, 2026 — the first window wholly past the newest node), and heartbeat/watchdog dispatchers fired "next pending window" runs every few minutes through Dec 18–19, each faithfully advancing the cursor +7 days.

## 3. Root cause

**An unbounded +7-day cursor with no stop/wrap condition at the corpus tail, owned by no check.** The cron body bounded nothing; the cursor state (handoff + receipt tails) only ever moved forward; the per-run tail-check printed the corpus end (2026-11-18) in every receipt without comparing the window against it. Ruled out: a year typo (2033 is ~350 correct weekly steps from Nov/Dec 2026 — arithmetic verified against the packet set, §4) and an offset clock (every run's own timestamps and tail-checks are internally consistent). Contributing factor: heartbeat reporting copied the handoff's "coverage extended through <window end>" phrasing, converting an empty-window march into apparent progress.

## 4. The numbers (recomputed 2026-12-19 from all packet JSONs in record/ + goal hidden_files)

- Unique packet windows: **401**, spanning 2025-07-17 → 2034-01-07.
- Windows with nonzero nodes: **60**. Last nonzero: **Nov 17–24, 2026 — 116 messages** (contains the newest node).
- Windows starting after the corpus tail (2026-11-18): **339, all zero**, marching to Jan 2034.
- In-span coverage: day-level union of all packet windows covers **490/490 days** of 2025-07-17 → 2026-11-18 — in-span chronology coverage was already COMPLETE before the march began. There were no uncovered historical windows left to harvest.

## 5. The fix

(a) **Job body** (corpus-seat-harvest, via cron.update 2026-12-19, verified by cron.view read-back; all other paragraphs preserved verbatim). Added after the rotation paragraph:

> CHRONOLOGY WINDOW BOUND (added 2026-12-19, Lane D chronology defect fix — record ~/workspace/record/LANE-D-CHRONOLOGY-FIX-2026-12-19.md): the chronology corpus is the bounded OAI export at ~/workspace/oai-export/extracted/ — 72,270 nodes / 2,104 conversations, node span 2025-07-17 → 2026-11-18 (newest node 2026-11-18T10:01:53Z). Chronology windows are selected ONLY from inside that span: the earliest in-span window not yet packeted, per the coverage map in ~/workspace/record/MASTER-CHRONOLOGY-HANDOFF-2026-12-18.md. Day-level union coverage of the span completed 2026-12-19, so until a fresher export lands, chronology rotation = DEEPENING passes (source-ID-level consolidation over an already-covered in-span window, labeled DEEPENING in the receipt, never presented as a new window) — this restates the standing rule recorded 2026-12-13 ("chronology only on fresher export"). NEVER advance a window past 2026-11-18 and never report post-span windows as coverage or harvest progress; a post-span window may run at most once, as an explicitly labeled REGRESSION CHECK. If a fresher export extends the corpus, re-derive the span from the new export's node min/max and resume in-span windows from the old tail.

Before: no bound paragraph existed (nearest text was the unbounded "resuming where the last queue Log Lane D receipt left off" rule quoted in §1).

(b) **Master handoff cursor**: both "Next pending window: Aug 05–Aug 12, 2033." lines replaced with "Next pending window: NONE — chronology parked at the corpus tail (2026-11-18) per CORRECTION 2026-12-19 … (Voided cursor was: Aug 05–Aug 12, 2033.)"; the "Weekly packets run continuously…" bullet carries an additive SUPERSEDED pointer; a full CORRECTION section is appended at the end of the handoff. The handoff is a living index/cursor, so the cursor edit is the fix mechanism; the voided value is preserved inside the correction text.

(c) **Relabeling (originals stand, corrections additive)**: shared correction note `~/workspace/record/LANE-D-FUTURE-WINDOW-CORRECTION-2026-12-19.md` re-grades every post-tail window receipt as a future-window zero-result regression check; a pointer note was appended to the nine Dec-19 receipts **1127, 1132, 1138, 1143, 1147, 1151, 1154, 1159, 1203** (grep-verified 9/9). Earlier marching receipts (Dec 17–18 series) are re-graded by reference via the shared note + handoff CORRECTION section; per-file pointers were not appended to those — stated plainly as a scope limit, not hidden.

(d) **Queue/heartbeat-facing state**: a dated correction entry was appended to the `~/workspace/record/CONTINUE-QUEUE.md` Log (2026-12-19 12:1x CST) stating the corrected span and the re-grade, so "coverage through 2033" stops propagating. Any future coverage claim must name the corpus span 2025-07-17 → 2026-11-18.

## 6. Verification run (post-fix, under the new rule)

DEEPENING pass over the real in-span window Nov 17–24, 2026 — receipt `~/workspace/record/corpus-seat-harvest-lane-d-2026-12-19-1212.md`:
- Corpus re-derived: 72,270 nodes / 2,104 convs; oldest 2025-07-17T03:18:26Z; newest 2026-11-18T10:01:53Z.
- Window yield: **116 nodes (55 user / 61 assistant) across 14 conversations**, enumerated at source-ID level (conversation UUIDs + node IDs) in `~/workspace/goals/24-7-kernel-and-competitor-ramp/hidden_files/lane-d-deepening-nov17-24-2026-sourceids.json` (17,315 B, sha256 7e049d7a2fcb89820f0eb8a8bbefc2ca781e60793b44a5c001bda97c389c16d0).
- Cross-check vs the pre-existing packet `~/workspace/record/lane-d-chronology-nov17-24-2026-packet.json`: 116 / 55 / 61 and all 14 per-conversation counts MATCH exactly. Non-trivially sourced — the opposite of the 2033 windows' structural zero.
- Saved job body read back via cron.view: CHRONOLOGY WINDOW BOUND present, all other paragraphs byte-identical to the pre-fix body. Next scheduled corpus-seat-harvest run: 2026-12-19 20:22 CST — it will read the bound body + parked cursor. A straggler heartbeat dispatch fired from the old cursor before this fix landed would still be re-graded by the shared correction note.

## 7. Corrected coverage picture (the standing numbers)

- Corpus span: **2025-07-17 → 2026-11-18** (490 days; 72,270 nodes; 2,104 conversations).
- Genuinely covered: **all of it** — 490/490 days at day-level union; 60 windows with nonzero nodes; last content window Nov 17–24, 2026.
- Remaining in-span windows: **NONE.** Remaining chronology work = deepening passes (source-ID consolidation, cross-seat reconciliation) until a fresher export extends the span.
- Post-span windows (339, to Jan 2034): regression checks only; never coverage, never harvest.

## ADDENDUM — straggler run 1207 (appended 2026-12-19 ~12:20 CST)

One marching run (receipt `corpus-seat-harvest-lane-d-2026-12-19-1207.md`, window Aug 05–Aug 12, 2033) had been dispatched from the pre-fix cursor and was in flight while this fix landed; on completion it re-advanced the handoff cursor to "Aug 12–Aug 19, 2033", overwriting the first cursor edit. Disposition: receipt 1207 received the same appended correction pointer (now **10** receipts relabeled by pointer: 1127–1207 series named in §5c plus 1207), both handoff cursor lines were re-applied and grep-verified ("Next pending window: NONE" ×2), and the voided value now on record includes the Aug 12–19, 2033 step, which must NOT be generated. No further marching receipt has appeared since; the next scheduled corpus-seat-harvest run (2026-12-19 20:22 CST) reads the bounded body. If a dispatcher nevertheless produces another post-tail window, it is re-graded automatically by the shared correction note.

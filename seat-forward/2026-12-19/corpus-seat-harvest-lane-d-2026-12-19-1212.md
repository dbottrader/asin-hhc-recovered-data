# Corpus Seat Harvest Lane D — 2026-12-19 12:12 CST (DEEPENING pass; first run under the CHRONOLOGY WINDOW BOUND)

Rotation: chronology DEEPENING — source-ID-level consolidation over the already-covered in-span window **Nov 17–24, 2026** (the last nonzero window; contains the corpus tail). No new window was generated: the corpus span is fully covered and the rotation is parked for new windows until a fresher export lands (fix record: `~/workspace/record/LANE-D-CHRONOLOGY-FIX-2026-12-19.md`).
Hard stops observed: no posts, sends, spend, passwords, deletions, or deploys. Read-only local corpus only.

## (1) Corpus span re-derived from source (this run)
- Script `~/workspace/record/laned-scratch-fix-verify/deepening-nov17-24.py` (same node rules as the chronology gen scripts), exit 0: total **72,270 nodes / 2,104 conversations**; oldest node **2025-07-17T03:18:26Z**; newest node **2026-11-18T10:01:53Z**. Span confirmed at node level: 2025-07-17 → 2026-11-18.

## (2) Deepening result — Nov 17–24, 2026 at source-ID level
- Window: **116 nodes (55 user / 61 assistant) across 14 conversations**, each node enumerated by node_id + role + timestamp, each conversation by conversation_id (UUID).
- Cross-check vs the existing packet `~/workspace/record/lane-d-chronology-nov17-24-2026-packet.json`: window_messages 116, user 55, assistant 61 — MATCH; per-conversation node counts identical for all 14 conversations (2095: 21, 2098: 20, 2101: 12, 2102: 12, 2097: 11, 2084: 10, 2076: 8, 2103: 8, 2099: 5, 2096: 3, 2100: 2, 2104: 2, 2082: 1, 2094: 1). The packet carried counts only; this pass adds the source IDs.
- Artifact: `~/workspace/goals/24-7-kernel-and-competitor-ramp/hidden_files/lane-d-deepening-nov17-24-2026-sourceids.json`, 17,315 B, sha256 `7e049d7a2fcb89820f0eb8a8bbefc2ca781e60793b44a5c001bda97c389c16d0`.
- Grade: OBSERVED from local corpus only.

## DELTA vs previous pass
Previous pass: `~/workspace/record/corpus-seat-harvest-lane-d-2026-12-19-1203.md` (Jul 29–Aug 05, 2033 window — re-graded as a future-window zero-result regression check by the 2026-12-19 correction).
- Source IDs consulted: corpus `~/workspace/oai-export/extracted/conversations-*.json` (2,104 conversations); packet `~/workspace/record/lane-d-chronology-nov17-24-2026-packet.json`; previous receipt 1203 (above).
- New source IDs: 14 conversation UUIDs + 116 node IDs enumerated for the first time at source-ID level in the deepening artifact (conversation_ids 6af886a6…, 6af9efbf…, 6afaae94…, 6afb3df2…, 6afbd125…, 6afbdb9c…, 6afbf346…, 6afc3269…, 6afc36e1…, 6afcdc58…, 6afceeaf…, 6afcf164…, 6afd699c…, 6afd776a…; full list + node IDs in the artifact).
- Net-new material: `lane-d-deepening-nov17-24-2026-sourceids.json` (byte range 0–17314, 17,315 B, sha256 7e049d7a2fcb89820f0eb8a8bbefc2ca781e60793b44a5c001bda97c389c16d0); this receipt.
- Duplicates: window aggregate counts re-derived and identical to the pre-existing packet (116 nodes / 55 user / 61 assistant; per-conversation counts 14/14 identical) — recomputation, no new nodes claimed.
- Failed retrievals: NONE.
- Unresolved gaps: the Dec 17–19 marching-series receipts earlier than 1127 carry the same re-grade by reference (shared note `~/workspace/record/LANE-D-FUTURE-WINDOW-CORRECTION-2026-12-19.md` + handoff CORRECTION section); per-file pointers were appended to the nine Dec-19 receipts 1127–1203 only.

ready to forward: ~/workspace/record/corpus-seat-harvest-lane-d-2026-12-19-1212.md

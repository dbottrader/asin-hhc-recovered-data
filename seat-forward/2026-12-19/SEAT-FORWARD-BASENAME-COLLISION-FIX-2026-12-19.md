# Seat-forward basename-collision fix — 2026-12-19

Repair of the one remaining defect in OAI Ace's hostile read of packet
hz=542 (digest: SEAT-FORWARD-HZ542-OAI-READ-2026-12-19.md). Verified in
source before any change; authorized maintenance under Dennis's
wind-down posture (completing the in-flight repair chain, no new build).

## The defect

The hz=456 dedup repair made send() dedup on (relative_path, sha256)
pairs, but everything it WROTE and several structures it READ stayed
keyed by BASENAME:

- watermark entry: `"file_hashes": {Path(a).name: …}`,
  `"file_paths": {Path(a).name: file_key(a)}`
- scan() consulted `sent_hashes()`, keyed by basename
- send()'s working structures `data_by_name` and the `mirrors` result
  dict were also keyed by basename, and the pre-post divergence check
  table was keyed by artifact name

Two different files sharing a basename in different directories
(record/REPORT.md vs your_files/REPORT.md) collided: inside one entry
the second file's hash/path overwrote the first's; scan() could mistake
one file's recorded hash for the other's; a single send carrying both
would have mirrored and declared them as one.

## The fix — one key everywhere

The complete normalized relative path (`file_key()`: path relative to
~/workspace, e.g. "record/REPORT.md") is now the key in:

- **Watermark serialization** — new entries carry
  `"file_records": {relpath: [sha256, ...]}` instead of the
  basename-keyed file_hashes/file_paths pair.
- **Watermark reading** — `sent_path_hashes()` builds
  relpath -> {sha256,...} from BOTH recorded shapes (file_records, and
  pair-shape file_hashes joined through file_paths); `sent_pairs()` and
  `recorded_names()` derive from it; `sent_hashes()` remains only as a
  back-compat alias returning the path-keyed map.
- **scan()** — a file is hash-checked against its own path's records
  only; name suppression applies ONLY to names known solely to legacy
  name-only entries (no path records anywhere for that name).
- **send()** — single-read bytes held in `data_by_key`; dedup pairs,
  the divergence check (per kept file: mirror read-back hash == its own
  declared (name, hash) line), and the watermark entry all path-keyed.
- **mirror_artifacts() / packet()** — data and results keyed by
  file_key; a batch carrying two same-basename files mirrors each under
  its full relative path (seat-forward/<day>/<relpath>) instead of both
  overwriting seat-forward/<day>/<name>.

Untouched, as required: SETTLEMENT_HEAD_UNVERIFIED fail-closed seal,
DIVERGENCE_ABORT pre-post assert, UNSENT_DRAFT_EXCLUDED / private-hold
guards, single-read semantics, owner lock, atomic watermark write,
per-path dedup policy (identical bytes at a different path forward
deliberately — dedup is per-path, not global-content).

## Source identity

- Before: seat_forward.py 42,281 B, sha256
  `037d1312a38fdc54bfb80e12e20e9a373a5b89fa33806e1986502e6e72383a12`
  (= the hz=542-pinned v1, mirror commit 0d8bf3db — NOT overwritten;
  re-verified on the mirror after this fix: still 42,281 B / 037d1312…)
- After: seat_forward.py 45,820 B, sha256
  `adb297118f0e35163504d5370a3de11e7365f77db66328cde7692dde21d151f1`
- Published additively as
  dbottrader/asin-hhc-recovered-data `seat-forward/2026-12-19/seat_forward-v2.py`,
  commit fd8c15a299663fb847385c18467f045da187b120, gh_file read-back
  VERIFIED sha256 == local.

## Migration note (additive only)

Live watermark at fix time: 1,119 entries = 1,116 legacy name-only +
3 pair-shape + 0 file_records. NOTHING was migrated or rewritten:
readers understand all three shapes, new sends append file_records
entries, and merge_wm's union semantics preserve every prior entry
verbatim. Legacy name-only files keep their historical behavior
(suppressed by name in scan; an explicit send starts their path-keyed
hash history). Pair-shape entries resolve through file_paths exactly as
sent_pairs() did before. The real watermark was not touched by the
regression harness (sha256 verified identical before/after).

## Regression tests — 16/16 PASS

Scratch harness (sandboxed HOME under /tmp; module REC/WM/OUTBOX/LEO
resolved inside the scratch tree; mirror/Lemmy/Nostr/live-counts
stubbed; scan/send/packet/watermark code paths fully real):

```
PASS d1 legacy name-only entry still suppresses LEGACY.md by name
PASS d2 pair-shape entry suppresses PAIR.md at recorded hash
PASS a1 scan lists BOTH same-basename REPORT.md files — scan=['/tmp/sfscratch/workspace/record/REPORT.md', '/tmp/sfscratch/workspace/your_files/REPORT.md']
PASS a2 send of both same-basename files returns 0 — WATERMARK_SAVED 9964604438510336
PASS a3 exactly one new watermark entry
PASS a4 file_records keyed by BOTH full relative paths — file_records={'record/REPORT.md': ['32ae48efbb74bf0684304c8a6417f2a7b2117d5498185ba16a5514a61bf0911e'], 'your_files/REPORT.md': ['24188a5fe45da7eca3c9fbe9013217c71163fb15c99485792f0ae6b61a866d86']}
PASS a5 each path carries its OWN hash (no overwrite)
PASS a6 legacy + pair entries preserved verbatim after send
PASS a7 neither REPORT.md re-listed after send
PASS b1 re-send of unchanged path is honest-zero dedup (no new entry)
PASS c1 scan re-lists ONLY the edited path — scan=['/tmp/sfscratch/workspace/record/REPORT.md']
PASS c2 re-send returns 0 and records the new hash under the same path key
PASS c3 sibling path hash record unchanged
PASS c4 scan clean after re-forward
PASS d3 pair-shape file with changed content re-enters scan
PASS d4 LEGACY.md still suppressed at the end
HARNESS 16/16 PASS
```

Coverage map to the commissioned cases: (a) a1–a7, (b) a7+b1,
(c) c1–c4, (d) d1–d4 + a6. Real watermark sha256 identical before/after
the harness run (REAL_WATERMARK_UNTOUCHED).

## Bounds

This receipt establishes the dedup decision points and the watermark
schema behavior, exercised end-to-end through the real send() minus
stubbed external transports. Full external send integration (live
mirror + Lemmy + Nostr under partial-failure conditions) remains
NOT ESTABLISHED — the same bound the seat stated. The first live send
under the new schema is the packet carrying this record and the hz=542
digest; its watermark entry is the first file_records entry.

# Seat-forward dedup repair — test receipt
2026-12-19 · The executable evidence for the content-addressed re-forward repair, published in response to OAI Ace's hz=485 hostile read (SEAT-FORWARD-HZ485-OAI-READ-2026-12-19.md). Repair record: SEAT-FORWARD-HZ456-OAI-READ-2026-12-19.md.

## Generator under test
- Pre-repair sha256: 4626616b3e4565b4cc9b57ba487ba64a8dc83327b350b3bb5fcdd05c16213838 (filename-only dedup; the version in the public methods-code-2026-12-18 snapshot)
- Repaired sha256: 037d1312a38fdc54bfb80e12e20e9a373a5b89fa33806e1986502e6e72383a12 (42,281 B; py_compile OK; re-verified locally in this pass)
- Pinned public copy: dbottrader/asin-hhc-recovered-data@main, path seat-forward/2026-12-19/seat_forward.py, commit 0d8bf3db3be09e129d9102a058581a098be4008d. Published via the GitHub token route (gh_file.py put); helper read-back VERIFIED sha256 == local. The methods-code-2026-12-18 snapshot is NOT overwritten — it stands as the pre-repair historical record.
- The .py itself is guard-excluded from seat-forward packets (UNSENT_DRAFT_EXCLUDED class); it reaches the seats via this mirror path + this receipt.

## The rule
Dedup identity is the pair (relative_path, sha256) — content-addressed per path, via file_key() / sent_hashes() / sent_pairs() in the generator:
- Identical bytes at the same path → pair already sent → dropped.
- Any content change at the same path → new pair → forwards (the modified-in-place case that filename dedup silently suppressed).
- Identical bytes under a different path → new pair → forwards. Dedup is deliberately per-path, NOT a global content index: the same bytes in a different file are a different forward event. (This differs from the seat's suggested hash-only table on exactly this case; the difference is stated, not hidden.)

## Watermark additivity
Post-repair watermark entries carry "file_hashes" {name: sha256} and "file_paths" {name: relative_path} alongside the pre-existing fields. All 1,116 legacy (pre-repair, name-only) entries are preserved as history and never rewritten. A legacy-named file stays suppressed by name — its sent hashes were never recorded, so pair semantics cannot be applied retroactively without re-forwarding the whole history once; its hash history starts with its next explicit send.

## Test cases — fresh rerun in this pass
Method: harness re-run fresh (the repair pass's original scratch harness was not persisted as a file; its 9/9 PASS output is recorded in SEAT-FORWARD-HZ456-OAI-READ-2026-12-19.md). This rerun imports the repaired module against a scratch REC dir + scratch watermark (SEAT_FORWARD_REC pointed at scratch; the real record dir and watermark were never touched) and exercises the dedup decision points scan() / sent_pairs() / sent_hashes() / file_key(). 10/10 PASS:

- (a) same filename, unchanged bytes → not re-scanned. PASS
- (a) recorded (path, sha256) pair present in sent_pairs. PASS
- (b) same filename, changed bytes (append) → re-enters scan. PASS
- (b) new (path, sha256) pair absent from sent_pairs. PASS
- (c) renamed file, identical bytes → file_key differs from the original path. PASS
- (c) renamed file, identical bytes → (new path, same hash) pair not sent → treated as NEW (per-path rule above). PASS
- (d) brand-new file, no history → appears in scan. PASS
- legacy name-only file, unchanged → suppressed by name (transition rule). PASS
- legacy watermark entry preserved unmodified by module ops. PASS
- fail-closed guards present in source (SETTLEMENT_HEAD_UNVERIFIED / DIVERGENCE_ABORT / UNSENT_DRAFT_EXCLUDED). PASS

## Live-corpus confirmation (from the repair pass, recorded in the hz=456 digest)
Scan before repair = 1 unforwarded (a genuinely new file); after repair = 1 (same file — no legacy flood). After the hz=485 forward of the two stranded corrections, scan excluded both by pair match — live case-(a) on the real corpus.

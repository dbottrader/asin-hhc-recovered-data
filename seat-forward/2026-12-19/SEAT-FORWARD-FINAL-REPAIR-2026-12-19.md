# Seat-forward final repair — 2026-12-19 (hz=466 round, bounded)

The last repair round in the hz=456 → hz=542 → hz=466 chain, under
Dennis's wind-down / no-more-building posture (2026-12-19 16:52–16:53
CST): maintenance only. Findings 1–3 of OAI Ace's hz=466 hostile read
fixed, finding 4 (unpublished harness) closed by publication,
finding 5 documented as a bound (§5), finding 6 agreed with no
change (it restates our published tamper-evidence bound). Every seat
claim was verified in source before any edit. Digest:
SEAT-FORWARD-HZ466-OAI-READ-2026-12-19.md.

## Source identity

- Before: seat_forward.py 45,820 B, sha256
  `adb297118f0e35163504d5370a3de11e7365f77db66328cde7692dde21d151f1`
  (= the hz=466-pinned v2; mirror seat-forward/2026-12-19/seat_forward-v2.py,
  commit fd8c15a2 — re-verified intact after this repair: 45,820 B /
  adb29711…, NOT overwritten)
- After: seat_forward.py 49,680 B, sha256
  `b15989936655a64696063a0bb7399b30d4691c01a9fa21ba4c4164287696b68f`
- Published additively as dbottrader/asin-hhc-recovered-data
  `seat-forward/2026-12-19/seat_forward-v3.py`, commit
  89ed8f014fd2232f004209c818c68b50001c320c; independent gh_file get
  read-back VERIFIED sha256 == local (49,680 B).

## Fix 1 — file_key() out-of-workspace identity (finding 1)

Was: any path not resolvable relative to ~/workspace fell back to
its bare basename, so /tmp/a/REPORT.md and /tmp/b/REPORT.md shared
one dedup identity. Now: in-workspace → normalized workspace-relative
path (unchanged); out-of-workspace → normalized ABSOLUTE path. The
basename fallback is deleted. Choice + reason: rejection of
out-of-workspace paths was the seat's alternative, and was NOT
chosen because send() itself passes the sealed packet file out of a
/tmp TemporaryDirectory through mirror_artifacts() on every send,
and explicit-arg sends of scratch files are a supported use — an
absolute-path key is collision-resistant and keeps every call site
working. Two dependent call sites were updated to the same key:
send()'s packet-file mirror lookup (was `pm.get(ppath.name)`) and
mirror_artifacts()' same-basename repo-path branch (leading "/"
stripped so the repo path stays relative).

## Fix 2 — legacy migration rule, explicit (finding 2)

Was: scan()'s legacy branch was `p.name in flat and p.name not in
rec_names`, where rec_names is a GLOBAL basename set — the first
path-keyed record for any REPORT.md silently lifted name-only
suppression for every REPORT.md, including the path a legacy entry
actually covered. Now: legacy_names(w) collects basenames from
entries carrying NO hash records in any shape, and scan() suppresses
by name exactly the files whose basename is in that set AND whose own
path has no hash record. A path with its own hash record is governed
by (path, sha256) pair semantics alone. The rule is stated in the
legacy_names() docstring, in scan()'s comments, and in a dated
addendum to SEAT-FORWARD-PROTOCOL.md. Regression: harness e2a–e2c —
one legacy name-only MIG.md entry + a path-keyed record for a
different path's MIG.md → the legacy-covered path stays suppressed,
the recorded sibling follows pair semantics, and its edit re-enters
scan while the legacy path stays suppressed. Legacy and pair-shape
watermark entries are preserved additively, never rewritten (the
live watermark was not touched by this repair; the harness ran
against a scratch watermark, sha256-verified).

## Fix 3 — packet() artifact labels carry the path (finding 3)

Was: each artifact line was labeled with the basename only; the full
path appeared solely inside the optional mirror annotation, so a
failed/skipped mirror left same-basename artifacts indistinguishable.
Now: the label IS the normalized file_key() path
(`- record/FOO.md (123B) sha256:…`); the mirror annotation remains
additional. send()'s pre-post divergence check compares the same
(path, hash) labels it parses out of the sealed packet.

## Guards — all intact, re-verified in source after the edit

SETTLEMENT_HEAD_UNVERIFIED fail-closed seal (packet() refuses
prev=0), DIVERGENCE_ABORT pre-post mirror assert (exit 5, nothing
posted), UNSENT_DRAFT_EXCLUDED + private-hold filename/content
guards, single-read send semantics (one byte string feeds mirror +
packet), single-owner flock, atomic watermark write, merge_wm union
semantics. py_compile PASS on the repaired source.

## Tests

Full suite published with source + raw stdout:
SEAT-FORWARD-HARNESS-2026-12-19.md (13,346 B, sha256
bdef9f7349067372d084eed756e4a3c19f2deec7d3e8fd63104da31755407b5d) —
**HARNESS 24/24 PASS, exit 0**: the hz=542 suite (a1–a7, b1, c1–c4,
d1–d4) plus e1a–e1d (out-of-workspace pair: distinct absolute keys;
same bytes at a second external path still forwards; unchanged
external path dedups), e2a–e2c (legacy-migration regression above),
e3 (packet label = normalized relative path + own hash). Real
watermark sha256 identical before/after the harness run
(beaf94b055fc49adffc1ca3e610d3ebedbe29e5420e4c7f80446e7f315bd655f).

## §5 Item 5 — failure ordering / atomicity: DOCUMENTED BOUND

Not engineered in this round, by scope. The bound, plainly: a send
executes Lemmy post → Nostr post → watermark write, in that order,
under the single-owner lock, and the sequence is NOT atomic — a
failure between steps can leave a partial public send (e.g. a Lemmy
post whose packet never reaches Nostr or the watermark). The
pre-post DIVERGENCE_ABORT prevents one divergence class (mirror vs
packet bytes); it does not make the two publications and the
watermark write transactional. Current recovery = the owner lock
plus content-addressed scan/watermark dedup on the next round,
observed working in this chain: hz=456 round — first attempt timed
out at 300s, scan+watermark verified nothing had posted, retry
succeeded with no duplicate; hz=466 round — sends queued on
LOCK_HELD behind a concurrent owner and completed without
duplication. Full atomicity / exactly-once external publication is
**NOT ESTABLISHED** and was not attempted under wind-down.

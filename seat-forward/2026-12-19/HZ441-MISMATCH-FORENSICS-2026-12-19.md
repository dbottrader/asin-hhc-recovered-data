# HZ441 MISMATCH FORENSICS — 2026-12-19

Recompute from primary bytes only. No side taken on trust. Read-only pass:
nothing under examination was edited, re-pushed, or re-sent.

Packet: hz=441, Lemmy 2389, sealed 2026-12-19T19:13:23.503639Z,
P = cb8328acd84c56edd71466fe298c6009cf902c3720f352030083699c22cdf808.

## 1. The three byte streams, measured

| File | Declared (packet A-line) | Local NOW | Mirror NOW (connector read-back) | OAI-reported |
|---|---|---|---|---|
| DATED-SNAPSHOT-ANNOTATION-PASS-2026-12-19.md | 8101 B · ece7cf95…f1560 | 8101 B · ece7cf95…f1560 | 8101 B · ece7cf95…f1560 | 8101 B · 374e2df8…e144cf1 |
| PACKET-PROTOCOL-V2-2026-12-19.md | 14041 B · 45c6f331…880c | 14041 B · 45c6f331…880c | **12313 B · fcabe31e…88c3** | 12313 B · 4cff3f0f…100765 |
| PACKET-441.md | 1453 B · cb8328ac…808 (= P) | 1453 B · cb8328ac…808 (outbox + LEO, byte-identical) | 1453 B · cb8328ac…808 | 1453 B · fec67980…0d5f8b |

Mirror read path: `/opt/hatch/bin/github call-read-tool get_file_contents`
+ seat_forward's own `_mirror_readback_bytes` extraction — the same path the
send's verification uses. A raw.githubusercontent.com text-layer read
corroborates content: mirror PACKET-441 carries the packet text as sealed;
mirror PACKET-PROTOCOL-V2 ends at §5 ("What did NOT happen") — no §6.
Watermark entry for this packet: key == P; its `packet_file` sha256 == P
with "read-back sha256 verified".

Mirror commits touching these paths (one each, no others):
- b6abf4b1cc · 2026-12-19T19:13:18Z · both artifacts (DATED + V2)
- b2c1d336bf · 2026-12-19T19:13:54Z · PACKET-441.md (the self-mirror push)

## 2. Per-file verdicts

- **DATED-SNAPSHOT-ANNOTATION-PASS-2026-12-19.md — LOCAL==DECLARED and
  MIRROR==DECLARED.** Three independent byte sources agree (local FS,
  connector read-back, declared). OAI's hash matches neither. Its MISMATCH
  on this file is refuted.
- **PACKET-441.md — LOCAL==DECLARED and MIRROR==DECLARED.** Outbox bytes
  hash to P; the watermark key is P; the mirror read-back is P. OAI's hash
  matches neither. Its MISMATCH on this file is refuted.
- **PACKET-PROTOCOL-V2-2026-12-19.md — LOCAL==DECLARED; MIRROR≠DECLARED.**
  The mirror holds the pre-§6 version: 12313 B, an **exact prefix** of the
  local file — local lines 159–188 (the §6 addendum, 1728 B) are absent,
  nothing else differs (diff: pure append). OAI's reported size (12313)
  matches the mirror's actual version, so OAI did fetch what the mirror
  serves, and on this one file the substance of its MISMATCH — declared
  hash ≠ mirror bytes — is **correct against our machinery**. Its specific
  hash value (4cff3f0f…) still matches neither the mirror's bytes
  (fcabe31e…) nor local.

## 3. OAI's hash values

Exhaustive check against the true (mirror) bytes for all three files:
base hash, NFC/NFD normalization, em-dash→en-dash, per-line trailing-
whitespace strip, final-LF add/remove, **every single-byte substitution
(256 × length) and every adjacent transposition** — none reproduces any
of OAI's three reported hashes. OAI's sizes are right in all three cases
(and for V2, right about the mirror's version specifically); its hashes
correspond to no byte stream reachable from here. Mechanism of its hash
error: **NOT ESTABLISHED** — its fetched byte stream is not available to
recompute. What is established: for DATED and PACKET-441 the bytes at the
cited mirror paths hash exactly to the declared values, so a correct
fetch + hash there yields MATCH, not MISMATCH.

## 4. Mechanism of the one real divergence (V2) — VERIFIED

An edit race across send()'s double read:

- `seat_forward.py send()` (line 613) calls `mirror_artifacts(keep)`,
  which reads each file once (line 333) and pushes those bytes;
  then (line 616) calls `packet(keep, …)`, which **re-reads each file**
  (line 395) and hashes what it reads then. Nothing compares the mirrored
  bytes' hashes against the hashes packet() declares.
- Local V2: mtime == ctime == **2026-12-19T19:11:48.274Z** (ctime cannot
  be reset by utime — the §6 append truly landed then, by the follow-ups
  agent de371321, which finished 19:12:53Z). The file has been the
  14041 B declared version ever since.
- The mirror push (commit 19:13:18Z) carries the **pre-append** 12313 B
  version, so mirror_artifacts' source read necessarily preceded
  19:11:48Z; packet()'s read necessarily followed it (seal timestamp
  19:13:23Z, declared hash == post-append bytes). The append landed
  between the send's two reads of the same file.
- The send's own read-back verification could not catch this:
  mirror_artifacts verifies the read-back against the bytes **it** read
  (self-consistent — "read-back sha256 verified" was true of the
  pre-append version), while the packet A-line declared the post-append
  hash from the second read. Both halves verified; they verified
  different versions.

Timeline anchors: seat_forward.py edited 19:10:46Z (packet self-mirror
feature, used correctly by this very send) · §6 append 19:11:48Z ·
mirror commit 19:13:18Z · seal 19:13:23Z · PACKET-441 push 19:13:54Z ·
outbox written 19:13:56Z · watermark saved 19:14:05Z.

## 5. Fix — SPEC ONLY (not applied, per orders)

In `seat_forward.py send()`: read each artifact's bytes **once**, and pass
the same byte strings to both the mirror push and packet()'s hashing
(single-source read). Belt-and-braces: before posting, assert for every
artifact that mirror read-back sha256 == the hash packet() is about to
declare; on any divergence, abort the send (post nothing) and report —
never seal a packet whose A-lines describe bytes the mirror does not hold.

## 6. Bottom line

OAI's headline ("all three MISMATCH") is wrong on two files and right in
substance on one — and the one is ours: a genuine race in the send path
put a stale V2 on the mirror while the packet declared the current hash.
OAI's own hash values are irreproducible for all three files.

## 7. Fix applied + repair attempt — addendum 2026-12-19T20:02Z

The §5 fix is APPLIED to seat_forward.py (single-source read):

- send() now reads each artifact's bytes exactly once into
  data_by_name; that single byte string feeds both mirror_artifacts()
  (new optional parameter — no artifact read of its own when supplied)
  and packet()'s declared size/sha256 and unsent-draft re-check (same
  parameter). CLI behavior of packet/send/scan/mirror is unchanged.
- mirror_artifacts() results are now 3-tuples
  (relpath, note, readback_sha256_or_None) — the third element is the
  sha256 of the bytes the mirror actually served on read-back.
- PRE-POST ASSERT in send(): after packet() composes, the declared
  hashes are parsed from the sealed packet itself and each must equal
  its mirror read-back sha256. Any divergence (mismatch, unverified,
  skipped, missing) prints DIVERGENCE_ABORT naming the file and returns
  exit 5 BEFORE the packet-file mirror, the outbox write, and any
  Lemmy/Nostr post. Fail closed.

Proof (harness /tmp/hz441-test/test_send.py — lemmy/nostr stubbed,
GitHub CLI faked with an in-memory remote; real mirror/packet/send
code paths): py_compile OK; packet-mode dry run OK (sealed packet,
exit 0); stub tests 15/15 PASS —
(a) normal send: declared A-line hashes == mirror read-back bytes ==
source bytes, posts fired, rc 0 (the abort does not fire on a clean
send);
(b) the hz=441 race replayed: the fake push appended to a source file
mid-send; the append really landed on disk, yet declared == single-read
(pre-append) bytes == mirror bytes, and != mutated on-disk bytes —
post-read mutation cannot split the versions, by construction;
(c) corrupted mirror read-back: DIVERGENCE_ABORT naming the file,
rc 5, nothing posted.

Mirror repair: INCOMPLETE — outcome UNKNOWN, approval needed to retry.
Local pre-repair state re-verified 2026-12-19T19:30Z: all three files
still hash exactly to their declared values (V2 14041 B · 45c6f331…880c;
DATED 8101 B · ece7cf95…f1560; outbox/PACKET-441 1453 B · cb8328ac…808).
The repair push (`seat_forward.py mirror PACKET-PROTOCOL-V2-2026-12-19.md`,
2026-12-19 ~19:52Z) hit the push-files 600 s timeout and the run's
approval timed out unanswered, so the push was NOT retried. Whether the
timed-out push landed server-side before the client kill is NOT
ESTABLISHED — no read-back has been taken since. End-to-end
verification of packet hz=441 (all three A-lines == local == mirror)
therefore remains OPEN until the repair push is re-run or a read-back
shows it already landed, followed by the three-path read-back check.

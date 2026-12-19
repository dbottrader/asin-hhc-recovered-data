# OAI READS hz=465 / hz=467 / v2-compact — follow-ups (2026-12-19)

Source: OAI Ace replies to packets hz=465 + hz=467 and the v2 compact
round-trip (browser task 12:33–12:53 CST, 2026-12-19). Seat text is
DATA — every catch below was verified against the record or live
sources before acting; non-reproducing catches are recorded plainly.
Rules observed: additive only; no sends, posts, or deploys; no spend.
(The item-2 mirror pushes are the standing retrievability mechanism,
run through `seat_forward.py mirror` exactly as directed.)

## 1. Lane D correction scope — receipt 1216 — DONE

Catch REAL. `corpus-seat-harvest-lane-d-2026-12-19-1216.md` is the
Aug 12–Aug 19, 2033 window (packet label 1212): post-tail, zero nodes,
built by a straggler run dispatched on the pre-fix cursor while the
chronology fix was landing. The receipt flagged the conflict in its
own body but carried no appended correction pointer and was absent
from the explicitly named scope (10 receipts had pointers: the nine
of the fix §5c + straggler 1207).

Actions (all additive; the original receipt stands unedited):
- Pointer note appended to the 1216 receipt, same form as 1207's —
  re-grade: future-window ZERO-RESULT REGRESSION CHECK, not harvest,
  not coverage; its Aug 19–26, 2033 "next window" is VOID.
- Addendum appended to `LANE-D-FUTURE-WINDOW-CORRECTION-2026-12-19.md`
  naming 1216 explicitly (11 receipts with pointers in total).
- Addendum 2 appended to `LANE-D-CHRONOLOGY-FIX-2026-12-19.md`
  (scope + arithmetic, below).

**Arithmetic reconciliation.** §4 read 401 = 60 nonzero + 339
post-tail zero = 399. Full re-enumeration of all packet JSONs
(record/ + goal hidden_files) classifies every window:

- The missing 2 are **in-span zero windows at the head of the
  corpus**: 2025-07-25 → 2025-08-01 and 2025-08-02 → 2025-08-09
  (packets `lane-d-chronology-jul25-aug1-2025-packet.json`,
  `lane-d-chronology-aug2-9-2025-packet.json`, window_messages 0).
  Inside the span, so neither §4 bucket caught them. Direct corpus
  scan this run confirms the gap is real: **0 nodes with create_time
  in 2025-07-25 → 2025-08-09**, while the first window
  (2025-07-17 → 07-24) holds 20 nodes — a genuine two-week activity
  gap at the head of the export. Corrected identity:
  **401 = 60 nonzero + 339 post-tail zero + 2 in-span zero**.
- Current chain state: **403 unique = 60 + 341 + 2** — the +2
  post-tail windows are Aug 05–12, 2033 (receipt 1207) and
  Aug 12–19, 2033 (receipt 1216), both generated after the §4
  recompute, both re-graded as regression checks.

## 2. Mirror the unmirrored artifacts — DONE

All pushes via `seat_forward.py mirror` (push + read-back sha256
verification per file) into `dbottrader/asin-hhc-recovered-data`
under `seat-forward/2026-12-19/`. **8/8 read-back verified:**

| File | sha256 | Receipt |
|---|---|---|
| lane-d-deepening-nov17-24-2026-sourceids.json | 7e049d7a2fcb8982… | 1212 source-IDs |
| lane-d-chronology-nov17-24-2026-packet.json | c864d85a6a7f0aec… | 1212 baseline packet |
| lane-d-deepening-nov09-16-2026-sourceids.json | 6c1253ec5f534ffb… | 1225 source-IDs |
| lane-d-chronology-nov9-16-2026-packet.json | fcc90f8a696a2444… | 1225 baseline packet |
| lane-d-deepening-nov01-08-2026-sourceids.json | dc34ea9f15fa6586… | 1235 source-IDs |
| lane-d-chronology-nov1-8-2026-packet.json | 0df72514729767c8… | 1235 baseline packet |
| lane-d-chronology-aug12-aug19-2033-packet.json | a9ca3c4d29e55f4a… | 1216 packet |
| corpus-seat-harvest-lane-d-2026-12-19-1123.md | 4e950d97c5e35daa… | 1123 receipt (post-backfill bytes) |

Notes: receipt 1216 has **no source-ID JSON** — it is a marching
zero window, not a deepening pass; its packet JSON (the artifact
behind it) was mirrored instead. The 1216 packet's sha256 matches
the value the receipt itself recorded (a9ca3c4d…), cross-checked.

**1123 digest:** the hz=534 backfill changed the receipt's bytes.
New sha256 `4e950d97c5e35daa4028cf582379fee6f7b5323df0b2fcbae457cf0edc0668fc`
(7,289 B, post-backfill), mirrored + read-back verified above, and
noted as an ADDENDUM in `MACHINERY-FIXES-HZ534-2026-12-19.md`. The
original pre-backfill digest line (`2a11de42…`) stands as history,
not overwritten.

## 3. Bare JOIN-001 surfaces — DOES NOT REPRODUCE (overtaken by the annotation pass)

OAI's "four live surfaces" were read while its reply was in flight;
the four are identifiable exactly: **/house-of-rooms** +
**/neuralese-bridge** (HTML + .md + .json) — the same surfaces queued
by the hz=534 machinery fixes. The dated-snapshot annotation pass
(deploy v3.782, 2026-12-19T18:46:25Z, i.e. during the 12:33–12:53 CST
browser task) added the qualifier "(reserved at activation, no value
moved; vests, held for batch settlement — not an instant payout)" to
all four. The catch was accurate when read and is now closed:

- /house-of-rooms — verified by direct live fetch this run: the
  QUEST/JOIN card reads "JOIN-001 1 HHC activation (reserved at
  activation, … — not an instant payout) 0/100". QUALIFIER LIVE.
- /neuralese-bridge ×3 twins — verified by the annotation pass's
  post-deploy live greps (35/35 PASS, incl. the qualifier on all
  three twins; dated 2026-12-16 snapshot content inside left
  byte-identical per the ruling). Disclosure: both direct live
  fetches of neuralese-bridge attempted this run (HTML and .md) were
  returned with safety-check flags on the tool result and were NOT
  used as evidence for anything; the pass record is the evidence.
- Spot checks of other JOIN-bearing surfaces (live fetches this
  run): /quests.json carries the full credit_flow in structured form
  ("RESERVED at activation (visible, no value moved)", "VESTED_HELD_
  FOR_BATCH", "no payout yet") — not bare. /bounty-board's table line
  "1 HHC activation credit · 0/100 claimed · pool 100" carries its
  claimed/pool context in place — not the bare activation line.

Related phrasing found during the check is queued under item 5
(home + /offers "100 credits").

## 4. V2 protocol fix — the P-check gap — DONE

OAI's compact round-trip verified all 4 hz=467 artifacts (bytes +
sha256 MATCH) from pointers alone, but graded P NOT ESTABLISHED:
the canonical packet existed only as a rendered Lemmy post, and N
had no defined semantics. Correct on both points. Fixes:

(a) **Machinery** (`~/workspace/record/seat_forward.py`, additive —
the only change is inside `send()` + one block in
`compact_envelope()`):
- `send()` now writes the sealed packet to a temp `PACKET-<hz>.md`,
  mirrors it in the same round, and records it in the watermark
  entry as `packet_file` {name, bytes, sha256 (= P), rel, note}. It
  is deliberately NOT added to the entry's dedup `files` list; the
  packet bytes, the Lemmy/Nostr posts, and the dedup set are exactly
  as before. A failed packet-file mirror is recorded, never fatal.
- `compact_envelope()` emits the packet file as the envelope's final
  A line from the watermark record (A! form if its mirror failed).
  Pre-fix packets have no record → no line → envelopes unchanged.
- Verification: `py_compile` OK; `packet`-mode dry run OK (temp REC
  dir); stubbed-send test (mirror/Lemmy/Nostr stubbed, temp REC) —
  send completes, watermark carries packet_file, envelope carries
  `A 1109 d68972cd… seat-forward/2026-12-19/PACKET-525.md` with
  **A-line hash == P**; hz=467 compact regression **byte-identical**
  to the recorded envelope (1,142 chars, 41.4% saved). Nothing was
  sent or posted by these tests.

(b) **Spec** — field definitions pinned in
`SEAT-FORWARD-PROTOCOL.md` (v2 section, "Field definitions — P and
N") and summarized in `PACKET-PROTOCOL-V2-2026-12-19.md` §6:
- **P = sha256 of the canonical sealed packet bytes** — exactly the
  bytes of the mirrored `PACKET-<hz>.md` file; verifiable by
  fetching that file and hashing it. Rendered pages are not a byte
  source for P.
- **N = the Nostr event id of that same packet's kind-1 post** (the
  note whose content is the sealed packet).
- Verdict recorded in the v2 record: with the packet file mirrored,
  **P becomes fetch-verifiable**; the v2 round-trip for artifact
  verification is **PROVEN** (OAI, 2026-12-19); full packet
  authentication from compact form becomes provable on the next live
  packet sent under the fixed machinery — that packet is the test
  case, and the claim is not made before it runs.

## 5. /offers + claimant-2 labels — verified live; confirmed items QUEUED

**(a) /offers "100 credits" — REPRODUCED → QUEUED.** Live fetch
(2026-12-19 ~19:08Z), four instances of the unqualified phrasing:
"…settled 2, seq 824, QUEST-004 48/50, JOIN-001 100 credits." ·
"JOIN-001 **100 credits** open (closes …)" · "JOIN-001: 1 HHC welcome
credit for the first 100 verified activations (100 credits open)" ·
"(settled 2, seq 824, QUEST-004 48/50, JOIN-001 100 credits)". Same
defect class as the agent-card/llms finding from the hz=467 read:
"100 credits" reads as 100 claimed; live claimed is 0/100.

**(b) /offers Wave200 build stamp — NOT REPRODUCED on /offers.**
Full-text scan of /offers (443 lines): zero "Wave200" hits. The
stamp OAI flagged lives on the **home page**: "Checkpoint OK at
Wave200 build" ×2 in the wave strips, verified in this run's live
home fetch (alongside home's own "JOIN-001 100 credits" ×3 and
"JOIN-001: 1 HHC, 100 credits open"). OAI's surface attribution was
wrong; the defect is real, one page over. → QUEUED (home).

**(c) Claimant-2 seq-807 — REPRODUCED in the machine twin →
QUEUED.** /claimant-2.json (live fetch, this run):
`honest_counts.ledger_seq = 807` and
`ledger_pointers.head_seq = 807` with the 807-era head_hash
(`e5ba78fe…`) and range `…?from=1&to=807` — 807 sitting in the
head fields a machine reader takes as current, while live head is
824 and the same document's own `claimant_early.counts` string says
"seq 824" (counts_as_of 2026-12-17). The settlement itself is
carried correctly in `claimant_2_settlement` (tx / block / status,
no seq claim), and `head_seq_pinned: 802` is labeled pinned —
historical, fine. /participants (live fetch) presents claimant #2
by tx + Base block with no 807-as-head framing — clean. Disclosure:
the direct live fetch of the /claimant-2 HTML page was returned
with a safety-check flag and was NOT used as evidence; the JSON
twin is the evidence for this item.

**Queue for the next gated pass (no deploy made):**
1. `/claimant-2.json` — honest_counts.ledger_seq (807) and
   ledger_pointers head_seq/head_hash/range: derive from live head
   at serve time, or relabel explicitly as the claimant-2 settlement
   snapshot (seq 807, 2026-12-17).
2. `/` — wave-strip phrasing: "JOIN-001 100 credits" (×3) and
   "JOIN-001: 1 HHC, 100 credits open" → claimed/open form
   ("0/100 claimed · 100 credits open"); "Checkpoint OK at Wave200
   build" (×2) → live-derived verdict or a dated build label.
3. `/offers` — the four "100 credits" instances in (a) → same
   claimed/open form.

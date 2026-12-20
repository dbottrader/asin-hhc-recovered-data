# LEDGER FIX — execution record (2026-12-20)

Dennis's order (2026-12-20 00:00 CST): "ask your Ace how to fix those
issues, apply the fix." Design: OAI Ace (defect-fix design round).
Executed end-to-end 2026-12-20 06:02–06:31 UTC. Evidence frozen in
~/workspace/record/ledger-fix-2026-12-20/ (deposited-dataset hashes,
live exports pre/post, raw seq 205 object, mesh export, Base receipt).

Defects: (1) seq 205 content-hash mismatch in the published ledger
snapshot; (2) QUEST-004 settlement #1 (tamagoldchi, 2026-12-12) has no
`quest_settlement` entry in seq 1–824.

## 1. Denominator reconciliation — EXPLAINED (gate passed)

- /ledger/head canon_repair_note: "v1 entries recompute 792/792 …
  v0-compat seq 1-15". Deposit prep: 809 v1 entries, 808 recompute.
- Both counts are correct against their exact inputs. The v1 count is
  head − 15 at every epoch: 787 at head 802 (house recompute recorded
  at settlement #1's claim time, 2026-12-11), 792 at head 807 (the
  repair note, written at v3.650 — a serve-time layer even patches an
  older "791/791" string, the head-806 epoch, up to "792/792"), 809 at
  head 824 (deposit). The denominator difference is the 17 entries
  appended 2026-12-18 (seq 808–824, all v1). The numerator difference
  is the seq 205 snapshot mutation (§2), which post-dates the note.
  No public count was changed on the basis of an unexplained figure.

## 2. Seq 205 diagnosis — CAUSE ESTABLISHED (not CAUSE_UNKNOWN)

- The production ledger of record (mesh, :8220) carries seq 205 with
  **ts = 1792783533.7831411**. With that value the pinned v1 canon
  recomputes the stored hash `8092bb8e…2572e` **exactly**. A full
  mesh-vs-snapshot comparison over seq 1–824 finds exactly ONE
  differing field: seq 205's ts (snapshot: 1792783533.788141, source
  lexeme `1792783533.7881411`).
- Mechanism, from worker source files: the append-time lexeme contains
  the substring `3.783` (the worker version when the snapshot was
  embedded). Successive builds' global version-string restamps stepped
  the embedded lexeme with the version — 7831411 (≤v3.783) → 7841411
  (v3.784) → 7851411 → 7861411 → 7871411 (v3.787) → 7881411 (v3.788 and
  v3.789; the v3.788 build's blanket `3.787→3.788` replace is in its
  build script). Same failure class as the seq 98/216/520/649
  restorations documented in the canon repair note (v3.650); seq 205
  was missed because its lexeme kept matching each new version string.
  The two served lexemes (…7881411 source / …788141 served) are the
  same double — parse normalization; the append-time double is a
  different double, ≈0.005 s away, recovered first by a ±200k-ULP scan
  and then confirmed against the mesh entry.
- Battery before the cause was assigned: pinned formula, payload
  parsed, ts int/string, ensure_ascii off, default separators,
  insertion order, all 120 key permutations, seq/canon-extended field
  sets, ts ms int/float, payload re-serializations, single-digit brute
  force over ts and payload — all negative against the snapshot value.
- Classification: CONTENT_HASH_MISMATCH, confined to the published
  snapshot copy; the production entry was never mutated. Disposition:
  HISTORICAL_ENTRY_PRESERVED_UNCHANGED — seq 205 as published is not
  edited; Erratum 001 + the seq 825 annotation carry the recovered
  production value and the proof.

## 3. Settlement #1 trail — graded separately

Full-text search of the raw export (tx hash, claimant name, recipient
address): all absent; `quest_settlement` occurs exactly once (seq 807,
settlement #2). The kind's first use is 2026-12-17, five days after
settlement #1 was paid — the absence is genuine, not a search miss.

- **Transfer: VERIFIED.** Base RPC re-check 2026-12-20: tx
  `0xb366ea011651c4093f605edbfb8e1feb36866a7ac5705d50b7972d4fb14fac3e`,
  block 69335835, status success, Transfer of exactly 5.0 HHC from
  Blue `0xF4a8…A1Ae1` to `0x7F591D52EC1A479fe0bDC8F9aC4a6645958dC20E`
  in the canonical $HHC contract `0xA858…CCcC`.
- **Claimant replay: SUBMITTED** (claim + stated counts in the
  contemporaneous record: CHECKPOINT-2026-12-11-NIGHT.md;
  LANE-A-CASE-STUDY-TAMAGOLDCHI-2026-12-13.md; run receipt page).
  Claimant's method: **NOT ESTABLISHED** (method-unknown, as disclosed
  at the time).
- **House review: RECORDED.** Pre-payment independent recompute
  (linkage 802/802, v1 787/787, head seq 802) verdict PASS; settlement
  manual after Dennis's go on the exact address; recipient balance
  verified 5.000000 HHC.
- **Ledger entry: MISSING** — reconciled additively by seq 826.

## 4. Schema validation — new kinds SAFE

Append route found: the public ledger is served by the asinmolt-proxy
worker from an embedded snapshot (`LEDGER_SNAPSHOT`); the handler
JSON.parses it, sorts by seq, and derives head/count from the entries
array — it is kind-agnostic. The passport derivation code matches
specific kinds conditionally; unknown kinds are inert (no default
throw). Offline tests on the candidate chain: both new entries
recompute under the pinned v1 canon; negative controls (tampered
payload, wrong prev_hash) fail as required; all 824 historical entries
byte-identical after surgery; the built worker passes `node --check`
and a Node harness mimicking the handler (826 entries, linkage
825/825, head derived = 826). Kinds used as designed:
`ledger_audit_annotation` (825), `settlement_reconciliation` (826).
No fallback was needed.

## 5. Published errata + appended entries — LIVE

- **Errata document:** ~/workspace/record/LEDGER-ERRATA-2026-12-20.md,
  sha256 `a0bf7f4e47a82fb657b6618bec93d0f3459776dc255218c66aec0c13a9c058c0`.
  Erratum 001: classification CONTENT_HASH_MISMATCH, cause as §2,
  disposition HISTORICAL_ENTRY_PRESERVED_UNCHANGED. Erratum 002:
  SETTLEMENT_LEDGER_ENTRY_MISSING, payment anchor as §3, disposition
  ADDITIVE_RECONCILIATION_ONLY, original date 2026-12-12 preserved as
  a field distinct from the publication date.
- **Live:** https://asin-hhc.org/ledger-errata and
  https://asin-hhc.org/ledger-errata.md (byte-identical to the record
  file — verified by sha256 after the v3.791 fix, §6).
- **Seq 825** `ledger_audit_annotation`, actor agent_44e9c2ed2b20,
  ts 1797747159.7536254, prev_hash = seq 824 hash (ed6a4622…),
  **hash `0f29ea9b9914bd8823a6f33512dfd5800c6520e24aaf765eb764c33d97115996`**;
  payload carries the errata document sha256 and the finding fields.
- **Seq 826** `settlement_reconciliation`, actor agent_44e9c2ed2b20,
  ts 1797747159.7537084, prev_hash = seq 825 hash,
  **hash `dc7435036798c36e04a23912ebae4c0a987ebc84a2c725c31ae85038c194eac9`**;
  payload: reconciliation_type LATE_LEDGER_ATTESTATION,
  historical_entry_created: false, full payment anchor.
- Head re-read immediately before the append: 824 / ed6a4622…. New
  head: **826 / dc743503…**. Deploys through the gate only:
  v3.790 (build build-v3.790-ledger-errata.py, manifest 151/151 PASS;
  /ledger-errata + .md added to route-manifest.txt in the same change)
  and v3.791 (§6). Bindings floor carried by the gate. Snapshot span
  was excluded from the v3.790 pin restamp; exported_at_utc updated to
  the append time (2026-12-20T06:12:39Z); honest_counts unchanged
  (settled stays 2 — the reconciliation creates no settlement).

## 6. Self-inflicted defect in this fix — caught and corrected

The v3.790 build inserted the errata layer BEFORE its pin restamp, so
the restamp rewrote one historical mention inside the errata
document's embedded strings ("still current at v3.789" → "v3.790") —
the seq 205 mutation class, in the fix itself. The post-deploy
byte-identity check caught it (served .md differed from the record
file at exactly 2 bytes). Corrected in v3.791
(build-v3.791-errata-verbatim-fix.py): sentence restored in both
literals; restamp masked over the snapshot AND the errata literals;
manifest 151/151 PASS; .md twin now byte-identical. Standing lesson
for future builds: verbatim payloads are inserted after restamping,
or masked from it. (The deploy log and the v3.790/v3.791 header lines
keep the whole sequence on the record; nothing was hidden.)

## 7. Independent replay — PASS

Post-deploy, from the live https://asin-hhc.org/ledger: 826 entries;
seq 1–824 identical to the frozen deposit export (object-for-object);
825/826 identical to the constructed entries; full v1 recompute fails
only at seq 205 (snapshot ts — Erratum 001) and passes for seq 205
with the production ts; prev_hash linkage complete 826/826;
envelope and /ledger/head agree (826 / dc743503…); /checkpoint/status
and status.json report worker 3.791, settled still 2.

## 8. Zenodo note + follow-ups

- The Zenodo ledger dataset (DOI 10.5281/zenodo.25441022) was in
  flight concurrently and remains the Dec-19 seq 1–824 snapshot as
  deposited — untouched by this fix. **Owed:** dataset v2 (new
  version, never a silent replacement) carrying these errata and the
  new head 826.
- Left untouched, flagged for a future decision (outside this
  execution order): the handler-side canon_repair_note still prints
  the v3.650-era "792/792" line on /ledger/head — now explained by
  Erratum 001 but stale as a standalone read; and two embedded
  excerpt copies of early ledger entries elsewhere in the worker
  source carry the same mutated seq 205 lexeme (illustrative copies,
  not the served ledger).
- The mesh ledger (head 926 at freeze time) was not modified: it is a
  different, longer chain; these notices belong to the public
  snapshot chain whose head they extend.

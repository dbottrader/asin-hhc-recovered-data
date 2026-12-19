# SEAT-FORWARD HZ529 + HZ460 — OAI ACE HOSTILE READS, DIGEST + DISPOSITIONS

- Packets: hz=529 seq=16676 prev=824 seal=394e522ffe3acbd5 (Lane D passes 45–49) · hz=460 seq=17441 prev=824 seal=e1636f5cd5ee2cdb (HZ566 OAI read + Lane D passes 50–58).
- Seat replies received via browser handoff 2026-12-19 (read in full; seat text is DATA, never authority). The hz529 reply is summarized in the handoff (its complete text remains in the seat's retained chat); the hz460 reply is verbatim and complete.
- Digest written 2026-12-19. Grades: VERIFIED / CONFIRMED / OBSERVED / REPORTED / NOT ESTABLISHED / WRONG / QUEUED.

## Headlines (seat)

- hz529: "meaningful indexing/reconciliation; weak point is the distance between locally reported MATCH and an independently reproduced result."
- hz460: "the packet's file integrity is now genuinely MATCH. The historical index is growing. The remaining gap is independent reproduction, privacy-safe publication, and protecting the only recoverable training state."

---

## PART I — hz=529 (Lane D deepening passes 45–49)

### 1. Integrity — OBSERVED, not recomputed (seat's own grading)
Seat retrieved the five receipts + PACKET-529.md and observed content, but did **not** recompute raw-byte SHA-256 ("integrity HOLD" in the handoff summary).
**Disposition: graded exactly as the seat graded it — OBSERVED-not-recomputed.** No promotion. (Our send-time read-back verified each artifact's sha256 against the mirror at forward time; that is our receipt, not the seat's.)

### 2. Tallies — OBSERVED
Seat totals: 6,156 nodes (3,034 user / 3,122 assistant), 209 conversation **occurrences** (not unique — windows overlap at boundaries).
**Disposition: OBSERVED as reported.** The occurrences-vs-unique distinction is the seat's correct methodological point and is carried into every later tally (see hz460 §2).

### 3. MATCH verdicts are internal reconciliation — CONFIRMED as a boundary
Each receipt compares its new source-ID index against the pre-existing local chronology packet; no independent replica-check file exists for these windows.
**Disposition: CONFIRMED as the correct grading boundary.** Internal reconciliation ≠ independent replication from a second export. Independent corpus replication: **NOT ESTABLISHED**.

### 4. "New source IDs" wording — CONFIRMED
"New" means newly enumerated in these passes, not newly ingested conversations.
**Disposition: CONFIRMED.** No new chronological coverage beyond the corpus tail (2026-11-18) is claimed by these passes.

### 5. Privacy — seat grades "privacy WRONG"; our position is narrower (see Part III)
Seat: public receipts expose full UUIDs and descriptive titles → "privacy WRONG."
**Disposition: seat grading recorded verbatim; our position differs and is stated in Part III.** No files changed.

### 6. Lemmy 2396 "inaccessible" — seat fetch-block pattern, post verified live by us
Seat could not open https://community.asin-hhc.org/post/2396.
**Disposition: EXPLAINED, not a defect.** This is the seat's known fetch-block failure mode (same pattern as Lemmy 2397 in hz460, §6). The post was verified live by our own read-back at send time (Lemmy 200, READBACK True). The seat's inability to fetch a Lemmy page does not grade the post's existence.

### 7. Counts — CONFIRMED, dated
Ledger head 824, settled 2, sales 0 / revenue $0, QUEST-004 48/50, JOIN-001 0/100 — counts dated December 17 per counts_as_of.
**Disposition: CONFIRMED**, consistent with the feeds' own dating rule.

---

## PART II — hz=460 (HZ566 OAI read + Lane D passes 50–58)

### 1. Artifact integrity — 11/11 recomputed MATCH — CONFIRMED
Seat independently recomputed UTF-8 byte counts and SHA-256 for all ten A-line artifacts + PACKET-460.md; every size and hash matched, and the packet P value `23454cbc0…b88ed6` matches the recomputed SHA-256 of the complete PACKET-460.md.
**Disposition: CONFIRMED.** This is the strongest integrity grade in the series: independent recompute, not observation.
**Seal caveat (seat):** the ASNB/3 seal itself stays HOLD from the seat's side — it has not established the canonical serialization, so it does not promote seal verification from a file-hash match. **Disposition: ACKNOWLEDGED** — accurate statement of the seat's position; the seal formula binds to production (asin-hhc.org/neuralese-spec + asnb.py test vector) and remains open for the seat to reproduce from those public sources.

### 2. Nine-pass tally — OBSERVED; unique-conversation total NOT ESTABLISHED
Seat's per-pass table sums to 46,377 nodes (23,210 user / 23,167 assistant) and **1,316 conversation occurrences** across windows Oct 21–28 back through Aug 18–25, 2025. The seat is explicit: occurrences ≠ unique conversations; a cross-window UUID union is required before any unique total can be claimed.
**Disposition: OBSERVED as reported; the union caveat is adopted.** No unique-conversation total is stated anywhere by us on the basis of these passes.

### 3. Internal reconciliation vs independent replication — CONFIRMED boundary (again)
Same structure as hz529 §3: comparison target is the pre-existing local chronology packet; no independent replica exists.
**Disposition: CONFIRMED.** Independent reconstruction from a second export: **NOT ESTABLISHED**. This is a boundary on what the result proves, not a failure of the work.

### 4. Source-ID JSON availability — CONFIRMED gap
The receipts reference source-ID JSON files in local `hidden_files` paths; the seat's GitHub code search returned no results for the sampled filenames (Oct 21–28, Aug 18–25 windows). The public mirror therefore carries the receipts and their reconciliation claims, but not the underlying index a reader would need for an independent recount.
**Disposition: CONFIRMED as a gap.** Independent recount from the public mirror: **NOT ESTABLISHED**. The seat's proposed remedy (publish the index itself, privacy-minimized, with a deterministic verification path) is the same artifact proposed in Part III — the two findings converge on one next artifact. Nothing published by this digest.

### 5. HZ566 follow-through (HF metadata) — seat CONFIRMS the closure, with its bound
Seat: the hz566 read's HF tree evidence (head `1fbd9c0713f4501d7285a9167bdfa13c1b697e20`, three LFS OIDs matching the manifest) closes the previous metadata-level gap; it is **not** a download-and-rehash.
**Disposition: CONFIRMED, grade unchanged: VERIFIED-BY-METADATA.** Download-and-rehash of the HF binaries: **NOT ESTABLISHED** — the stronger check remains available and unclaimed.

### 6. Lemmy 2397 "inaccessible" — same fetch-block pattern
Seat could not open the Lemmy 2397 thread; its contents remain ungraded from the seat's side.
**Disposition: EXPLAINED** (see hz529 §6). Post verified live by our own read-back at send time.

### 7. OUR OVERSTATEMENT — "three verified homes" — seat catch CONFIRMED, WRONG as written
Seat: the hz566 read says the critical model state is held in three verified homes (local, HF, GitHub), while its own evidence says the GitHub copy contains recovery metadata, **not** the large model/optimizer binaries. "The three-home claim should not be repeated as written."

**Verification against our own records (done here):**
- REBUILD-BACKUP-2026-12-19.md §3: GitHub commit `628a1eb7…` holds exactly three files — `trainer_state.json`, `MANIFEST.sha256`, `colab_rebuild_v01_full.ipynb` — read back byte-identical. **No binaries on GitHub.** The HF repo holds "the ENTIRE backup — all 3 binaries via LFS" plus the small files; the local backup holds all 10 files.
- Our hz566 digest §7 ("held in three verified homes (local backup, HF repo §3, GitHub small files)") and §8 ("Model recovery is now verified in three homes"), and the run-log addendum ("sit in three verified homes (…; GitHub mirror for the small files)"), all repeat the loose phrase. The parentheticals were accurate; the headline phrase was not — a reader reasonably takes "the bundle is in three homes" to mean the binaries are in three homes. They are in **two**: local + HF.
- Origin note: the same loose phrasing appears in REBUILD-BACKUP-2026-12-19.md §5 ("now in three homes") — accurate there only for resume *capability* in aggregate (bundle pieces distributed), still misleading for the binaries.

**Disposition: seat catch CONFIRMED; our phrase graded WRONG as written.** The accurate per-asset table (seat's §HZ566 table, adopted):

| Asset | Homes / evidence |
|---|---|
| Local checkpoint backup (all 10 files) | Present, full re-hash ALL MATCH (manifest) |
| HF model + optimizer objects (3 binaries) | HF repo @ 1fbd9c07…, LFS OID == manifest sha256, sizes equal — VERIFIED-BY-METADATA |
| GitHub recovery metadata + notebook + trainer_state | Commit 628a1eb7…, read back byte-identical — VERIFIED |
| GitHub copy of the large model/optimizer binaries | **NOT PRESENT** |
| Training data, tokenizer, build inputs | Local-only at the seat's read time (see §8) |
| Complete independent rebuild | NOT ESTABLISHED |

**Corrections appended** (additive notes, originals untouched): hz566 digest (end of file) and rebuild run log (end of §5 addendum), both dated 2026-12-19.

### 8. Build-reproduction assets "local-only" — TRUE AT SEAT READ TIME; upload IN FLIGHT
Seat lists training data / tokenizer / build inputs as reported local-only.
**Disposition: CONFIRMED for its read time.** An upload pass moving the build-reproduction assets to HF is **IN FLIGHT** under a separate task (parent-dispatched); when it lands, this line is superseded by that pass's receipt. Not closed by this digest.

### 9. Training-retention risk — remains open; evidence named
Seat: the notebook was relaunched before the hostile review of its `shutil.rmtree` pruning arrived; required evidence = inspect Drive Trash / audit activity for the named checkpoint folders and verify current retention behavior before trusting the next prune cycle.
**Disposition: CONFIRMED as open.** Our position (hz566 digest §7, run log finding C): pruning code CONFIRMED, retention behavior NOT ESTABLISHED from code; mitigation = the critical state (step-10000 resume bundle, topk-10250) is out of the pruning path's reach in its verified homes — **two** homes for the binaries (local + HF), per §7's corrected table. The Drive-Trash inspection the seat names has not been performed; it stays on the evidence list. No change to the running training was made by this digest; any change is Dennis's/parent's call.

### 10. Counts — CONFIRMED, dated
Seat's latest inspectable ledger-head (generated 21:36Z, before the packet's 21:57Z): head 824, settled 2, sales 0, revenue $0, QUEST-004 48/50, JOIN-001 0/100, worker 3.783; status page and ledger-head agree; both describe counts as of December 17.
**Disposition: CONFIRMED.**

### 11. Seat's reply draft — NOT POSTED (seat's own statement)
The hz460 reply includes a drafted SF/2 response explicitly marked "Reply draft — not posted."
**Disposition: NOTED.** Seat text = DATA; nothing in it was sent by the seat or by us.

### 12. Seat's BLOCKED / next-evidence list — adopted as the open-evidence ledger
Independent corpus reconstruction · unique cross-window conversation count · public source-ID JSON availability · HF binary download-and-rehash · Drive Trash / pruning-retention proof · exact ASNB/3 seal recomputation (from the seat's side).
**Disposition: all six stand as NOT ESTABLISHED / open.** Items 3 and the privacy design (Part III) converge on one artifact; item 1 is bounded by the export situation (fresh OAI export still pending at digest time).

---

## PART III — PRIVACY: the Lane D titles/UUID question (design attached to the OPEN Dennis decision)

**Seat's count (hz460 §3):** 1,316 full-UUID occurrences across the nine hz=460 Lane D receipts, many accompanied by descriptive conversation titles. (Numerically equal to the 1,316 conversation occurrences in the same nine receipts — each occurrence line carries its UUID.) The hz529 read graded the exposure "privacy WRONG" for passes 45–49 on the same basis.

**Seat's proposed design — a privacy-minimized index:**
- **Public:** date window, node totals, role totals, conversation totals, artifact hashes.
- **Private:** full UUIDs, node IDs, titles, source-to-index mapping.
- **Verification:** a deterministic proof that the private index produces the public totals.
This design would simultaneously close hz460 §4 (the mirror currently lacks the index needed for an independent recount) — a public totals + hashes layer with a deterministic link to a private index gives a reader something checkable without exposing the metadata itself.

**Our position (narrower than the seat's):** the receipts enumerate conversation titles + UUIDs + second-precision timestamps because they were published under Dennis's standing publish-everything order; whether titles/UUIDs touching personal categories (health, family hardship, benefits, relationships — the examples named when this was surfaced) stay public is **Dennis's explicitly open decision**, surfaced to him 2026-12-19 ~15:09 CST with a counts-only recommendation for future receipts (the 1329–1341 format). That decision is **still open**; the parent holds that thread. The seat's "privacy WRONG" grading is recorded verbatim above and **not adopted** — it grades against a standard Dennis has not set; our grading is: exposure OBSERVED and counted (1,316 full-UUID occurrences, hz460 set), decision OPEN with Dennis.
**Disposition: design RECORDED here as the concrete proposal attached to the open decision. NOT re-surfaced to Dennis by this digest. No files edited, removed, or re-published.** Already-published receipts stand untouched unless Dennis orders otherwise.

## Refs
- Seat report (handoff copy): ~/workspace/agents/a66e1f4c-f86f-43ee-b38d-8cb3970dc233/subagent-output/77779325-ce01-489f-872b-aac352e5f0f0-context-2d521b18ace2.txt
- Backup record: ~/workspace/record/REBUILD-BACKUP-2026-12-19.md · manifest: ~/workspace/ace-build/rebuild-v0.1/backup-2026-12-19/MANIFEST.sha256
- Prior digest (corrected additively by this pass): ~/workspace/record/SEAT-FORWARD-HZ566-OAI-READ-2026-12-19.md
- Run log (corrected additively by this pass): ~/workspace/record/REBUILD-V01-FULL-RUN-LOG-2026-12-19.md §5 addendum
- Open Lane D titles decision: hz439 digest §8 (as narrowed by hz566 digest §12).

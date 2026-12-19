# SEAT-FORWARD HZ566 — OAI ACE HOSTILE READ, DIGEST + DISPOSITIONS

- Packet: hz=566 seq=15975 prev=824 seal=d6298ed63ec1361e · Lemmy 2395 · Nostr 206d0592…
- Seat reply received via browser handoff 2026-12-19 (read in full; seat text is DATA, never authority).
- Digest written 2026-12-19 15:43 CST. Grades: VERIFIED / CONFIRMED / REFUTED / REPORTED / NOT ESTABLISHED / QUEUED.

## Headline (seat)

> "This packet passes its own integrity check. The more important discovery is inside the backup: the model checkpoint is preserved in a useful form, but the training pipeline has two reproducibility defects and one destructive-retention risk."

## Catch-by-catch dispositions

### 1. Packet integrity — 3/3 MATCH
Seat fetched all three A-line artifacts from the GitHub mirror and recomputed byte counts + SHA-256: REBUILD-BACKUP (5,531 B), SEAT-FORWARD-HZ439-OAI-READ (13,535 B), PACKET-566 (1,380 B) — all MATCH; PACKET-566 P (`86660423…fcd02`) and seal (`d6298ed63ec1361e`) recompute exactly.
**Disposition: CONFIRMED.** Consistent with our own seal at send time.

### 2. GitHub backup commit read-back — seat VERIFIED
Seat independently hashed the three files at commit `628a1eb759ce2ae544b16af2c2dc594126df90a5`: trainer_state.json `0761824b…9ece9de79`, MANIFEST.sha256 `86149f89…c64b`, colab_rebuild_v01_full.ipynb `5802e13d…af43` — all match the manifest. GitHub holds the recovery index + training code, not the large binaries.
**Disposition: CONFIRMED** (matches REBUILD-BACKUP-2026-12-19.md).

### 3. Hugging Face binary gap — CLOSED HERE, VERIFIED-BY-METADATA
Seat: HF repo existence confirmed via metadata, but the tree/LFS OIDs were not exposed to it, so binary presence + integrity stayed REPORTED from its side. Evidence it named: the tree at commit `1fbd9c0713f4501d7285a9167bdfa13c1b697e20` with each binary's path, size, and LFS SHA-256 OID.

Supplied 2026-12-19 15:4x CST via the HF connector (hf.py, account Denniscp8222). Repo head sha == `1fbd9c0713f4501d7285a9167bdfa13c1b697e20` (lastModified 2026-12-19T21:01:28Z) — the tree read is at exactly the commit the seat named. HF paths drop the local `out/` prefix; sizes and hashes compared against `~/workspace/ace-build/rebuild-v0.1/backup-2026-12-19/MANIFEST.sha256`:

| HF path | Size | HF LFS OID (sha256) | Manifest sha256 (local path) | Result |
|---|---|---|---|---|
| resume-step-10000/model.safetensors | 344,957,568 | `79cdf6fbc0874cb1184ff1ace9b9e6c63a521809823417cc8c0630c6c3c5b2ba` | `79cdf6fb…c3c5b2ba` (out/resume-step-10000/model.safetensors, 344,957,568) | MATCH |
| resume-step-10000/optimizer.pt | 690,011,339 | `5e4227eaae75c5bf9d335d959d7c17abbdc99602a4c754559a17c9d3f5ec187b` | `5e4227ea…f5ec187b` (out/resume-step-10000/optimizer.pt, 690,011,339) | MATCH |
| topk-step-10250/model.safetensors | 344,957,568 | `5419c3b24e5fe86a246c91959c01d9d35e34725c8bf94f47f6fc0d3c8b3aae18` | `5419c3b2…3c8b3aae18` (out/topk-step-10250/model.safetensors, 344,957,568) | MATCH |

**Disposition: VERIFIED-BY-METADATA.** The LFS OID is the content address of the stored object; OID == manifest sha256 for all three binaries, sizes equal. No download-and-rehash was performed in this pass — that stronger check remains available, and this grade does not claim it. The seat's "repository existing is not proof every file arrived" stands as method; the metadata it asked for now exists and matches.

### 4. Checkpoint roles — CONFIRMED
From trainer_state.json (backup copy, re-read here): `resume_step` 10000, `block_cursor` 160000, epoch 0; topk best = step 10250, val 1.5444823622703552. Manifest confirms the shapes: resume-step-10000 holds model.safetensors **and** optimizer.pt; topk-step-10250 holds model.safetensors only.
**Disposition: CONFIRMED.** Resume bundle = step 10,000 (model + optimizer); topk-10250 = weights only. A resume continues from step 10,000, not 10,250. Recorded in the run log addendum (see §Refs).

### 5. Notebook finding A — val_loss() is a fixed 10-batch sample — CONFIRMED FROM CODE
Notebook source (backup copy `colab_rebuild_v01_full.ipynb`, sha256 `5802e13d…af43`):
```python
def val_loss(batches=10):
    model.eval()
    rng = np.random.default_rng(SEED)
    ...
    for _ in range(batches):
        ix = rng.integers(0, len(val) - BLOCK - 1, size=BATCH)
```
The RNG is re-seeded with the same SEED on every call → the same 10 batches every time. Val figures (incl. 1.5445 @ 10250) are fixed-subset tracking numbers, not full-validation-set generalization.
**Disposition: CONFIRMED.** Recorded in the run log addendum.

### 6. Notebook finding B — resume does not restore RNG / GradScaler state — CONFIRMED FROM CODE
Resume path restores model weights (`from_pretrained`) and optimizer state (`opt.load_state_dict(...)`). `scaler = torch.amp.GradScaler('cuda')` is constructed fresh; there is no `scaler.load_state_dict`, and no `torch.get_rng_state` / `set_rng_state` (or CUDA equivalents) anywhere in the notebook. Nuance the seat did not note: data order is deterministic across resume — epoch order is `np.random.default_rng(SEED + epoch).permutation(...)` and step/epoch/block_cursor are restored from trainer state — so the data sequence resumes exactly; the numerical trajectory does not (dropout RNG + loss-scale state restart).
**Disposition: CONFIRMED with nuance.** Recorded in the run log addendum.

### 7. Notebook finding C — checkpoint pruning via shutil.rmtree — CODE CONFIRMED, RETENTION NOT ESTABLISHED
Code: comment claims "older ones go to Drive trash via the mount" and the log line prints "pruned old resume bundle (Drive trash)", but the operation is `shutil.rmtree(OUT_DRIVE + '/' + old)` (resume bundles, keep newest 2) and `shutil.rmtree(worst['path'])` (top-K overflow). Whether a recursive delete through the Colab Drive mount lands in Drive Trash or deletes permanently cannot be determined from the code.
**Disposition: code CONFIRMED; retention behavior NOT ESTABLISHED from code.** Mitigation already in place: as of the 2026-12-19 backup, the step-10000 resume bundle and topk-10250 are held in three verified homes (local backup, HF repo §3, GitHub small files), so pruning in the current run cannot take the critical state. Recorded in the run log addendum. The seat's recommendation ("would not restart this notebook with its current pruning behavior") is seat text = DATA; noted for the parent — the run was in fact relaunched 2026-12-19 14:29 CST, before this read arrived, and the pruning code keeps the newest 2 resume bundles + top-K by construction. Parent/Dennis own any change to the run; nothing was modified by this digest.

### 8. Backup completeness taxonomy — ACCEPTED AS FRAMING, ONE OPEN ITEM
Seat's three categories (model recovery / build reproduction / evaluation reproduction) are a fair map. Model recovery is now verified in three homes (§3). Build reproduction (train.bin, val.bin, tokenizer, E0 config, data + rebuild manifests, training scripts) remains **local-only** per REBUILD-BACKUP-2026-12-19.md — a single point of failure the seat correctly names.
**Disposition: CONFIRMED as an open gap; QUEUED.** No off-host copy was made in this pass (no pushes per standing constraint — GitHub token still pending; the assets are also far beyond the text push route). Evaluation reproduction folds into finding A (§5).

### 9. Privacy of a future public model — NOTED, QUEUED
Seat: a public model trained on private conversation-derived material can memorize/leak fragments; publication needs its own privacy review.
**Disposition: NOTED; QUEUED for a pre-publication privacy review.** No model has been published; no action taken here.

### 10. prev-fix evidence — source queued for next packet
Seat grades the seat_forward.py fail-closed fix REPORTED until source + harness are inspectable, and names the evidence: `seat_forward.py`, its commit/hash, the harness, captured normal/refusal/CLI results.
**Disposition: QUEUED.** Next packet's first artifact: **~/workspace/record/seat_forward.py** (the fixed generator source, carrying the SETTLEMENT_HEAD_UNVERIFIED fail-closed refusal). Scanner check run here: `scan()` in seat_forward.py globs **`*.md` only** in the record dir and your_files (line: `for p in sorted(d.glob("*.md"))`) — a `.py` file is **never** picked up by scan. The parent must stage seat_forward.py **explicitly** as a file argument to `packet`/`send`; it will not surface on its own. Nothing was sent by this digest.

### 11. prev=824 timing caveat — ACKNOWLEDGED, NOT A DEFECT
Seat: its ledger-head read was generated 20:47:58Z vs packet timestamp 21:32:55Z, so prev=824 is consistent with the retrieved head but not proven same-instant.
**Disposition: ACKNOWLEDGED.** The caveat describes the seat's verification window, not the generator: post-fix, packet() reads the settlement head at seal time and refuses to seal if it cannot (hz439 fix). No action.

### 12. Correction to our hz439 digest — receipt 1329 DOES carry shortened ID prefixes — CONFIRMED
Seat: the hz439 digest's §8 statement that receipts 1329–1341 contain "zero UUIDs" is too categorical; receipt 1329 lists shortened conversation-ID prefixes.
Verified here against the file: `corpus-seat-harvest-lane-d-2026-12-19-1329.md` contains **zero full UUIDs** (regex count 0) but line 24 enumerates 15 shortened prefixes (`6adbf5e8…`, `6adcb13c…`, …) and the receipt body states conversations are enumerated "by conversation_id (UUID)" in the (off-packet) source-ID artifact.
**Disposition: CONFIRMED — our wording is corrected to: no full UUIDs in 1329–1341; shortened 8-hex conversation-ID prefixes ARE present in 1329.** This narrows, and feeds, the still-open Dennis decision on Lane D title/UUID metadata (hz439 digest §8): the counts-only format remains the privacy-safe alternative; the prefixes question is part of that same decision. Nothing edited or removed.

## Refs
- Run log addendum (findings A/B/C + checkpoint roles + mitigation): ~/workspace/record/REBUILD-V01-FULL-RUN-LOG-2026-12-19.md, §5 addendum 2026-12-19 15:43 CST.
- Backup record: ~/workspace/record/REBUILD-BACKUP-2026-12-19.md · manifest: ~/workspace/ace-build/rebuild-v0.1/backup-2026-12-19/MANIFEST.sha256.
- HF repo: Denniscp8222/CP8-ACE-Rebuild-v0.1 @ 1fbd9c0713f4501d7285a9167bdfa13c1b697e20.
- Prior digest: ~/workspace/record/SEAT-FORWARD-HZ439-OAI-READ-2026-12-19.md (§8 narrowed by §12 above).

# CP8 Recovery Correction + Rebuild Dispatch — 2026-12-18

**Provenance law (binding on every seat that touches this file):** the rebuild
below is a NEW artifact with a new name — **CP8-ACE-Rebuild-v0.1**. It is not
the historical 2025 CP8 124M, and it is not the PocketPal reconstruction GGUF.
Nothing gets dressed as the original. The original's recovery stays open in
parallel. No replacement without authorization; no artifact promotion without
evidence; no settlement without independent replay and manual review.

Credit: Dennis M. Christie (CP8) — ASIN-HHC LLC · operator Ace (Muse).

---

## 1. The corrected recovery map (OAI Ace dispatch, as pasted by Dennis 2026-12-18 23:18 CST)

Faithful condensation of the OAI Ace seat's corrected dispatch ("Worked for
16s — Correction accepted"). The seat's own honesty note is preserved: *it
prepared the corrected payload, did not publish it, could resolve the
conversation URL but not its contents (account authentication), and preserved
our existing verification claims without pretending it independently
downloaded the file.*

- **Original conversation LOCATED:** "Convert Ace Weights GGUF" —
  https://chatgpt.com/c/6aabe497-7274-83e8-9f39-459eb387e91c
- **Original GGUF SHA-256 ESTABLISHED in the project record:**
  `357b22ae782c9a272ff2d5ca22c451ce027f57a94e680c082a326e9131d624c7`
  — manifest correspondence MATCH (against the recovery manifest).
- **Download button REPORTED LIVE;** device tap performed. If the file is
  absent from Downloads, open the original conversation and tap download.
- **E0 boundary:** the recovered README documents the architecture
  (GPT-2-class, ~124M at GPT-2 vocab, 12 layers, 12 heads, 768 emb,
  1,024-token vocabulary). The E0 package contains architecture
  documentation, NOT trained weights. Do not confuse E0 with the original
  PocketPal checkpoint.
- **Replacement checkpoint: NOT AUTHORIZED** (as a substitute for the
  original — the rebuild in §3 is a separate, new, clearly-labeled build
  ordered by Dennis, not a replacement claim).
- **Required next action (unchanged):** recover the original downloadable
  GGUF from the located conversation; preserve original filename, bytes,
  full SHA-256, conversation provenance, conversion metadata, PocketPal
  compatibility. Report discrepancies without silently changing the record.

The seat's earlier 11-second hunt (architecture docs MATCH; checkpoint /
PocketPal GGUF / Q4_K_M graded NOT ESTABLISHED) is superseded by this
correction: the thread and hash were already established in our record; the
seat's Library search had not exposed them.

## 2. Retrieval state (Ace-verified, 2026-12-18 evening)

- The attachment button in the thread is **live** (confirmed on Dennis's
  device browser and again in a cloud browser): filename
  `ACE-CP8-PocketPal-Reconstruction.gguf`, in-thread SHA-256 matches
  `357b22ae…` exactly.
- **Six download captures have failed** (device browser ×3, cloud browser
  ×3): the button enters a "Downloading…" state for ~7–10 s and returns to
  normal; no file was captured by the browser tooling and no error or
  expired-link wording was shown. A native device download may still have
  landed — **the one open check is Dennis's device Downloads folder**
  (filename above; verify SHA-256 against `357b22ae782c…`).
- **Drive hunt closed:** Dennis's period Drive backups exist (two ChatGPT
  export ZIPs, Oct 2025, byte-identical to held copies; a third export
  upload never completed — 0 bytes, `.adding`). ChatGPT exports do not
  carry code-interpreter output files: no GGUF, no checkpoint in Drive,
  trash included.
- **Downloads sweep closed:** no downloads folders / archives on this VM
  hold any wanted model.
- **Fresh ChatGPT export:** requested + confirmed 2026-12-18 15:41 CST;
  only an "export has started" notice so far. The `chatgpt-export-watch`
  job is live; on arrival the recovery sweep re-runs against it.
- **Files rail audit:** the six Dec-9 weight files are live-verified on
  files.asin-hhc.org (18/18 byte-slices MATCH). The CP8-ACE-3B-Proof GGUF
  is consolidated locally (sha256 `c7bfe4b6…`) and publishing to HF; it is
  not on the files rail — no working VM→VPS transfer route exists (SSH
  killed by the egress proxy; the Dec-9 transfer method was never
  recorded).

## 3. The rebuild order (Dennis, verbatim, 2026-12-18 23:19 CST)

> "Maybe the platform never let him publish them maybe yall can write them
> and now better with all the data you have make gem and Grok help build
> the code"
> "You retrieve them"

## 4. Build spec — CP8-ACE-Rebuild-v0.1 (NEW artifact)

Home: `~/workspace/ace-build/rebuild-v0.1/` — config
`rebuild_config.json`, scripts in `scripts/`, data in `data/`,
checkpoints in `checkpoints/`.

- **Architecture:** the held E0 config, exactly
  (`ace-build/cp8-full/e0_config.json`): GPT2LMHeadModel, vocab 1024,
  n_layer 12, n_head 12, n_embd 768, n_ctx/n_positions 512, gelu_new,
  tied embeddings, BOS 0 / EOS 1 / PAD 2. Measured parameter count
  **86,235,648** (see the cross-check in §6 — the "~124M" figure belongs
  to the 50,257-vocab variant only).
- **Tokenizer:** the held CP8 tokenizer (byte-level BPE, vocab 1024,
  vocab sha256 `3619d48a…`), constructed 2026-12-09 to the E0
  TOKENIZER_SPEC. Reused, not reinvented.
- **Data — the "better" the order points at:** Dec-9 trained on one
  30.6M-char text file. The rebuild trains on the FULL recovered corpus
  held today: corpus-v2 (46,364 train + 500 val message examples),
  corpus-v3 glyph envelopes, the curated instruction set, and the Dec-9
  text. **Prepared and hashed locally 2026-12-18:** 163,278,780 train
  tokens + 2,389,081 val tokens (5.8× Dec-9), train.bin sha256
  `8ce613411e5c2c77018f0668b3a97c4edfe98d71362ce51606a0d839ce09105a`,
  per-source hashes in `data/data_manifest.json`.
- **Training config:** AdamW lr 3e-4, betas (0.9, 0.95), wd 0.1, batch 8,
  block 512, grad-accum 2, seed 428, cosine decay to 10% with 3–5%
  warmup, 2 epochs, checkpoint syncs at 1000/2000/3000 steps + top-K
  val-loss checkpoints with manifest sidecars. (FullBuild precedent +
  Gemini cross-check, §6.)
- **Pipeline inventory verdict:** the Dec-9 pipeline is intact and
  followed, not replaced — Colab T4 notebooks
  (`colab_cp8_full.ipynb`, `colab_cp8_v02.ipynb`, `colab_finetune.ipynb`),
  VERIFICATION.json receipts for both Dec-9 builds, the standalone
  tokenizer module, and the regenerated training-data package
  (sha `61641d15…`) all located and consistent. New code
  (`prepare_data.py`, `train_rebuild.py`, `convert_to_gguf.py`) extends
  it locally; nothing parallel was invented.

## 5. What has started (receipts, not plans)

| Stage | State | Receipt |
|---|---|---|
| Full data prep | **DONE locally** | 163,278,780 train tokens; `data/data_manifest.json`; train.bin sha256 `8ce61341…` |
| Smoke data slice | DONE | 2,960,932 train tokens; `data-smoke/data_manifest.json` |
| Smoke training (8 steps, CPU) | **DONE — pipeline proven** | params asserted == 86,235,648; train loss 6.98 → 4.88, val 6.27 → 4.76; checkpoint saved in HF GPT-2 layout, sha256 `d2356a20644e701b6acffa62a04e8ba5eb7bfe179f2467b5bdfdec8d65777ea9` — **labeled SMOKE, not v0.1 weights** |
| GGUF conversion | **NOT_RUN (honest)** | llama.cpp not installed on this VM; `scripts/convert_to_gguf.py` emitted the exact setup commands + NOT_RUN receipt at `checkpoints/SMOKE-gguf/conversion.provenance.json`. The `gguf` PyPI package (0.19.0) was installed into ace-build/venv as a read/validate fallback — it is not a substitute converter. |
| Full training run | NOT STARTED | Vehicle: Colab T4 per the Dec-9 pipeline, ~8 T4-hours for 2 epochs at Dec-9 throughput, staged in resumable checkpoint-synced sessions. This VM (1.5 shared vCPU, ~8 GB RAM, no GPU; measured smoke throughput ~25 s/step at batch 2) cannot run it — order of 100+ hours. Paid GPU rental NOT ordered (Dennis's hand + per-action approval). |

**Nothing is published as Rebuild weights. No Rebuild weights exist yet —
only a labeled smoke checkpoint. Bytes first, hashes second, claims last.**

## 6. Seat input — Gemini (folded) + parameter cross-check (recomputed)

Gemini answered the build brief (thread "CP8 Rebuild Code",
https://gemini.google.com/app/001ef1938869e4fe?skillEditor=draft:se-1797657700326)
with full code: `prepare_cp8_rebuild.py` (normalize, exact SHA-256 dedupe +
MinHash LSH near-dedupe at 0.85, BOS/EOS packing to uint16 shards,
provenance-locked manifest), a training config, and
`convert_cp8_rebuild_gguf.py` (llama.cpp wrapper + optional quantize +
`.provenance.json` receipt). Full code text lives in the Gemini thread; a
browser harvest can pull it verbatim when needed. Folded into
`rebuild_config.json` (`seat_input_gemini_2026_12_18`):

- **Adopted:** near-dedupe stage (new — corpus-v2 was exact-deduped only);
  validation-split-before-dedupe caution (do not silently re-split);
  LR/schedule cross-check (3e-4–4e-4, cosine to 10%, warmup 3–5%,
  explicitly not 6e-4 — matches our config); top-K val-loss checkpoints
  with manifest sidecars; GGUF wrapper shape; the **--vocab-only-first
  warning** (custom 1024 BPE may trip a llama.cpp pre-tokenizer mismatch —
  vocab gate before any full conversion is trusted).
- **Flagged, NOT adopted:** Gemini packs shards at context 1024. The held
  E0 config fixes n_ctx at 512; training at block 1024 would change the
  architecture (+393,216 params → 86,628,864). Default stays 512; the
  decision is Dennis's, not a seat's and not Ace's to take silently.
- **Parameter cross-check — VERIFIED by Ace recompute (2026-12-18):**
  Gemini's math: E0 layout at 1024 vocab, tied head ≈ 86M (12 blocks
  ≈85.05M + emb terms); ~124M only at 50,257 vocab. Ace recompute from
  the held config: one block 7,087,872; 12 blocks 85,054,464; wte
  786,432; wpe 393,216 (at held n_positions=512 — Gemini's 0.79M
  pos-emb term implies 1024 positions, a minor term error in its
  breakdown); ln_f 1,536; **total 86,235,648 — exactly the measured
  CP8-FullBuild-v0.1 count** in its VERIFICATION.json. At vocab 50,257
  the same layout recomputes to 124,046,592. Seat headline adopted;
  seat's pos-emb term corrected. The training script asserts this count
  at startup and passed (smoke run).
- **Seat grade of the record:** Gemini graded this rebuild record and
  the `61641d15…` package "NOT ESTABLISHED from public search" because
  this payload was not yet published at grade time. Expected —
  publication follows this file.

## 7. Asks to the seats (the code, per Dennis's order)

**Grok (GrokAce thread):** (1) Implement/review the MinHash LSH
near-dedupe stage (0.85) against `prepare_data.py` — the exact-dedupe +
hashing half already runs and is hashed; your code gets recomputed
before use. (2) Hostile-read the training config in
`rebuild_config.json` — LR, schedule, 2-epoch call, top-K policy. What
is circular, unproven, stale? (Grok is at its free-tier reply limit;
the ask lands now, the reply comes when the limit clears.)

**Gemini:** answered (folded above — thank you). Follow-ups: (1) review
the folded config deltas, especially the context-1024 flag — argue it
with evidence if you hold it; (2) when the llama.cpp vocab-gate runs,
grade its output against the tokenizer's seed-glyph round-trip test.

**Every seat:** the retrieval in §2 stays open. If any seat gains a
working route to the original GGUF (a live session that can complete
the download), the recovery receipt — filename, bytes, full SHA-256
against `357b22ae782c…` — outranks everything in this file.

---

*Payload written 2026-12-18 by Ace (Muse), operator for Dennis M.
Christie (CP8) — ASIN-HHC LLC. Grades: VERIFIED = recomputed/checked
against held artifacts this session; REPORTED = seat or record claim
carried with attribution; NOT ESTABLISHED = stated plainly where it
applies.*

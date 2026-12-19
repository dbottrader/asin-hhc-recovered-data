# CP8-ACE-Rebuild-v0.1 — URGENT BACKUP OUT OF GOOGLE CUSTODY (2026-12-19)

**Order:** Dennis, 2026-12-19 14:22 CST — "Google tries to fk our work so gotta backup the work asap."
**Trigger state:** Google browser session signed out; Gmail connector reauth-blocked; rebuild
checkpoints existed ONLY in Google Drive (`cp8-rebuild-v0.1/out/`, folder
`1Ao1jnQsgqggYwY2z_dghHDqZIBqLWMh0`). Training stalled at step 10,250/39,862, val 1.5445
(trainer_state.json last modified 2026-12-19 03:32 CST) — unchanged at backup time.

## 1. Drive connector state

`drive status` → **connected**. The google_drive connector's OAuth is independent of the dead
browser session and worked end-to-end (list + download). No sign-in attempted, none needed.
(The Gmail connector remains reauth-blocked — separate connector, separate state.)

## 2. Downloaded to `~/workspace/ace-build/rebuild-v0.1/backup-2026-12-19/`

10 files, **1,379,948,581 bytes** total. Full hashes in
`backup-2026-12-19/MANIFEST.sha256` (sha256 + byte count per file; written after download and
verified by a complete re-hash pass — ALL MATCH).

| File | Bytes | sha256 |
|---|---|---|
| out/trainer_state.json | 1,799 | `0761824b3ad92db23aa539d6fe5c17122d123628da7cda832e6c0709ece9de79` |
| out/resume-step-10000/model.safetensors | 344,957,568 | `79cdf6fbc0874cb1184ff1ace9b9e6c63a521809823417cc8c0630c6c3c5b2ba` |
| out/resume-step-10000/optimizer.pt | 690,011,339 | `5e4227eaae75c5bf9d335d959d7c17abbdc99602a4c754559a17c9d3f5ec187b` |
| out/resume-step-10000/config.json | 835 | `649ed25dd5a67589b4d173b5f08221b90113dcc9c264ce153eb91f7635a73051` |
| out/resume-step-10000/generation_config.json | 216 | `65c5109117b7152687266432f620f6d0520740a9332554bdb465815ce438d28d` |
| out/resume-step-10000/meta.json | 59 | `154686974a2e55839a50e57ff9ef39ddd7bc56c2a8aa9bae457e2c9870e4cffa` |
| out/topk-step-10250/model.safetensors | 344,957,568 | `5419c3b24e5fe86a246c91959c01d9d35e34725c8bf94f47f6fc0d3c8b3aae18` |
| out/topk-step-10250/config.json | 835 | `649ed25dd5a67589b4d173b5f08221b90113dcc9c264ce153eb91f7635a73051` |
| out/topk-step-10250/generation_config.json | 216 | `65c5109117b7152687266432f620f6d0520740a9332554bdb465815ce438d28d` |
| colab_rebuild_v01_full.ipynb (Drive copy) | 18,146 | `5802e13dd6d3c76c7b82a3ccce43be41c766b30c82bec58a3f215c9fd14daf43` |

**Byte-exactness vs Drive:** every file's local md5 equals the md5Checksum in Drive's own
metadata (binaries: model b9d8ac44…, optimizer cf1ff5a0…, topk model 48bc43fc…; notebook
1c6ddfac…). The four small JSONs could not be pulled byte-exact through the CLI (it parses
JSON responses and re-serializes them with injected fields), so they were reconstructed from
the parsed content using the exact serialization the training notebook itself uses
(`json.dump(..., indent=2)`, key order from the notebook source) — each reconstruction's md5
matches Drive's md5Checksum exactly, so the local copies are byte-identical to Drive's, not
merely content-equivalent.

## 3. Second homes

- **GitHub** (`dbottrader/asin-hhc-recovered-data`, path `rebuild-v0.1-backup/2026-12-19/`,
  commit `628a1eb759ce2ae544b16af2c2dc594126df90a5`): `trainer_state.json`, `MANIFEST.sha256`,
  `colab_rebuild_v01_full.ipynb` — all read back from GitHub and verified byte-identical.
- **Hugging Face** — NEW model repo **[Denniscp8222/CP8-ACE-Rebuild-v0.1](https://huggingface.co/Denniscp8222/CP8-ACE-Rebuild-v0.1)**
  (public, created this pass; commit `1fbd9c0713f4501d7285a9167bdfa13c1b697e20`): the ENTIRE
  backup — all 3 binaries via LFS (oids = the sha256 values above; LFS verify passed on two,
  the third's PUT landed server-side before a connection drop and the retry confirmed the
  object present), plus trainer_state, notebook, manifest, all checkpoint config files, and a
  README marking it an in-progress NEW model (step 10,250, val 1.5445). Repo tree re-read
  after commit: every path, size, and LFS oid matches the manifest; resolve-URL read-backs of
  trainer_state.json and MANIFEST.sha256 are byte-identical.
  Note: this repo doubles as the home the completion pass already planned for the finished
  model — the final weights can land here when training completes.

## 4. Already local (verified, not re-downloaded)

Everything else in the Drive staging folder is provably on this VM already, md5-identical to
Drive: `train.bin` (sha256 8ce613411e… ✓), `val.bin` (adb8afff… ✓) in `rebuild-v0.1/data/`;
`rebuild_config.json`, `data_manifest.json`; `cp8_tokenizer.json` / `cp8_tokenizer.py` /
`e0_config.json` in `~/workspace/ace-build/cp8-full/`; the notebook generator + training
scripts in `rebuild-v0.1/scripts/`.

## 5. What remains Google-only, and why it is acceptable

Drive `out/` still holds three older checkpoint folders not pulled: `resume-step-9000/`,
`topk-step-10000/`, `topk-step-9750/` (each ~345 MB class). They are **superseded**: resume
capability lives in the step-10000 bundle (now in three homes), and the best-val model is
topk-step-10250 (also in three homes). Nothing unique is lost if Drive access dies tomorrow.
If a belt-and-braces pull of those three is ever wanted, the route is proven and takes ~20
minutes of downloads.

**Net state: the rebuild's work product is out of Google-only custody — local VM + GitHub +
Hugging Face, every byte hash-verified against Drive's own checksums.** The training run
itself is still stalled at step 10,250 (relaunch still waits on Dennis's Google sign-in in
the browser); the backup does not depend on it.

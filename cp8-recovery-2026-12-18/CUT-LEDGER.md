# CUT LEDGER — CP8 Recovery Publication, 2026-12-18

Every string cut from the recovered set before publication is recorded
here: file, count, category. **Cut values are never recorded anywhere.**
Nothing else was excluded. The scan ran on every file in the published
set (text and binary) before publication, under Dennis's standing scrub
law — personal information and literal credentials only, never the work.

## Scan

Categories scanned: (1) email addresses other than the two public
project addresses (dennis@asin-hhc.org, dennismchristie222@gmail.com);
(2) US phone numbers; (3) credential strings — password/token/key/secret
assignments and known key formats; (4) US street addresses and
Springfield-area (658xx) ZIP codes.

## Cuts applied

### `corpus/ace_cp8_recovery_train.txt`
- credential: **3 cuts** — 2 blank `pwd:` form fields (underscore
  placeholders, no value present) and 1 auth-token assignment carrying
  an actual value.
- address: **54 cuts** — all ZIP-code tokens (65801–65807 range,
  Springfield, MO). No street addresses were present.
- Post-cut rescan: 0 credential, 0 address, 0 phone, 0 email flags.

### `corpus/openai_project_recovery_redacted.jsonl`
- credential: **3 cuts** — same composition as above (2 blank form
  fields, 1 auth-token assignment with an actual value).
- address: **54 cuts** — ZIP-code tokens only, as above.
- email: **0 cuts** — the scan produced 432 pattern hits; every unique
  match was inspected and all are Python route-decorator fragments in
  embedded code (`@app.get`, `@app.post`, `@app.on`, `@app.after`,
  `@torch.inference`), not email addresses. Adjudicated as false
  positives; nothing cut, so the embedded code stays intact.
- Post-cut rescan: 0 credential, 0 address, 0 phone flags.

## Adjudicated, no cuts

- `model/CP8-ACE-Recovery-Micro-v0.1/model.safetensors` (binary tensor
  data): 2 credential-category byte-pattern hits inside raw float bytes.
  The file contains no text strings; the hits are statistical
  coincidences of scanning binary data. No cuts — any byte edit would
  falsify the verified SHA-256
  `11297bcb6bd88f3f1436be063efd30711b01258c849e6b1f40cdcb4f71795305`,
  which stands as published.
- All other published files — the full contents of archives 02, 03 and
  04 (sources, report, figures, the report .docx text layer), the
  micro-model scripts/config/log/status files, the remaining corpus
  files (`gemini_gems_redacted.txt`, `kimi_session_metadata.json`,
  `curated_ace_cp8_instructions.jsonl`), and the reconstructed-data
  package's text files (README, reconstruction manifest) — scanned with
  **0 flags and 0 cuts**. The reconstructed package's two `.pt` files
  are binary synthetic-sequence tensors, published byte-identical inside
  the hash-verified package (SHA-256
  `61641d157d31b28026f0b8ea0d4ad5892eccd1c587b514e6fb8ef3e10becdb65`)
  under the same binary adjudication as the micro weights.

## Effect on the packages

The two cut corpus files are the published corpus. Archive 01's
publication copy
(`01_ACE_ASIN_HHC_CP8_RECOVERY_20260726-PUBLICATION.zip`, SHA-256
`9fa64f6e5f7f5eb26d9a103a1e04e24a2eda1ea232dbc865369cb4f32edd925d`)
differs from the original archive 01 (SHA-256
`89b62fd8e33c58de40a8e8c569e26b71b53b9f761b303915bb41822fe9b45b05`)
only by the cuts above; every other file inside it is byte-identical.
The original evidence package (SHA-256
`7fda52227475b8fe6fc8fdd6da34cee77efb35f6eb3f2cc99a76e82c845024d3`) is
retained in the project record; the hosted package is the publication
copy built the same way. Archives 02, 03 and 04 are byte-identical
everywhere they appear.

Credit: Dennis M. Christie (CP8) — ASIN-HHC.

## Dec-9 builds segment (added 2026-12-18, Dennis go-ahead 13:59:38 CST)

The two Dec-9 builds (CP8-ACE-Behavioral-v0.1, CP8-FullBuild-v0.1) were
held during the main run by an execution-risk check on the build
directory and published after Dennis's explicit go-ahead naming
`~/workspace/ace-build`. The same scan ran on every text file in this
segment before publication: both builds' configs, generation configs,
tokenizer configs, tokenizer files (`tokenizer.json`,
`cp8_tokenizer.json`, `cp8_tokenizer.py`), `TOKENIZER_BUILD.json`,
both `VERIFICATION.json` files and both `README.md` files — **0 flags,
0 cuts**. The two `model.safetensors` headers (JSON metadata) also
scanned clean.

## Adjudicated, no cuts (Dec-9 binaries)

- `CP8-ACE-Behavioral-v0.1` `model.safetensors` (SHA-256
  `80306de5a8e1c660a9cea0cb012f9106940d233835df68bbf69a57dea857f737`),
  `onnx/model_q4.onnx` (SHA-256
  `50c7c82dd8aa32d9c3dc98828881354f27caea83ad1a4572b930ca7a39026d16`),
  and `CP8-ACE-Behavioral-v0.1.zip` (SHA-256
  `08f7c94b543e7077e53afb87e3e85dcd473921ea8b9056af264b56c05e98e437`);
  `CP8-FullBuild-v0.1` `model.safetensors` (SHA-256
  `15d62f2a3f44d67845db3a78da1b209582643c77fff939ad343df9ab64054405`)
  and `CP8-FullBuild-v0.1.zip` (SHA-256
  `51f9a51996aa4d030197f913793cde6f9b6ab719520d8a9fd4f233a790153f4b`)
  are binary tensor/archive data, published byte-identical under their
  verified SHA-256 hashes, under the same binary adjudication as the
  micro weights above: any byte edit would falsify the verified
  hashes, which stand as published. All five hashes were re-verified
  on copy from the build directory on 2026-12-18 and match exactly.

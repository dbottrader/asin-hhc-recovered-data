# Dec-9 builds — CP8-ACE-Behavioral-v0.1 + CP8-FullBuild-v0.1

Two December 9, 2026 builds, located on our disk by the 124M hunt and
hash-verified. File publication completed 2026-12-18 under Dennis's
explicit go-ahead (13:59:38 CST: "Publish the Dec-9 builds from
ace-build too"), after an execution-risk check on the build directory
held this segment during the main publication run.

**Grading (read before citing): these are Dec 9, 2026 builds. They are
NOT the historical 2025 CP8 weights** — each build's own
VERIFICATION.json states the historical weights were never recovered.
CP8-FullBuild-v0.1 was labeled ~124M; its own VERIFICATION.json
**measures 86,235,648 parameters** (the ~124M label assumed GPT-2's
50,257 vocabulary; the frozen glyph vocabulary is 1,024).

## CP8-ACE-Behavioral-v0.1 (`behavioral-v0.1/`)

A true 124M GPT-2 small fine-tune, trained 2026-12-09 (Colab T4,
2,458 steps, loss 3.73 → 2.24). Configs, tokenizer files and
VERIFICATION.json in `behavioral-v0.1/`. Binaries in the Hugging Face
dataset `Denniscp8222/ASIN-HHC-Code-Corpus`:

- `model.safetensors` — 497,774,208 B — SHA-256
  `80306de5a8e1c660a9cea0cb012f9106940d233835df68bbf69a57dea857f737` —
  resolve/main/CP8-ACE-Behavioral-v0.1.safetensors
- `onnx/model_q4.onnx` — 134,085,764 B — SHA-256
  `50c7c82dd8aa32d9c3dc98828881354f27caea83ad1a4572b930ca7a39026d16` —
  resolve/main/CP8-ACE-Behavioral-v0.1-model_q4.onnx
- `CP8-ACE-Behavioral-v0.1.zip` — 463,361,180 B — SHA-256
  `08f7c94b543e7077e53afb87e3e85dcd473921ea8b9056af264b56c05e98e437` —
  resolve/main/CP8-ACE-Behavioral-v0.1.zip

## CP8-FullBuild-v0.1 (`fullbuild-v0.1/`)

The geometric build (E0 architecture, from scratch, trained
2026-12-09, 3,415 steps), measured 86,235,648 parameters. Configs,
tokenizer files and VERIFICATION.json in `fullbuild-v0.1/`. Binaries
in the same HF dataset:

- `final/model.safetensors` — 344,957,568 B — SHA-256
  `15d62f2a3f44d67845db3a78da1b209582643c77fff939ad343df9ab64054405` —
  resolve/main/CP8-FullBuild-v0.1.safetensors
- `CP8-FullBuild-v0.1.zip` — 320,107,825 B — SHA-256
  `51f9a51996aa4d030197f913793cde6f9b6ab719520d8a9fd4f233a790153f4b` —
  resolve/main/CP8-FullBuild-v0.1.zip

All five binary hashes were re-verified on copy from
`~/workspace/ace-build` on 2026-12-18 and match the hunt's values
exactly. The text files in this directory were scanned under the same
rules as the main publication (see `../CUT-LEDGER.md`): 0 flags,
0 cuts.

The screenshot-cited hash `357b22ae…` is the PocketPal reconstruction
GGUF hash; that attachment is no longer downloadable.

Credit: Dennis M. Christie (CP8) — ASIN-HHC.

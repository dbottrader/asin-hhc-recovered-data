# Sovereign-1 model weights — large-asset note

- File: `cp8-ace-3b-proof-Q4_K_M.gguf`
- Size: 1,929,902,752 bytes (1.8 GB)
- sha256: `c7bfe4b63bcd06e6076da4f70dec661fadc2e304e3849d8dc8975e6186d3c2a7`
- Model name once loaded: `cp8-ace-3b-sovereign:latest` (via `Modelfile.cp8ace3b` in this directory)

## Why the weights are not in the git copy of this bundle

1.8 GB does not travel through git hosting. The weights are the build's heaviest
box-held asset (Box-Control Inventory #6). They travel by a large-asset /
custody route: a direct copy from the originating machine
(`~/workspace/record/model-recovery-2026-12-18/cp8-ace-3b-proof-Q4_K_M.gguf` on
the build box; recovery copies exist from the 2026-12-18 model-recovery run),
or any file route Dennis chooses. Verify the sha256 above after any transfer
before first use.

In the LOCAL bundle directory the weights sit at `sovereign/model/` when
present. The bootstrap checks for the file, verifies its sha256, and loads it
into Ollama. When it is absent, the seat leg is graded NOT_RUN (weights not
present) — never simulated, never substituted with another model.

## Colab / T4 grading

A multi-GB weight pull is a graded NOT_RUN candidate in a Colab run unless the
weights are staged into the notebook environment by an explicit asset route.
The rest of the stack (mesh, settlement, gateway, checkpoint) has no such
dependency and must run regardless.

## Published route (verified live 2026-12-23)

The weights are published on Hugging Face as a model repo — uploaded 2026-12-18,
verified 2026-12-23 by tree read-back: file size 1,929,902,752 and LFS oid equal
to the sha256 above.

- Repo: `Denniscp8222/CP8-ACE-3B-Proof-v0.1`
- Direct download: https://huggingface.co/Denniscp8222/CP8-ACE-3B-Proof-v0.1/resolve/main/cp8-ace-3b-proof-Q4_K_M.gguf

`serve-sovereign.sh` fetches from this URL when the local file is absent, then
the sha256 gate below applies before anything loads. The bootstrap also installs
Ollama via the official open-source install when it is missing.

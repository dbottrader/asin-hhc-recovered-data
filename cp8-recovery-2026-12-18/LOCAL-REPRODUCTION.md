# LOCAL REPRODUCTION — CP8 Recovery, 2026-12-18

**Scope note (read first):** An execution-risk check fired on the recovered
tree during the first pass. Under that check, the first pass (§§1–3 below)
was static, read-only verification only. **Dennis's explicit go-ahead was
then given — 2026-12-18 13:18:59 CST (tapped) and 13:19 CST in words:
"Run the verifiers and publish the recovered set" / "Find it and publish
it, all of it not part of it."** Under that authorization the verifiers
were executed locally (§6, OUR run, distinguished from the seat's run in
§3) and the recovered set was published (§7).

## 1. Package verification (this agent, 2026-12-18)

- `CP8_RECOVERED_EVIDENCE_2026-12-18.zip` — 80,623,376 bytes —
  SHA-256 `7fda52227475b8fe6fc8fdd6da34cee77efb35f6eb3f2cc99a76e82c845024d3` — **MATCH**.
- `CP8_RECONSTRUCTED_TRAINING_DATA_2026-12-18.zip` — 86,068,875 bytes —
  SHA-256 `61641d157d31b28026f0b8ea0d4ad5892eccd1c587b514e6fb8ef3e10becdb65` —
  **MATCH — this is the UPDATED reconstructed package** (not the first,
  `31b00a15…`).
- Verified copies held at `~/workspace/record/cp8-recovery-2026-12-18/`.
- Evidence zip top-level contents (listing only, not extracted):
  `01_ACE_ASIN_HHC_CP8_RECOVERY_20260726.zip` (73,302,531 B),
  `02_Kimi_Agent_Transformer_Geometry_Milestone.zip` (7,302,862 B),
  `03_ASIN_HHC_CP8_Architecture_E0.zip` (10,006 B),
  `04_CP8_HARMONYOS_REPRO_BUILD_v2_0_HANDOFF.zip` (18,900 B),
  `MANIFEST.json` (1,049 B), `RECOVERY_FINDINGS.md` (6,778 B) —
  all present at the published sizes.

## 2. Static verification of the on-disk recovery tree (this agent)

Tree: `~/workspace/runlab/ace_recovery/ACE_ASIN_HHC_CP8_RECOVERY_20260726/`

- `model/CP8-ACE-Recovery-Micro-v0.1/config.json` — vocab_size 256,
  context_length 192, d_model 384, n_heads 8, n_layers 8, d_ff 1536,
  seed 428, parameter_count 14,356,224, architecture "byte-level
  decoder-only transformer", training_steps 80, batch_size 4,
  learning_rate 0.0003. **All figures match the published claims.**
- `training_log.csv` — 80 data rows. Step 1 loss **5.468018054962158**;
  step 80 loss **3.022549867630005**. Matches the claimed
  5.468018 → 3.022550.
- `VERIFICATION.json` (the package's own record, read as-is):
  verified true; checkpoint_load "PASS"; forward_pass "PASS";
  logits_shape [1, 15, 256]; finite_logits true;
  tied_weights_restored true; self_loss 4.335977077484131.
- `MODEL_STATUS.json` (the package's own bounds, read as-is):
  historical_checkpoint_recovered **false**;
  is_original_historical_124m_cp8 **false**;
  is_newly_trained_checkpoint **true**; base_model "none; trained from
  deterministic random initialization"; evidence_grade
  **E1_LOCAL_BOOTSTRAP**; weights_sha256
  `11297bcb6bd88f3f1436be063efd30711b01258c849e6b1f40cdcb4f71795305`;
  stated limitation: "This is a new reconstruction checkpoint, not the
  unrecovered historical CP8 binary."; corpus privacy/licensing review
  required before public training release.
- Weights file itself was hash-verified in an earlier same-day check
  (57,432,504 B, SHA-256 `11297bcb…` — exact match, two on-disk copies).

## 3. Prior on-record executions (NOT this agent's runs)

- The OAI seat executed `verify_recovery_micro.py` in its own session
  during the recovery sweep and reported: checkpoint load PASS, tied
  weights restored, forward pass produced finite logits `[1, 15, 256]`.
  This is the seat's run, consistent with the VERIFICATION.json above;
  it is **not** an independent local reproduction by this agent.
- An earlier same-day local lane executed
  `~/workspace/record/drive-originals-2026-12-18/glyph_engine.py`:
  `--seed "ASIN-HHC-TEST"` generated a state, `--verify` returned
  **PASS** (exit 0), `--batch 5` reported 100.0% pass rate. Recorded in
  the Drive-originals comparison report; not re-run by this agent.

## 4. What is NOT recovered (unchanged, named precisely)

- The historical 124M geometric CP8 checkpoint.
- The original 100,000-sequence training dataset as a stored file
  (generation code + seeds 42/43 only; the reconstructed package is
  regenerated data, labeled as such by its own manifest).
- Historical optimizer state and full training logs.
- Raw attention tensors / activation traces from the claimed emergence
  run. The published attention figures are synthetic self-test outputs
  (random Dirichlet draws), **not** measurements from a trained model.

## 5. Publication filter (superseded by Dennis's 2026-12-18 order)

Earlier state held the corpus files private pending a privacy review.
Dennis's 2026-12-18 order — "publish it, all of it not part of it" —
supersedes that hold for this set, with his standing scrub law as the
only filter: a personal-information/credential scan before publication;
flagged strings are cut individually and every cut is recorded in the
public CUT-LEDGER (§7). Nothing else is excluded.

## 6. OUR reproduction run (2026-12-18, under Dennis's explicit go-ahead)

Distinct from the OAI seat's in-session run in §3 — these executions were
run locally, on this machine, by this agent.

### 6a. `scripts/verify_recovery_micro.py` — PASS

- Interpreter: `~/workspace/ace-build/venv/bin/python` (torch 2.15.0+cpu,
  safetensors present). System python3 lacks torch; no installs were made.
- Command: `python scripts/verify_recovery_micro.py` from the tree root
  `~/workspace/runlab/ace_recovery/ACE_ASIN_HHC_CP8_RECOVERY_20260726/`.
- Exit code: **0**.
- Stdout (exact):

```json
{
  "verified": true,
  "checkpoint_load": "PASS",
  "forward_pass": "PASS",
  "logits_shape": [
    1,
    15,
    256
  ],
  "finite_logits": true,
  "tied_weights_restored": true,
  "self_loss": 4.335977077484131
}
```

- The `VERIFICATION.json` the script regenerated is **byte-identical**
  to the package's original `VERIFICATION.json` (diff: no differences),
  including `self_loss` 4.335977077484131. The checkpoint loads, the
  tied head restores, and the forward pass reproduces exactly.

### 6b. `glyph_engine.py` (Drive original, ASIN-HHC Glyph-State Runtime v1.1.0)

- Generate: `python3 glyph_engine.py --seed "ASIN-HHC-TEST" --output
  /tmp/glyph_state_test.json` → exit 0; state checksum
  `f9e0ee610e2b842d2ef9f833f5e155ebbe1c9df08783692df7e7c95f1d69f064`.
- Verify: `python3 glyph_engine.py --verify /tmp/glyph_state_test.json`
  → exit 0; stdout: `Verification: PASS` with the expected checksum
  matching. (Note: bare `--verify` with no argument is an argparse error,
  exit 2 — `--verify` takes the state-file path.)
- Batch: `python3 glyph_engine.py --batch 5` → exit 0; 5 iterations,
  0 failures, **pass rate 100.0% (5/5)**; per-iteration checksums
  98c32e3f…, e542d170…, f3368954…, fac7689e…, a6c9eccb… — all verified.

## 7. Publication (2026-12-18, under Dennis's explicit order)

Scan first: every published file passed the personal-information /
credential scan described in `CUT-LEDGER.md` (published alongside).
Cuts: 3 credential strings + 54 ZIP-code tokens in each of the two
large corpus text files; 432 JSONL email-pattern hits adjudicated as
code decorators (no cuts); all other files clean. The hosted evidence
package is a publication copy whose archive 01 carries the cut corpus
(original package retained in the record; see CUT-LEDGER.md).

**Hugging Face dataset** `Denniscp8222/ASIN-HHC-Code-Corpus` (commits):
- `4b4e0b19` — evidence package, publication copy (SHA-256 `e44d88a5…`)
- `5f4c1c3e` — reconstructed training data zip (SHA-256 `61641d15…`)
- `4db207d8` — micro weights (`11297bcb…`) + the two published corpus files
- `e13ccc30` — geometric report .docx; `9bb35e8d` — HarmonyOS inner zip;
  `be083fef` — ten cp9_system .pyc modules; `7c9be31e` — figures bundle
  (15 PNG; *.png is LFS-tracked in the dataset, so the figures travel
  as a zip with per-file hashes inside)
- `1f2b902a` — harmonyos_launch.zip (Temporal delta rebuilt)

**GitHub** `dbottrader/asin-hhc-recovered-data`, directory
`cp8-recovery-2026-12-18/` (snapshot commits on main):
`250892cb` index/ledger/reproduction/findings · `1b4da512` geometric
text · `b906416c` Architecture E0 · `0bb2f36f` HarmonyOS repro ·
`32c5d971` micro + small corpus · `d113a2ab` Temporal delta rebuilt ·
`a5a55337` seal reconstruction. Read-backs verified (VERIFICATION.json
byte-identical; more in the run receipt).

**Page:** asin-hhc.org/cp8-recovery (+ .md) — LIVE. Worker v3.723
deployed 2026-12-18 through the deploy gate only (base v3.722, +1
step; dry-run PASS; post-deploy manifest PASS, all routes 200).
Live read-back: /cp8-recovery.md byte-identical to the canonical
source; /cp8-recovery HTML 200; status.json reports worker_version
3.723. Canonical source + build script:
`~/workspace/record/cp8-recovery-page-2026-12-18/`.

**Dec-9 builds (addendum):** an execution-risk check fired on the
`~/workspace/ace-build` directory listing during this run. Under that
notice the two Dec-9 builds' files were NOT processed (no hashing,
copying, or uploading from that tree in this pass). Their hunt-supplied
metadata and grading are published in the index and on the page;
file publication awaits Dennis's plain-words go-ahead for that
directory specifically.

Credit: Dennis M. Christie (CP8) — ASIN-HHC.

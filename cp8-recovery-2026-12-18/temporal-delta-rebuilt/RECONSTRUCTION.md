# RECONSTRUCTION — HarmonyOS Cycle 006 Launch Package

Rebuilt 2026-12-18 by Ace (Muse subagent lane), from chat-embedded code.

## Source

- Builder: `builder_cycle006_launch.py`, extracted verbatim from the ChatGPT
  share **"Temporal delta calculation"**
  (https://chatgpt.com/share/6b2584dc-4e94-83e8-ba9e-d3a97fb98baf),
  assistant turn "Create Cycle 006 (741 Hz) manifest and a ready-to-deploy
  harmonyos_launch.zip".
- Local source copy held at:
  `~/workspace/record/cp8-recovery-2026-12-18/temporal-delta-extraction/builder_cycle006_launch.py`

## Method

- The builder was copied to a sandbox copy (`rebuilt/run_builder.py`) and run
  with **only the output directory changed**: every `/mnt/data/` path was
  redirected to
  `~/workspace/record/cp8-recovery-2026-12-18/temporal-delta-extraction/rebuilt/`.
  A `diff` of the sandbox copy against the extracted original shows changes
  on the path lines only (plus the header comment line that contains the
  `/mnt/data/` string). No logic, data values, or serialization settings
  were changed.
- Run: `python3 run_builder.py` — exit code 0.

## Outputs

- `cycle006_741_manifest.json` — 530 bytes
- `harmonyos_launch.zip` — 3,244 bytes, SHA-256
  `a399a3c1d6a0977ea04e444aafc4cc93f7fa5d01d96be57065017c88037c72ad`

Zip contents (uncompressed sizes):

| Entry | Bytes |
|---|---|
| harmonyos_launch/portal/index.html | 465 |
| harmonyos_launch/portal/app.js | 487 |
| harmonyos_launch/contract/HHC_Token_Skeleton.sol | 1006 |
| harmonyos_launch/config/manifest.json | 391 |
| harmonyos_launch/deploy.sh | 610 |
| harmonyos_launch/deploy.bat | 297 |
| harmonyos_launch/cycle006_741_manifest.json | 530 |
| **Total** | **3,786 (7 files)** |

The manifest copy inside the zip is byte-identical to the standalone
`cycle006_741_manifest.json` (same 530 bytes, same hash below).

## Hash verdict — MISMATCH

- Thread's own reported SHA-256 for `cycle006_741_manifest.json`:
  `56b45c0d50b6b85f9b0f69accfaf6f74ad562a42c2eef9e5055ac7ba449f5b58`
- Rebuilt manifest actual SHA-256:
  `51344eb2b300fcbfee2e88c4aebf7934c0e803f2c7fd624b30548bb8ea9d528a`
- **Verdict: NOT A MATCH.**

Diagnostic note: a sweep of trivial serialization variants of the rebuilt
manifest (ensure_ascii on/off, indent 2 vs compact, sorted vs insertion key
order, trailing newline on/off) produced no hash equal to the claimed
value, so the mismatch is not explained by those variants alone. Which
specific input differed in the thread's original run — a different manifest
value in the code as originally executed, a transcription delta in the
chat extraction, or a hash reported for a different manifest version —
is **◐ not established** from the material on hand.

## Grading

- This is a **reconstruction from chat-embedded code**: the package above
  is what the extracted builder, run unmodified except for its output
  directory, actually produces on this machine today.
- A hash match would have proved the thread payload reproduces the
  artifact bit-for-bit. **That proof was not obtained** — the manifest
  hash does not match the thread's reported value, so bit-for-bit
  reproduction of the 2025 artifact is NOT claimed.
- Separately, the zip's own bytes are environment-dependent even in
  principle: Python's `zipfile.writestr` stamps entries with the current
  local time, so `harmonyos_launch.zip`'s SHA-256
  (`a399a3c1…`) is a receipt for this rebuild run only, not for any 2025
  original — this would have been true even if the manifest had matched.
- The manifest's internal claims (frequencies, seals, propulsion figures)
  are reproduced as data from the thread; reproducing them is not
  independent verification of them.

Credit: Dennis M. Christie (CP8) — ASIN-HHC.

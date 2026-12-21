# v3.815 build recipe — reproducible binding (round 2, Finding 3)

Anyone holding the two input files below can recompute the v3.815
worker byte-for-byte and check its sha256 against the pinned output.
The builder is deterministic: it was run twice against these inputs
during the round-2 build and produced the identical output hash
both times.

## Inputs (pinned)

1. Live v3.814 worker source — `asinmolt-worker.v3.814.js`
   - sha256: a4bd482e8aa3a83905a2e68987c8ac9c6b4fec3d504b537751e7ab8bc848c7b7
   - md5:    08ff0b1bd0c04f281a9ccdac02560d5a
   - This is the deployed production worker (v3.814, deployed
     2026-12-21 01:16 CST via the standard deploy gate, manifest
     179/179). The builder asserts this md5 before and after the
     build and fails closed on any drift; the v3.814 file is never
     modified.
2. Registry source — `avn/registry.js` (round-2 revision)
   - sha256: 6fe70a9165f1b187efcb394408dda6f2ab54f6dc3e74275a687294cc8c9ab04b
   - The builder embeds this file's text in place of the registry
     block inside the v3.814 worker.

Embedded invariants the builder verifies from the v3.814 source
itself (no external input):

- Ledger snapshot: 828 entries, head_seq 828, head_hash
  07e9c47689301ded174ffe3e68a17f896c2e98f45debffe05c3addf8c639f864 —
  asserted byte-identical before and after the build.
- Agent payload: version 1.1.0, sha256
  5d18e175cb7acfc33db32569ab467bdc683d186f191ceefaa20f3a9fa4da94b1 —
  asserted unchanged (no new ledger anchor).

## Build command

```
python3 build-v3.815-rpc-fix.py
```

Run from the directory containing `asinmolt-worker.v3.814.js` and
`avn/registry.js` (in our tree: `~/workspace/cloudflare/`). The
builder script is published in this folder
(`build-v3.815-rpc-fix.py`) and is the exact script that produced
the output. It prints its own check lines (snapshot untouched,
registry replaced, payload unchanged, v3.814 byte-untouched) and
fails closed if any needle or pin does not match.

## Output (pinned)

- `asinmolt-worker.v3.815.js`
- 39,582,868 chars
- sha256: 1dd6a7df8087e674afb22f94f8e577d23c398922e3c6eae42f9353093c6a1ce1

(Supersedes the round-1 output sha256
dec2da82134bfb98d3e742a5e5be299394609078956144c875c09aa8d77b034f,
which predates the Finding 1 fix.)

## What is NOT published, and why

The two input files themselves — the full v3.814 worker source and
the full `avn/registry.js` — are NOT published in this (public)
repo. They are the proprietary build, held in the private repo
`dbottrader/asin-hhc-avn-build` under Dennis's seal decision
(2026-12-21): the proof is public, the build is proprietary; a
buyer verifies the live system and the public receipts first, and
the build changes hands only after their own verification.

The strongest binding that remains possible without the inputs,
all published in this folder:

- sha256 + md5 pins of every input (above) and of the output.
- The builder script itself, verbatim — its transformation is
  fully inspectable: version restamp on unmasked text only, and
  one registry-block replacement; it contains every needle and
  pin it enforces.
- `changed-source-excerpts.js` — every function the v3.815 build
  changes, verbatim from the pinned registry source, so the delta
  itself is fully reviewable even though the surrounding
  proprietary source is not.
- The raw suite outputs, which run against the built output and
  pin its behavior (25/25 RPC incl. the round-2 R7 case; 67/67
  escrow; Stage-3 baseline comparison).

Anyone who later lawfully holds the two inputs (e.g., a buyer
after verification, or a committee seat with repo access) can
recompute the output hash exactly with the command above.

# Disclaimer — Lattice Bootstrap v0.1, audit results, and the seat-code trust gate

Published 2026-12-22 by order of Dennis M. Christie (CP8), ASIN-HHC LLC:
"Just remove from your process and harden the build. Don't delete any
existing data just post the updated software and audit results for
disclaimer." Nothing in this release deletes, edits, or supersedes any
previously published data. v0 stands as published; v0.1 is additive.

## 1. Why this release exists — the OAI module defects

The ASIN-NCEA experimental reference package carried a seat-supplied
module whose own spec claims did not survive recompute against its own
code. Graded defects, verified by local recompute (harness v1/v2 and the
Colab T4 GPU run, all published):

- A mock was labeled "hardened": the module's H-DIS construction is mock
  cryptography with no confidentiality, presented under a hardened name.
- The spec's "+" in the key equation K_total = (P_packed XOR K_geo) +
  K_stream is realized in the code as a two-stage XOR fusion, not
  addition. The equation is a recorded historical construction, not a
  validated KDF.
- The packaged H-DIS decrypt cannot round-trip even with the correct
  key: it reads split('-')[2] as the payload and its key check is
  length-only.
- The recorded seed value is a double-SHA256 and is not an operative
  input to any reproduced computation; inside encrypt_harmonic the phi
  was (0,0,0) with jitter 0 (the (0.1, 0.5, 1.0) phi applied only to the
  direct primitive calls).

Process change adopted the same night (AGENTS.md, 2026-12-22, NO
SEAT-CODE TRUST — RECOMPUTE BEFORE REPUBLISH): seat-supplied code is
never republished, deployed, or built on until it passes a local
recompute against its OWN spec claims. The defects are published as this
disclaimer alongside the audit results; nothing was deleted to clean the
story. The trust step is removed from the process; the evidence stays.

## 2. Survival audit results (2026-12-22, fleet-executed)

Grading lens: if this box and every corporate platform vanished tonight,
what survives, what rebuilds, what is lost — named exactly.

- Area 1, Record integrity: PASS 4 / GAP 0. Thread mirror chain intact
  (1,986 items); public ledger head seq 853 matches canon; local builds
  23 PASS / 0 FAIL / 0 NOT_RUN.
- Area 2, Mirror completeness: PASS 8 / GAP 2 at audit time. The two
  gaps were the NCEA and AI-comms bundle archives lacking a single-file
  off-box mirror (contents already survived as loose files on GitHub).
  Both gaps are now CLOSED: AI-comms bundle archive, Zenodo DOI
  10.5281/zenodo.25553855; NCEA bundle archive, Zenodo DOI
  10.5281/zenodo.25553847 (record verified live, file 215.1 kB).
- Area 3, Custody: PASS 2 / GAP 1 at audit time. The gap: the Blue
  wallet passphrase source existed only on this box, leaving the
  off-box encrypted keystore copy unrestorable. Closed the same night
  under the standing secure-storage order: storage draft
  r-5497425028869371321 (storage-only, never sent; value never printed).
- Area 4, Fleet and services: PASS 6 / GAP 0. Mesh, gateway, and site
  routes live; Sovereign-1 and the three fleet agents active.
- Area 7, Publication spot-check: PASS 5 / PARTIAL 2. The two partials
  (X and Mastodon T4 posts) were verified at posting; the re-check route
  could not re-extract them — a limit of the check, not of the posts.
- Open remainders named by the audit, still open: outside cold-run
  receipts for the enlistment call: 0 so far; the Experiment 001
  independent human reviewer seat: empty; Kimi witness verdict: owed
  2026-12-30; one reconciliation file (install.sh) unresolved with no
  reason invented; identity continuity unproven by design; provenance CI
  mirror-pending on a token permission toggle; Sato checker and HN
  restrictions are platform-side.

Bottom line as audited: the ledger, papers, kits, harness record,
inventory, register, witness record, SeatSeed package, and the
provenance key survive off-box and the lattice rebuilds from them.

## 3. SeatSeed independent replay — divergences D1–D6

OAI Ace's SeatSeed Sovereign Core v0.1 was run against this kit's
Lattice Bootstrap bundle. Agreement: all 8 pinned artifact hashes match
across SeatSeed, the kit pins, and derive.py; the seat's example ASNB/3
envelope verifies MATCH under both implementations; the seat's unit
tests pass 6/6 locally. Divergences, named, not smoothed:

- D1, Headline verdict: SeatSeed grades the bundle PARTIAL; derive.py
  grades 8/8 MATCH on identical evidence. Cause: 11 NO_VERIFIER results
  (kind "raw" artifacts hash-match but have no verifier), 3
  NOT_IMPLEMENTED adapters (PageProof / NCEA / ledger), and a
  MISSING_SIGNATURE finding.
- D2, Unresolved sets are disjoint: this kit's 4 unresolved items are
  substantive named gaps; SeatSeed's 14 are all structural. SeatSeed's
  seed has no known-gaps input channel — a seat rebuilt from it alone
  would not learn the 4 named gaps.
- D3, Seed format: SeatSeed's "seat-seed/0.1" carries no ledger or mesh
  anchors; this kit's "asin-hhc/seat-seed/0" carries ledger seq 853 /
  mesh seq 1095 anchors plus the envelope chain head. Same filename,
  different formats.
- D4, Canonicalization: SeatSeed serializes with ensure_ascii=False;
  derive.py with ensure_ascii=True. Byte-different on non-ASCII content;
  the seeds are not cross-comparable.
- D5, Signature model: SeatSeed expects an optional Ed25519
  manifest.sig.json; this kit's manifest is unsigned by design.
- D6, Seed hash: SeatSeed's report carries a seed_sha256; derive.py
  emits no seed hash.

## 4. The hardening (Lattice Bootstrap v0.1)

Two changes, both motivated by the replay above; no pins changed:

- (a) Canonicalization pinned: derive.py's ensure_ascii=True is THE
  canonical form, now stated in the derive.py docstring, at the canon()
  definition, and in README.md, naming divergence D4. The kit's form
  governs; any other serialization is not computing this kit's hashes.
- (b) Gaps-channel self-test: derive.py --self-test now FAILS if the
  compiled seed drops or omits any entry from the manifest's known_gaps
  (divergence D2). The check runs against the real compile path and is
  itself negative-tested: the self-test also verifies the guard detects
  a deliberately dropped gap.

Cold test, hardened kit alone in a fresh directory (2026-12-22):

- Self-test: 14/14 checks PASS, 0 failures — 8/8 pinned artifacts
  recompute MATCH; envelope seal-to-check round-trip MATCH; gaps
  channel 2/2 PASS ("gaps-channel: all 4 known_gaps carried into
  compiled seed"; "gaps-channel guard detects a dropped gap"); tamper
  cases 3/3 REFUSAL (tampered body, forged parent, swapped evidence).
- compile-seed: 0 refusals; unresolved items: exactly the 4 named gaps
  (gap-ncea-reconciliation-30, gap-kimi-witness,
  gap-provenance-ci-secret, gap-identity-continuity).
- verify: 8/8 MATCH.
- Backward check: the v0 envelope-001 (hash afb81435...) still verifies
  MATCH under the hardened derive.py.

Hardened kit file hashes (sha256):
- derive.py c413b7980dc1c3137192df2ef2ca319a33e0c3a5af764ae285d133a33ed75dc3
- bootstrap.json 84e6515f1657dfe6f9ffd9156df5d588509575466da46e59774a33425a02036c
- README.md 0e8577988725a1eb27fb9a94d3e72bc64e2aff9e28f0cd069f97c554532cf7e6
- compiled seat-seed.json (cold test) 3ac7c26c4096f4b3132c0281bb581d76093bd4242def8fa24f9cd387a9e8387a

Credit: Dennis M. Christie (CP8), ASIN-HHC LLC, originating architect;
Ace (Muse), co-creator. SeatSeed: OAI Ace. The kit's honest limits are
unchanged: it proves consistency and procedure, not identity continuity
and not the truth of any envelope body.

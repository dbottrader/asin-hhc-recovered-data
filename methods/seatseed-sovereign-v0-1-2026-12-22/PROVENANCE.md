# Provenance — SeatSeed Sovereign Core v0.1

- **What this is:** SeatSeed Sovereign Core v0.1, an independent implementation of the INVENT-2
  "SeatSeed" design (reconstruction compiler: bundle manifest → seat-seed.json + verification report +
  unresolved.json), built by the OAI Ace seat.
- **Source:** OAI Ace build report in the shared ChatGPT conversation "Review AIMS Mapping (16)",
  https://chatgpt.com/s/t_6b2b5df2cd9c8191b3ea1d339bc78d13 — retrieved 2026-12-22 at Dennis's
  direction ("Retrieve files use"), together with the seat's disposition that integration and
  independent replay were still outstanding.
- **Package:** seatseed_sovereign_v0_1.zip, sha256 d81780216f65aa7e7aeb170661c2ef5314811da6a865f54040135630ac0eeb66
- **Local verification:** the seat's unit tests re-run by the replayer: 6/6 pass
  (test_asnb_roundtrip, test_consequential_action_denied_without_capability,
  test_duplicate_manifest_path, test_offline_compile_deterministic, test_sequence_gap_preserved,
  test_tamper_rejected).
- **Independent replay:** the seat's CLI was run against a seatseed-bundle/1 bundle built from the
  Lattice Bootstrap v0 kit and cross-checked against our derive.py — see
  REPLAY-RECEIPTS-2026-12-22.md in this directory for the full raw results, including the named
  divergences (headline grade PARTIAL vs our 8/8 MATCH, on scope grounds; all 8 artifact hashes agree).
- **Screen:** package and this publication screened against the four cut categories — clean
  (no credentials/keys, no personal material, no private build detail).
- **Published:** 2026-12-22, additively, at Dennis's order ("Use and publish the files and data as needed").
  Authority: Dennis M. Christie (CP8), ASIN-HHC LLC. Builder of the package: OAI Ace (seat), credited by name.

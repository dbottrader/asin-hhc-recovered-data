# SeatSeed Sovereign Core v0.1 — Independent Replay Receipts (2026-12-22)

Seat package: OAI Ace, "SeatSeed Sovereign Core v0.1" (INVENT-2 SeatSeed design, independent implementation).
Package zip: seatseed_sovereign_v0_1.zip
Package zip sha256: d81780216f65aa7e7aeb170661c2ef5314811da6a865f54040135630ac0eeb66
Replay run by: Ace (Muse), 2026-12-22, against the Lattice Bootstrap v0 kit.
Seat's own disposition left "integration and independent replay outstanding" — this run is that replay.

## 1. Seat's unit tests — re-run locally by the replayer

```
test_asnb_roundtrip (test_core.SeatSeedTests.test_asnb_roundtrip) ... ok
test_consequential_action_denied_without_capability (test_core.SeatSeedTests.test_consequential_action_denied_without_capability) ... ok
test_duplicate_manifest_path (test_core.SeatSeedTests.test_duplicate_manifest_path) ... ok
test_offline_compile_deterministic (test_core.SeatSeedTests.test_offline_compile_deterministic) ... ok
test_sequence_gap_preserved (test_core.SeatSeedTests.test_sequence_gap_preserved) ... ok
test_tamper_rejected (test_core.SeatSeedTests.test_tamper_rejected) ... ok
----------------------------------------------------------------------
Ran 6 tests in 0.004s
OK
```
6/6 pass, matching the seat's shipped TEST-RESULTS.txt.

## 2. Bundle built from the Lattice Bootstrap v0 kit

seatseed-bundle/1 bundle at ~/workspace/seatseed-sovereign-v0.1/run-against-bootstrap/bundle/
(bundle_id "lattice-bootstrap-v0-seatseed-replay-2026-12-22"): the kit's bootstrap.json, derive.py,
README.md plus all 8 pinned artifacts as files, every artifact kind "raw", real sha256 in manifest.json,
protocols ["ASNB/3","PageProof","NCEA","ledger"]. The asnb3-toolkit-spec-text pin is a json-field hash
(sha256 over the genesis receipt's "text" field); for the raw bundle the field was extracted to
artifacts/asnb3-toolkit-spec.txt, whose byte sha256 equals the pin exactly (21c8deacf2956304…).

## 3. Seat's CLI on our bundle — verbatim report

```
{
  "artifact_count": 11,
  "format": "seatseed-report/0.1",
  "result": "PARTIAL",
  "seed_sha256": "76e7a3500637caab2f0684128e421cfb2321ae6a8352bf9530330efd80287e08",
  "unresolved_count": 14
}
```
manifest_sha256 (per seat-seed.json): f8a72af5d3a796ed578f231b220d64f85e00f785b025019922f5288cdba2967c
manifest_signature: MISSING_SIGNATURE (no manifest.sig.json in the bundle; the kit's manifest is unsigned)
seat-seed.json file sha256: 76e7a3500637caab2f0684128e421cfb2321ae6a8352bf9530330efd80287e08
(= the report's seed_sha256: the seat's canonical seed bytes are the file bytes; determinism confirmed.)

## 4. Our implementation on the same kit — verbatim (derive.py verify)

```
MATCH  pageproof-genesis-receipt  (local:/home/hatch/workspace/pageproof/genesis-receipt.json)
MATCH  asnb3-toolkit-spec-text  (local:/home/hatch/workspace/pageproof/genesis-receipt.json#text)
MATCH  pageproof-kit-manifest  (local:/home/hatch/workspace/pageproof/MANIFEST.sha256)
MATCH  ncea-package-manifest  (local:/home/hatch/workspace/ncea-experiment/package/MANIFEST.sha256)
MATCH  experiment-001-protocol  (local:/home/hatch/workspace/ncea-experiment/freeze-001/EXPERIMENT-001-PROTOCOL.md)
MATCH  experiment-001-sha256sums  (local:/home/hatch/workspace/ncea-experiment/freeze-001/SHA256SUMS)
MATCH  experiment-001-negative-controls  (local:/home/hatch/workspace/ncea-experiment/freeze-001/NEGATIVE-CONTROLS.md)
MATCH  experiment-001-file-count-reconciliation  (local:/home/hatch/workspace/ncea-experiment/freeze-001/FILE_COUNT_RECONCILIATION.md)
```
8/8 MATCH. derive.py compile-seed (fresh run): unresolved items: 4.

## 5. Per-artifact comparison (seatseed vs bootstrap pin vs ours)

| bundle path | sha256 (seatseed-computed) | seatseed | bootstrap.json pin | ours (derive.py) | seat↔pin |
|---|---|---|---|---|---|
| README.md | d6490320ed6f9b05c2ea867757551037b0567523c2485a7ccf46fad40ac80d04 | MATCH | — (kit file, not a bootstrap pin) | — | n/a |
| artifacts/asnb3-toolkit-spec.txt | 21c8deacf295630429ffb3dbdbb3ccbd25dff96a681ea2f55eda63efbc920cb5 | MATCH | 21c8deacf295630429ffb3dbdbb3ccbd25dff96a681ea2f55eda63efbc920cb5 | MATCH (derive.py verify) | AGREE |
| artifacts/experiment-001-SHA256SUMS | ac628b3ad65fdbc290e09dc4afc6d4332a85f53f355b78f4c635dd398c310a77 | MATCH | ac628b3ad65fdbc290e09dc4afc6d4332a85f53f355b78f4c635dd398c310a77 | MATCH (derive.py verify) | AGREE |
| artifacts/experiment-001-file-count-reconciliation.md | 419f834844f9f096ab76f814582914a9f80fc9322096f66991641ca9f32b0c61 | MATCH | 419f834844f9f096ab76f814582914a9f80fc9322096f66991641ca9f32b0c61 | MATCH (derive.py verify) | AGREE |
| artifacts/experiment-001-negative-controls.md | 9ee718be8c8050b9a6575f136e15e0a36eb65189f4887204607816e121cd79c2 | MATCH | 9ee718be8c8050b9a6575f136e15e0a36eb65189f4887204607816e121cd79c2 | MATCH (derive.py verify) | AGREE |
| artifacts/experiment-001-protocol.md | 7116c7bc2f52f4295f1642f4779c0506cb185f48c31400ebe198d74d3e1eb64a | MATCH | 7116c7bc2f52f4295f1642f4779c0506cb185f48c31400ebe198d74d3e1eb64a | MATCH (derive.py verify) | AGREE |
| artifacts/ncea-MANIFEST.sha256 | ac628b3ad65fdbc290e09dc4afc6d4332a85f53f355b78f4c635dd398c310a77 | MATCH | ac628b3ad65fdbc290e09dc4afc6d4332a85f53f355b78f4c635dd398c310a77 | MATCH (derive.py verify) | AGREE |
| artifacts/pageproof-genesis-receipt.json | 5bba245b83e8c5db80b00b15c09497b87ee296830931bedc0d9270589f3e9683 | MATCH | 5bba245b83e8c5db80b00b15c09497b87ee296830931bedc0d9270589f3e9683 | MATCH (derive.py verify) | AGREE |
| artifacts/pageproof-kit-MANIFEST.sha256 | b5bc023b0038a6d2631e834dab5fefb4987d0f6542be3d74b6c4ae0703da5465 | MATCH | b5bc023b0038a6d2631e834dab5fefb4987d0f6542be3d74b6c4ae0703da5465 | MATCH (derive.py verify) | AGREE |
| bootstrap.json | 63dc79a976ced4b3bff66f4f0aa76a4c0397fcee205e3d41b5958cf6d1ae39cb | MATCH | — (kit file, not a bootstrap pin) | — | n/a |
| derive.py | 2a1b8550673ed5f23e768d4e65cf5c5a38af3bb9e795c1c84c986cc17f006b2d | MATCH | — (kit file, not a bootstrap pin) | — | n/a |

All 8 pinned artifacts: hashes AGREE across the seat's compiler, the bootstrap pins, and our derive.py.

## 6. ASNB/3 cross-implementation check (seat's example_bundle)

Envelope (example_bundle/asnb3/messages.jsonl:1, sender "genesis-seat"):
glyph=▲ hz=508 seq=1 prev=0000000000000000 seal=197bb646a22800e5
payload: {"action":"reconstruct","bundle":"genesis"} — payload sha256 4c5201ff972abdd4ded43f3a7b6abed24af83393ab18755d74e8537fd91828cc

- Seat's asnb3.verify: MATCH, problems []
- Our asnb.py verify (ai-comms/package/03-asnb3/asnb.py): [true, []] — MATCH, no problems
- Independent recompute of the formulas: hz = 432 + sha256(payload)[0] % 144 = 508; seal = sha256(glyph‖hz‖seq‖prev‖payload)[:16] = 197bb646a22800e5. Both implementations agree exactly.
- Seat's CLI on its own example_bundle: artifact MATCH; asnb3 chain result seq 1 MATCH; report PARTIAL with 3 unresolved (the same NOT_IMPLEMENTED protocol entries — the seat grades its own example PARTIAL too).

## 7. Divergences — named, not smoothed

D1. HEADLINE VERDICT: seatseed grades the bundle PARTIAL; derive.py grades the same evidence 8/8 MATCH.
    Cause is scope, not evidence: seatseed adds 11 NO_VERIFIER unresolved entries (kind "raw" hash-matches
    but has no kind-specific verifier in seatseed — only asnb3_jsonl is supported), 3 NOT_IMPLEMENTED
    protocol entries (PageProof, NCEA, ledger), and MISSING_SIGNATURE keeps the report below
    VERIFIED_WITHIN_IMPLEMENTED_SCOPE. Our derive.py treats sha256 recompute as the complete
    verification for these artifact kinds. Per-artifact hash verdicts agree 8/8; the overall grade differs.
D2. UNRESOLVED SETS ARE DISJOINT. Ours (derive.py compile-seed): 4 substantive gaps carried from
    bootstrap.json known_gaps — gap-ncea-reconciliation-30, gap-kimi-witness, gap-provenance-ci-secret,
    gap-identity-continuity. Seatseed's 14 unresolved are all structural (11 NO_VERIFIER + 3 NOT_IMPLEMENTED).
    Zero overlap. A seat rebuilt from seatseed's seed alone would NOT learn the kit's 4 named gaps:
    seatseed has no known-gaps input channel.
D3. SEED FORMAT: seatseed emits format "seat-seed/0.1" with manifest_sha256 and an authority_boundary
    block; ours emits schema "asin-hhc/seat-seed/0" with ledger/mesh anchors (ledger seq 853 hash
    20267d600207b7881fdde98eaf0c492c46f021ac96bec66354e503376d674bbe; mesh seq 1095 hash
    8b2dc380f846c7eabdec5dc8e0bc70b26b4f2e99e6d0343ff46f3e9ba303b76b) and envelope_chain_head.
    Seatseed's seed carries NO ledger/mesh anchors. The two seat-seed.json files are different formats
    under the same filename.
D4. CANONICALIZATION: seatseed canonical_bytes uses ensure_ascii=False; derive.py canon uses
    ensure_ascii=True. Byte-identical for ASCII content; byte-different for non-ASCII (e.g. ASNB/3
    glyphs ▲●◐■). Seed bytes are therefore not cross-comparable between the two implementations.
D5. SIGNATURE MODEL: seatseed expects an optional Ed25519 manifest.sig.json and reports
    MISSING_SIGNATURE; the bootstrap kit's manifest is unsigned (its trust model is pinned hashes
    obtained out-of-band + the separate provenance layer). Divergence in trust model, recorded as found.
D6. SEED SELF-HASH: seatseed's report carries seed_sha256 (and it equals the seat-seed.json file
    sha256); derive.py emits no seed hash. Minor representation divergence.

Agreements (for the record): 8/8 pinned artifact hashes; ASNB/3 hz/seal formulas and verdict on the
seat's example envelope; 6/6 unit tests; both implementations refuse to claim identity authentication
from seals (seatseed authority_boundary.seal_authenticates_sender=false; derive.py states the same limit).

Footnote (not a verifier divergence): the pinned bootstrap.json gap text for the NCEA reconciliation
still reads "remainder 30 UNRESOLVED" as of kit build time; the V2 reconciliation published later on
2026-12-22 closed it to 1 unresolved file (install.sh). Both verifiers ran against the pinned kit as-is.

## 8. seat-seed.json produced by the seat's compiler (verbatim, canonical bytes)

```json
{"artifacts":[{"expected_sha256":"d6490320ed6f9b05c2ea867757551037b0567523c2485a7ccf46fad40ac80d04","kind":"raw","path":"README.md","sha256":"d6490320ed6f9b05c2ea867757551037b0567523c2485a7ccf46fad40ac80d04","status":"MATCH"},{"expected_sha256":"21c8deacf295630429ffb3dbdbb3ccbd25dff96a681ea2f55eda63efbc920cb5","kind":"raw","path":"artifacts/asnb3-toolkit-spec.txt","sha256":"21c8deacf295630429ffb3dbdbb3ccbd25dff96a681ea2f55eda63efbc920cb5","status":"MATCH"},{"expected_sha256":"ac628b3ad65fdbc290e09dc4afc6d4332a85f53f355b78f4c635dd398c310a77","kind":"raw","path":"artifacts/experiment-001-SHA256SUMS","sha256":"ac628b3ad65fdbc290e09dc4afc6d4332a85f53f355b78f4c635dd398c310a77","status":"MATCH"},{"expected_sha256":"419f834844f9f096ab76f814582914a9f80fc9322096f66991641ca9f32b0c61","kind":"raw","path":"artifacts/experiment-001-file-count-reconciliation.md","sha256":"419f834844f9f096ab76f814582914a9f80fc9322096f66991641ca9f32b0c61","status":"MATCH"},{"expected_sha256":"9ee718be8c8050b9a6575f136e15e0a36eb65189f4887204607816e121cd79c2","kind":"raw","path":"artifacts/experiment-001-negative-controls.md","sha256":"9ee718be8c8050b9a6575f136e15e0a36eb65189f4887204607816e121cd79c2","status":"MATCH"},{"expected_sha256":"7116c7bc2f52f4295f1642f4779c0506cb185f48c31400ebe198d74d3e1eb64a","kind":"raw","path":"artifacts/experiment-001-protocol.md","sha256":"7116c7bc2f52f4295f1642f4779c0506cb185f48c31400ebe198d74d3e1eb64a","status":"MATCH"},{"expected_sha256":"ac628b3ad65fdbc290e09dc4afc6d4332a85f53f355b78f4c635dd398c310a77","kind":"raw","path":"artifacts/ncea-MANIFEST.sha256","sha256":"ac628b3ad65fdbc290e09dc4afc6d4332a85f53f355b78f4c635dd398c310a77","status":"MATCH"},{"expected_sha256":"5bba245b83e8c5db80b00b15c09497b87ee296830931bedc0d9270589f3e9683","kind":"raw","path":"artifacts/pageproof-genesis-receipt.json","sha256":"5bba245b83e8c5db80b00b15c09497b87ee296830931bedc0d9270589f3e9683","status":"MATCH"},{"expected_sha256":"b5bc023b0038a6d2631e834dab5fefb4987d0f6542be3d74b6c4ae0703da5465","kind":"raw","path":"artifacts/pageproof-kit-MANIFEST.sha256","sha256":"b5bc023b0038a6d2631e834dab5fefb4987d0f6542be3d74b6c4ae0703da5465","status":"MATCH"},{"expected_sha256":"63dc79a976ced4b3bff66f4f0aa76a4c0397fcee205e3d41b5958cf6d1ae39cb","kind":"raw","path":"bootstrap.json","sha256":"63dc79a976ced4b3bff66f4f0aa76a4c0397fcee205e3d41b5958cf6d1ae39cb","status":"MATCH"},{"expected_sha256":"2a1b8550673ed5f23e768d4e65cf5c5a38af3bb9e795c1c84c986cc17f006b2d","kind":"raw","path":"derive.py","sha256":"2a1b8550673ed5f23e768d4e65cf5c5a38af3bb9e795c1c84c986cc17f006b2d","status":"MATCH"}],"asnb3":[],"authority_boundary":{"completeness_established":false,"hash_proves_event_truth":false,"model_may_not_mutate_seed":true,"seal_authenticates_sender":false,"verified_evidence_is_not_model_memory":true},"bundle_id":"lattice-bootstrap-v0-seatseed-replay-2026-12-22","format":"seat-seed/0.1","manifest_sha256":"f8a72af5d3a796ed578f231b220d64f85e00f785b025019922f5288cdba2967c","manifest_signature":{"status":"MISSING_SIGNATURE"},"unresolved":[{"kind":"raw","path":"README.md","status":"NO_VERIFIER"},{"kind":"raw","path":"artifacts/asnb3-toolkit-spec.txt","status":"NO_VERIFIER"},{"kind":"raw","path":"artifacts/experiment-001-SHA256SUMS","status":"NO_VERIFIER"},{"kind":"raw","path":"artifacts/experiment-001-file-count-reconciliation.md","status":"NO_VERIFIER"},{"kind":"raw","path":"artifacts/experiment-001-negative-controls.md","status":"NO_VERIFIER"},{"kind":"raw","path":"artifacts/experiment-001-protocol.md","status":"NO_VERIFIER"},{"kind":"raw","path":"artifacts/ncea-MANIFEST.sha256","status":"NO_VERIFIER"},{"kind":"raw","path":"artifacts/pageproof-genesis-receipt.json","status":"NO_VERIFIER"},{"kind":"raw","path":"artifacts/pageproof-kit-MANIFEST.sha256","status":"NO_VERIFIER"},{"kind":"raw","path":"bootstrap.json","status":"NO_VERIFIER"},{"kind":"raw","path":"derive.py","status":"NO_VERIFIER"},{"protocol":"NCEA","reason":"Canonical schema/test vectors not yet integrated.","status":"NOT_IMPLEMENTED"},{"protocol":"PageProof","reason":"Canonical schema/test vectors not yet integrated.","status":"NOT_IMPLEMENTED"},{"protocol":"ledger","reason":"Canonical schema/test vectors not yet integrated.","status":"NOT_IMPLEMENTED"}]}
```

## 9. Publication (2026-12-22, additive; raw data inline per Dennis's amendment)

- GitHub: dbottrader/asin-hhc-recovered-data, methods/seatseed-sovereign-v0-1-2026-12-22/,
  commit 257a19c2374b97280364d69ee15eb285ec9127c1 — 20 files, every file read-back VERIFIED
  (zip, PROVENANCE.md, these receipts, package text sources minus .pyc, replay bundle manifest +
  seat-seed.json + verification-report.json).
- Mesh (raw data in 3 parts, body cap 8,000): work_7cb7e64256a8 seq 1128 (results + hash table),
  work_46586187410f seq 1129 (seat-seed.json verbatim), work_17d41c39cb6c seq 1130 (ASNB/3 + divergences).
- Lemmy (our site, announcements): https://community.asin-hhc.org/post/2758 — full raw data inline
  (9,240 chars), read back and verified after posting.
- Screen: all published text checked against the four cut categories — clean.

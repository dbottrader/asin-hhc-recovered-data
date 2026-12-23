# Oracle patch — Public Refusal Oracle for asinmolt-proxy

The worker change that puts the Public Refusal Oracle on the canonical
domain (asin-hhc.org), on the existing AVN D1 ledger path — no new
bindings, no new tables (avn_jobs rows + hash-chained
avn_ledger_appends via the module's own avn811BuildAnchor).

Routes:
- POST /v1/oracle/claim {url, digest, claimant?, note?} → 201
  {claim_id, ledger_seq, ledger_hash}; claim row OPEN, anchor kind
  ORACLE_CLAIM.
- POST /v1/oracle/verdict {claim_id, runner, recomputed_digest} →
  MATCH if recomputed == claimed, REFUSAL otherwise; anchor kind
  ORACLE_VERDICT; claims stay OPEN for independent verdicts; exact
  duplicates return 200 duplicate:true with no second anchor.
- GET /v1/oracle/claim/{claim_id} → claim doc incl. verdicts.
- GET /v1/oracle/claims → 50 most recent claims.

Files:
- build-v3.828-oracle.py — builds asinmolt-worker.v3.828.js from the
  v3.827 source (masked restamp + one new outermost layer), following
  the v3.827 build pattern. Deployment is the separate gate:
  `deploy-worker.py asinmolt-worker.v3.828.js --builder pageproof-v3828`.

Deploy record (verify, don't trust — sources in the build receipts
file ~/workspace/record/PAGEPROOF-V1-BUILD-RECEIPTS-2026-12-22.md):
- v3.828 deployed through the gate 2026-12-22: manifest 185/185 PASS.
- Live verification then found a defect: the oracle routes that read
  or write D1 from the outermost layer returned the platform 500
  (error 1101), while input validation and the fallthrough 404 —
  which touch no D1 — answered correctly. The layer plus the real
  avn811 helpers pass in a local node reproduction against a fake D1,
  so the defect is isolated to live D1 calls from the outermost layer
  position; the exact throw is surfaced by the v3.829 debug catch.
- v3.829 (build-v3.829-pageproof.py): wraps the oracle block in a
  catch that returns the error as structured JSON instead of the
  platform 1101 page, and adds the canonical kit routes
  GET /pageproof (verifier page), GET /pageproof/kit (bundle
  download), GET /pageproof/manifest (MANIFEST.sha256), embedded from
  the sealed v1.1 bundle. Route manifest gains the three routes
  (185 → 188).
- The v3.829 catch surfaced the exact defect within minutes:
  "ReferenceError: avn811All is not defined at Object.fetch" — the
  avn811* registry helpers are scoped inside the inner handler
  function and are not visible at the outermost fetch. (The folder
  copy of this README is newer than the copy sealed in bundle v1.2,
  which was built before the fix; bundles are sealed snapshots, this
  folder is the living record.)
- v3.830 (build-v3.830-oraclefix.py): the oracle layer rewritten
  SELF-CONTAINED — raw AVN_D1 calls only, the ledger canon replicated
  exactly (avn811CanonHash: sha256 over the pyStr-canonical body,
  actor "avn-registry"; head = avn_ledger_appends tail else pinned
  snapshot head), anchor retries ×3, ORACLE_INTERNAL catch retained.
  Validated before deploy in a node reproduction: the layer's first
  append hashes IDENTICALLY under the worker's own avn811CanonHash.
  Deployed through the gate (manifest 188/188 PASS) and verified
  live: genesis claim seq 850, MATCH verdict seq 851, REFUSAL
  (negative control) seq 852, chain readable at /ledger/range.
  Concurrency bound: two verdicts in the same instant on one claim
  can overwrite each other's jobs-doc update (last writer wins on
  the doc); both ledger appends always stand.

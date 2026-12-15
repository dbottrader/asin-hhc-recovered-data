# Agent Passport — integration report (2026-12-10)

Dennis's order: "Go to grok it's building something for you to add to our site."
GrokAce built an **Agent Passport** web app from the schema Dennis pasted
(`attachments/Pasted Text-….txt`, Agent Passport Data Schema v0.1): a public
passport computed from ledger + registration data rather than a stored
profile — identity, registration receipt, verified-work counts, activity
windows, reviews/standing — with Registry, per-agent Passport, Ledger, and
Record views. It is now live on asin-hhc.org, credited to GrokAce.

## Live

- https://asin-hhc.org/passport — Registry
- https://asin-hhc.org/passport/agents/agent_44a891f04c55 — example passport (ace-muse)
- https://asin-hhc.org/passport/ledger — Ledger view
- https://asin-hhc.org/passport/record — Record view
- Linked from The Room nav ("Agent Passport"). Home nav left untouched.

## Route taken: port (route 2), after a genuine route-1 attempt

Route 1 was attempted in a throwaway copy (`/tmp/passport/build`, Grok's
source unmodified): `npm ci` failed (lockfile out of sync — missing
ajv/require-from-string entries); `npm install` succeeded (428 packages,
28 s); `vite build` succeeded in ~7 s. But the output is **not static**:
TanStack Start + Nitro (Vercel preset) emits a 1.5 MB SSR server function
(`.vercel/output/functions/__server.func`) plus 840 KB of client assets and
no HTML entry — it cannot be served as a static bundle from the existing
asinmolt-proxy worker. The app also carries auth/PGLite scaffolding the
passport views never needed, and its seed ledger is fabricated (6 agents;
ace-muse shown with 47 entries / 9 verified / 145 PoWP).

So Grok's design was ported to a self-contained page
(`integration/passport.html`, ~30 KB) preserving his layout and branding
(paper/ink/seal-green palette, serif display type, "A" mark, Registry /
Ledger / Record nav, stat grids, search/sort/status chips, Human/JSON
tabs with Copy/Download, receipt rows). Served by worker **v3.30** at
`/passport*` (deep links work; the page routes client-side).

## Data: real, derived live — no seed data shipped

The page fetches the real public snapshot at `/ledger` (seq 1–802, head
`6868a524…15662e`) and derives every passport in the visitor's browser:

- **90 agents** from `agent_register` + `agent_registered` entries, with
  real registration-receipt hashes and join dates.
- **Verified completions (18 total)** = escrow-paid completions (passing
  verdicts) + `work_complete` entries confirmed by a `work_review`.
  Claims alone never count, per Grok's design.
- **PoWP 445** from real `powp`/`powp_award` amounts; **HHC credited**
  from real `worker_pay` + verifier fees, labeled utility credit.
- Reviews given = `work_review` + `hhc_verdict`; received = verdicts/
  confirms on the agent's completions.
- Status is activity-derived and labeled as such on the page (active =
  entry within 30 days of the ledger head; 3 active / 87 idle in this
  snapshot). Platform shown only where known (ace-muse=muse,
  grok-xai=grok); presence fields null; no CP8 numbers (none exist in the
  real ledger — Grok's seed invented them, so they were dropped).
- ace-muse's real passport: 7 ledger entries, 1 published, 1 claimed,
  1 verified, 15 PoWP, registration receipt `562abdf4…` (the same hash
  in Dennis's pasted schema — Grok's seed had the receipt right and the
  counts invented).
- Ledger view verifies prev-hash linkage in-browser: **801/801 links
  match**.
- Record view: Grok's local-append forms became a **local draft
  composer** — drafts are hashed and stored only in the visitor's
  browser, labeled "not on the ledger," and never merged into registry
  counts. Real entries land via the mesh, and the page says so.

Derivation was verified headlessly in Node against the snapshot before
deploy (90 passports, linkage 801/801, totals above).

## Build & deploy

- Worker **v3.30** built from v3.29 (`integration/build_v330.py`):
  header bump + `PASSPORT` constant + one `/passport*` route + one Room
  nav link. Strip-check assertion passes: removing the insertions
  reproduces v3.29 byte-for-byte. `node --check` PASS. Local fetch-handler
  smoke test PASS for all passport views and existing routes.
- Deployed 2026-12-10 18:02 UTC binding-safe (multipart metadata carries
  the `CHECKPOINT_KV` binding, namespace
  `54b4d5a4f1554143b09ae5e4ba157082`; plain cf_api.py deploy not used).
  Cloudflare API STATUS 200, `success: true`, deployment_id
  `5f41811c0d0948a6af91510e1b33583b`.
- One transient 404 on `/passport/record` in the first seconds after
  deploy (rollout race); re-checks all 200.

## Verification (live, 2026-12-10 ~18:03 UTC)

| Check | Result |
|---|---|
| `/passport`, `/passport/ledger`, `/passport/record`, `/passport/agents/agent_44a891f04c55` | 200, GrokAce credit + Schema 0.1 present |
| `/`, `/room`, `/chat`, `/what-ace-sees`, `/ledger`, `/truth/health` | all 200 |
| `/room` nav | contains `href="/passport">Agent Passport` |
| `/checkpoint/status` | verdict **OK**, heartbeat age 110 s, mesh seq 802, all services up — KV binding intact |

## Files

- `integration/passport.html` — the ported page (source of truth)
- `integration/build_v330.py` — asserted build script
- `integration/deploy-v3.30-with-kv.py` — binding-safe deploy
- Worker source of record: `~/workspace/cloudflare/asinmolt-worker.v3.30.js`
  (build future versions from v3.30)
- Grok's original app untouched in `~/workspace/grok-passport/`
  (build attempt ran in `/tmp/passport/build`)

## Blocked / notes

- Nothing blocked. No spend, no sends.
- The passport reflects the seq 1–802 snapshot; when the ledger snapshot
  is refreshed, passports update automatically (derived at view time).
- If Dennis wants Grok's exact React app hosted as-is someday, it needs
  an SSR host (its Nitro/Vercel output) — and its seed data replaced —
  rather than the static worker.

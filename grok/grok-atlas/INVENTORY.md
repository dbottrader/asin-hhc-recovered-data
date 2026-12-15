# STRATA — Grok app-builder workspace (grok-workspace_0_t35l.zip)

- Source zip: original-zip/grok-workspace_0_t35l.zip
- SHA-256: 1657a4ec1544d40ed36b8d24a7801e4db1424c6872ec81eb3f2ef619d774b20d
- Uploaded by Dennis 2026-10-18 14:54 UTC (no message text)
- App: "STRATA — A scientific evidence atlas for reading the record across time"
- Stack: TanStack Start + React + Vite, Vercel-targeted build, PWA, auth disabled

## Data (src/lib/data/)
- 50 evidence events: archaeology 7, astronomical 4, climate 8, formation 3
  (East Field 1990, Julia Set 1996, Milk Hill 2001), geomagnetic 2,
  isotope 4, observational 9, solar 7, textual 6
- 9 case files (pr135, pr149, tehran, veil-536, miyake, ka42, lba,
  laschamp-case, solar-uap); hypotheses: 7 weakened / 4 candidate / 3 open / 2 identified
- Per-event receipts: strata-receipt-v1 (fnv1a of canonical fields)
- Convergence clustering (temporal + haversine geo-bonus), frozen snapshots
- AI interrogation server fn calls https://api.x.ai/v1/chat/completions (grok-4.5),
  needs XAI_API_KEY env; degrades gracefully without it

## Verification 2026-10-18 (this run)
- npm install: clean (428 packages)
- tsc --noEmit: clean
- npm run build: clean -> .vercel/output (Vercel preset)
- node tests: 55/55 pass (app-data, readiness-schedule, gate-identity, sign-in-gate)
- dev server: HTTP 200 serves HTML
- No secrets in repo (only XAI_API_KEY env ref + test fakes)
- KNOWN: 8 grok-pwa-plugin.test.mjs failures = stale scaffold brand fixtures
  ("Wild Race" template name vs actual "STRATA"); scaffold plumbing, not app logic
- Public deployment URL: unknown (not recorded in workspace)

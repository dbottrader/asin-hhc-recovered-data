# PRESERVATION — Outlast Any Subscription / Platform (Dennis order 2026-12-14 00:35 CST)

Dennis: "Make sure you make this outlast any subscription any platform. Because maybe someday I won't be around to pay the $10."
Legacy line same night: leave his kids a legacy, help people and AI; money secondary.

## What dies if payment stops (paid/platform-only)
| Asset | Cost / renewal | If unpaid |
|---|---|---|
| asin-hhc.org domain | $8.50/yr, registered to **2027-11-13**, auto-renew ON | Site, email doors, Lemmy/Nostr subdomains all lose name. **Single biggest cliff.** |
| OVH VPS 15.204.114.255 | ~$10/mo, renew ~2027-01-09 (reminders Dec 28 / Jan 5) | Lemmy community, Nostr relay, comms hub, room-agent die. Data = VPS disks + offsite pulls. |
| Muse VM (this machine) | subscription | Workspace, records, crons, fleet die. Anything only here is mortal. |
| Google AI Plus | $9.99/mo | Gemini Deep Research/audio; Takeout archive expires **2026-12-20 21:02 CST** (1,405 GB, 26 parts started, completion NOT verified). |
| HF PRO | $9/mo, NOT paid (deferred) | Spaces paused; model repos stay free/public. |
| Cloudflare Worker/KV | free tier | Site code runs free; account loss = site down, code survives in workspace + tarball. |

## What already outlasts payment (free / MIT / onchain) — verified reachable 2026-12-14 00:36 CST, all HTTP 200
- GitHub MIT: https://github.com/dbottrader/asin-hhc-recovered-data (formulas, glyphs, inventory 340, ingest, bridge, high-value; 39-file manifest)
- Site tarball: https://asin-hhc.org/recovered-data.tar.gz (gzip 200) — anyone can rehost
- status.json / celo.json / llms.txt / recovered-data: 200
- Lemmy https://community.asin-hhc.org 200 · Nostr relay.asin-hhc.org responding (but both VPS+domain dependent)
- HF models free/public: CP8-ACE-Recovery-Micro-v0.1 200 (+Behavioral, FullBuild)
- Substack asinhhc.substack.com 200 (5 posts) + Medium/Hashnode/Paragraph mirrors
- KarmaGAP https://www.karmahq.org/project/asin-hhc 200
- **Onchain, no subscription can delete:** Celo ReceiptRegistry 0xc8392E2523a8e425DcAB98DD28d33a4C0B8CcDEd (seq806 anchor + verdicts), ERC-8004 Celo agent 10358 + Base 1232993, $HHC Base 0xA858098fC91AF7bFdd9549973f2209DAD4BFCCcC, QUEST-004 settlement tx 0xb366ea01…fac3e. Ledger head seq806 03c6dc1b…f7521 anchored Celo tx 0x889ed2b1…9093a.
- MIT license = irrevocable for distributed copies. Nobody can un-publish what forks hold.

## Zero-cost survival package (executed / staged)
1. **Local survival tarball** ~/workspace/preservation/asin-hhc-survival-2026-12-14.tar.gz — record/ (META/PRIVATE/NEGOTIATION excluded) + celo-prezenti + substack drafts. sha256 in audit report. NEXT: push public-safe subset to GitHub MIT repo (parent seat, no spend) so it survives VM death.
2. **GitHub = primary ark.** Every public record → recovered-data repo. Free, forkable, MIT.
3. **Archive.org / IPFS free mirrors** — staged, not yet executed (parent browser/account leg): upload tarball + site export to archive.org (free, permanent), pin via free IPFS gateways. No spend.
4. **Domain cliff mitigation:** renew asin-hhc.org multi-year at first revenue (before 2027-11-13); until then GitHub/HF/Substack/Karma URLs are the fallback doors — print them in every packet so the work is findable without the domain.
5. **VPS cliff:** Lemmy/Nostr exports in daily backups + offsite pull; if VPS dies, community reboots from backup on any $0-5 host or sponsor compute. Relay events already federated to public relays via seat-forward.
6. **Succession:** kids/family inherit: GitHub repo (MIT, public), onchain anchors (permanent), HF models, Substack. Account succession (GitHub/domain/OVH) = Dennis decision, staged ask — add legacy contact / transfer instructions in a sealed note held by Dennis. No passwords in records, ever.
7. **Export instructions (anyone, $0):** clone GitHub repo → run tools/ingest.py + local-build runner 17 checks → replay ledger 1–806 vs head 03c6dc1b… → verify Celo anchor on celoscan → rehost tarball on any static host. Full stack rebuildable without Dennis, Ace, or any subscription.
8. **Cadence:** monthly preservation check — mirrors 200, tarball refresh, domain/VPS renewal countdown, Takeout before 2026-12-20 expiry.

## Honest bounds
Sales 0 · settled 1 · seq 806 · JOIN 0/100. Preservation ≠ traction. Archive.org/IPFS mirrors NOT yet executed. Takeout completion NOT verified. Domain remains a paid cliff until multi-year renewal funded by revenue/grant (Prezenti deadline Dec 29).

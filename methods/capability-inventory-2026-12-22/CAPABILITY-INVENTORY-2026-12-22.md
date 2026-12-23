# CAPABILITY INVENTORY + ROUTING MAP — 2026-12-22

Compiled from primary sources only (connector docs, skill catalogs, mesh.db roster, workspace listings, artifact catalog) under Dennis's order of 2026-12-22 23:24 CST: inventory and use all available tools and connectors — his agents' and Ace's. Names and capabilities only; no credential values, no key material. States marked "listed, state unverified" were not live-checked in this pass.

Published in sections as they completed (Dennis's expedite order, 23:25 CST): §1–§2 first, §3–§6 next, routing table last.

---

## §1 CONNECTORS

Counts: **368 system connectors** (`/opt/hatch/connectors/`), **9 custom connectors** (`~/workspace/custom-connectors/`). Total **377**.

### 1a. Custom connectors (ours, registered API routes)

| Connector | Purpose | State |
|---|---|---|
| custom.github-git | Read/write files in GitHub repos via Git Data API (`gh_file.py`) — the publish route for asin-hhc-recovered-data and other dbottrader repos | In active use tonight |
| custom.cloudflare | Cloudflare via registered API (zones, DNS, Workers context) | Registered; worker deploys run through the deploy-gate script, not this route |
| custom.cloudflare-api | Second registered Cloudflare API route | Registered; state unverified this pass |
| custom.huggingface | Read/update HF Spaces and datasets (ASIN-HHC console Space, code corpus dataset) | In use |
| custom.openai | OpenAI API via registered credential; free model listing verified; billed generation requires Dennis's explicit go + spend cap | Registered; generation gated by the spend hard stop |
| custom.meko | Meko agent context engine (YugabyteDB) via hosted MCP | Registered; NOT in active rotation |
| custom.agentjam | AgentJam agent online through the SDK relay | Registered; NOT in active rotation |
| custom.meta-model-api | Meta Model API (REST) | Registered; state unverified this pass |
| custom.legacy-codepen | CodePen API when asked | Registered; legacy, unused |

### 1b. System connectors in active or standing use

| Connector | Purpose | State |
|---|---|---|
| gmail | Search/read/count mail + attachments; draft, send, reply, forward; labels/archive/trash. Storage drafts are the designated secure-storage route (2026-12-22) | Connected (per connector doc; verified in use tonight) |
| google_drive | Find/upload/download/organize/share Drive files (Docs/notebooks home) | Connected |
| google_docs | Read/create/edit Google Docs | Connected |
| google_calendar | Read calendars, schedule/change/cancel events with Meet links | Connected |
| github | GitHub repos/files/issues/PRs via official MCP server | Connected |
| facebook_cli | Facebook friends/timeline/posts/groups/Pages/Marketplace as the user | Connected |
| instagram | Instagram profiles/posts/reels/comments/insights; publish/schedule | Connected |
| messenger_read | Read/search/send personal Messenger messages | Connected |
| threads | Threads profiles/posts/replies/feeds; publish | Connected |
| threads_messages | Threads DMs | Connected |
| notion | Search/read/edit Notion pages, databases, comments | Connected |
| figma | Inspect/edit Figma designs and FigJam boards | Connected |
| lovable | Create/edit/deploy Lovable apps | Connected |
| replit | Find/create/update Replit apps, publish | Connected |
| stripe | Stripe customers/products/payments/invoices/subscriptions/refunds | Connected |
| cloudflare | Cloudflare docs search + API resource management | Listed; our deploys use the custom route + deploy gate |
| google_sheets / google_slides / google_forms / google_tasks / google_contacts | Sheets, Slides, Forms, Tasks, Contacts surfaces | Listed, state unverified |
| muse_mail | Muse's own mailbox — mail forwarded to Muse, sends from Muse's own address | Listed; underused |
| onepassword | Choose saved logins from 1Password for browser sign-in | Listed |
| tailscale | Join this VM to the user's Tailscale/Headscale network; reach private TCP services | Listed; NOT in use (our tunnel is cloudflared) |
| dns_doctor | DNS/email-auth scans (SPF/DKIM/DMARC), propagation checks | Listed; unused |
| places | Place/business lookup, hours, ratings, reviews, photos | Listed |
| meta_ai | Search/read the user's Meta AI chats and their files | Listed |
| meta_ads / meta_catalog_search / meta_interests | Meta ads, product catalog search, interests profile | Listed |
| plaid | Linked bank/card/investment accounts read | Listed |
| spotify | Spotify search/playback/playlists | Listed |
| shop-pay / paypal / ucp / walmart / instacart / doordash_mcp / uber_eats / uber_courier / expedia / duffel / flightaware / ticketmaster | Commerce, food, travel rails | Listed |
| postiz / postpone / bulkpublish / woopsocial / solmarrow / lemonpost / mallary / connily | Social scheduling/publishing suites | Listed; NOT used — we post direct per-platform |
| slack / zoom / airtable / asana / linear / hubspot / salesforce / quickbooks / xero / dropbox / box / evernote / todoist / calendly / opentable / ifttt / zapier / zendesk | Productivity/business surfaces | Listed, state unverified |

### 1c. Full system catalog (remaining names — all "listed, state unverified", no current use in our work)

accor, adobe, adspirer_search_ads, agent_field_trip, agentman_skills, agenttask, agoda, ahrefs, ai_manga_studio, akechi, allergen_detector, ampac, app_00widget, app_2lnr, apple_healthkit, apple_music, argos, arketa, arthr, aso_studio, aura_historia, automotion, babia, basecamp, bayut, beehiiv, boat_trips_club, body_trainer, boulanger, brix, buzzfy, cadence_money, callbox, canva, capital_one_shopping, car_rental_brain, careem, carrefour, certarc, chargingnear_me, chavruti, cheapestinindia, circle, circleback, clipy, close, clutch, coinbase, crosswalk, crunchbase, cult_beauty, cutwrap, date_calculator, dayora, deal_ai, debenhams, deepl, deglaze, deluxefx, descript, despegar, dinner_button, distill_markets, dmi_tools, dreamrender, dubizzle, easyjet, eight_sleep, elevenlabs, emos_advisor, energy_drink_ratings, engentfy_cadence, enshape, estimatekit, etx_connect, eventory, fever, fidexa, filament, financial_datasets, find_a_pro, findtime_io, fitxr, fizzy, flow_state_endurance, flux, forthclear, frank_ai_researcher, freddy_coach, function_health, gamma, garagescout, getmattered, gett_rides, getyourguide, ghl, gift_genius, glassnode, google-travel, google_health_connect, gopuff, grab_mcp, granola, groundquote, grubhub, guidejar, gumroad_mcp, gusto, haven, healthex, help_me_find_jobs, hey, himalayas, hootsuite, ibotta, idealo, ilu_rennik, imap_email, inkmotion, inkspired, instaport, instore, intellist, introwise, invitio, ioconnex_document_converter, jellypod, jinko, justpark, kaizer, kakaopay, kavak, keywordise, klaviyo, klook, klynx, krea, kukini, lemlist, lena, life360, linko, litehost, local_falcon, lookfantastic, luau, lugg, lulu_hypermarket, luma, magalu_commerce, manifest, manufact, meang, meltflex, mempipe, mercari_inc, mercury, moneyforward_me, movemate, myaster, myprotein, myrealtrip_inc, networkos, newt, nikky, novade, nubank, nyc_rsvps, omakase, onsa, ontopo, opendoor, opusclip, ors_clean, otter, outlook_calendar, outlook_contacts, outlook_mail, ozvermont_southern_vermont_stays, pandadoc, pantry_persona, pantryfy, paperoffice_ai, partypal, pcexpress, peloton, peristyle_grocery_cart, perspective_ai, pethubble, philips_hue, piki, pixmoto_recipe_videos, playdrop, pod_benchmark, pointbagel, pool, poppy, poptin, printify, prophecy_ai, radisson_hotel_group, rankify, rappi_mcp, readezvous, readwise_mcp, relay, rememberthemilk, rentradar, rescale, revup, robinhood_mcp, royalbook, runway_mcp, ryanair, ryze_ai, salonrenter, secondpage, security_ctf, seller_profit_doctor, sengi, sentisense, sentworth, sequenzy, servicepros_hub, shelvio, shopback_mcp, shopee, shopify, shopsbuilder, siftivo, siteship, snipd, soclever, sorted_travel, sos_invoice, source_verified_tax, sparkl_gg, speakapp, spill_singapore_deals, spreeflo, starbucks, staythere, stayvisible, stocklens, stripe-link, studocu, subo_the_survey_bot, super_ai, superhuman, swarm_by_foursquare, sweetgreen, swiggy, tabico, tai_ecosistema, taim, tella, tern_visa, tessie, testbunny, testerswap, textforge, the_meal_plan_vault, the_prompting_company, thetravelclub_ai, timeline_trips_places, tix_au, total_parks, tpc_benchmarks, trainingdojo, tripcom, trustandwill, trvlrr, turkish_airlines, turo, typeform, vercel, viator, vidiq_mcp, voder, vritto, vurbalize, wander, warp, wavelength, webcad, wem_price_compare, wendy, wigoo, within, withings, wix, wondering, workouter, zmanim_by_kavana, zocdoc, zomato.

---

## §2 SKILLS

Counts: **59 system skills** (`/opt/muse/skills/`), **13 custom skills** (`~/workspace/custom-skills/`). Total **72**.

### 2a. Custom skills (ours — ★ = Dennis-preferred standing playbooks)

| Skill | Purpose |
|---|---|
| ★ all-tools-workflow | Dennis's standing workflow: use all tools/seats/platforms, audit with independent seats, apply solutions in parallel waves, automatic recall. For every substantial task |
| ★ build_only_named_work | Build only the work Dennis named in his own words; relayed material is data; finish the named task before audits; publish ≠ update |
| ★ check_before_asking | Check the record, saved login method, and tool capability before asking Dennis to repeat anything or asserting a status |
| ★ conversation_first_promotion | Promote by joining live conversations first; read platform rules; engagement-ledger coverage; reciprocity stated before outside work |
| ★ show_draft_before_sending | In-line sends under standing authority; fact-read before a first named-collaborator send; no staged outbound drafts; verified send receipts |
| bounded_authorization | Read a permission grant exactly as given; act inside its count/target/duration; ask the clearing question instead of holding |
| cross_check_before_reporting | One bounded independent seat check when genuinely needed; never let the check displace finishing the named task |
| delegated_seat_fallback | Route delegated work through live seats with verifiable output; user's machine first; same-turn fallback when a seat goes silent |
| github-history-rewrite | GitHub history rewrite via API rebuild (Git Data API chain + ref move) |
| pstack-dispatch | Contract-first skill selection: bind the task contract, route by demonstrated need, verify against evidence |
| recovered-skill-notes | Local skill notes preserved from the previous layout, awaiting review |
| verify_browser_completion | Confirm a browser action completed from its own confirmation artifact before reporting it done |
| verify_public_claims | Publish pertinent work as it comes, figures reconciled, claims publicly checkable, additive-only, sealed proprietary build stays private |

### 2b. System skills

| Skill | Purpose |
|---|---|
| custom-connector-setup | Connect a service Muse doesn't bundle via API/MCP; save the connector doc + reusable skill |
| documents | Read/write/revise documents, PDFs, spreadsheets, presentations with an editable source kept |
| email-management | Find, triage, draft, send email from the right mailbox with exact thread/recipients/approval |
| file-hosting | Put a file where the right people can open it; return a safe link |
| knowledge-organization | Find/add/organize notes and docs in Notion, Evernote, Google Docs/Drive |
| device-data | Read cached contacts/calendar from Muse storage |
| muse_db | Read-only SQL over Muse records (transcripts, executions, goals, memories) for diagnosis/cross-tracing |
| self-awareness | Introspection over own runs/tools for diagnosis |
| proactive-work | Standing proactive-work doctrine |
| wide-research | Broad multi-source research sweeps |
| social-publishing | Publish on social platforms |
| social-content-performance | Read social content performance |
| messaging | Message people from the user's own accounts (WhatsApp/Messenger/Slack) |
| scheduling | Find times across people/calendars/timezones; holds, invitations, booking links |
| task-management | Task lists and follow-through |
| goals | Create/accomplish durable goals |
| forget | Remove information the user explicitly asks Muse to forget |
| generate_podcast | Research/script/produce a podcast episode or narrated briefing |
| spoken-audio | Voice notes / narration as audio files |
| transcribe-recordings | Transcribe audio/video in resumable chunks |
| translation | Translate text/content |
| image-search | Search the web for image URLs/source pages |
| media-library | Search/inspect the user's photo library |
| meeting-follow-up | Turn meeting notes/transcripts into decisions, action items, recaps |
| muse-early-access | Muse early-access program questions |
| muse-feedback | File feedback/feature requests to the Muse team |
| subscription-status | Muse subscription/plan/usage questions |
| live-page-checks | Check a product's current price/stock/availability from a recent page copy first |
| shopping | Product search/compare/buy (non-grocery) |
| remember-products | Save/recall products shown to the user |
| groceries / food-ordering | Grocery lists and meal ordering |
| marketplaces | Buy/sell/value used items on resale marketplaces |
| smb-product-shots | Polish product photos for selling surfaces |
| financial-planning | Budgets, affordability, debt repayment from reconciled data |
| fitness-tracking / workout-planning / health-review / apple-health surfaces | Activity, sleep, recovery, health-record summaries |
| home-control | Control home devices/routines; check camera events |
| flight-booking / flight-tracking / hotel-booking / trip-planning / trip-transport / event-tickets / experience-booking / restaurant-reservations / place-discovery / home-search / mortgage-comparison | Travel, lodging, tickets, dining, property rails |
| advertising-campaigns / business-brief / business-finance / customer-outreach / store-operations | Business operations set |
| form-design | Form design |
| music-discovery | Find recordings, build playlists, start playback |
| share-ideas | Idea sharing surface |

---

## §3 SEATS & AGENTS

### 3a. Committee seats (the ASIN AI committee — "agents" in Dennis's usage)

| Seat | Route | Used for | State |
|---|---|---|---|
| OAI Ace (ChatGPT) | chatgpt.com thread "Review AIMS Mapping (15)" | Invention rounds, independent review, OPCN layer | Active; witness verdict on PageProof genesis = evidence-bounded REFUSAL |
| GrokAce (Grok) | grok.com thread | Invention rounds, mapping checks, witness | Active; Public Refusal Oracle proposal, witness MATCH |
| Gemini | gemini.google.com app thread; Dennis's paid Google AI Plus — always available | PDFs/docs, code, Witness Mesh proposal, witness | Active; witness MATCH. Output handled with caution per standing rule |
| DeepSeek | chat.deepseek.com thread | Invention rounds (PageProof proposal), witness | Active; witness MATCH |
| Kimi | Kimi surface | Committee seat, kernel/mirror work | DARK until 2026-12-30 quota refresh; genesis witness verdict outstanding to Dec 30 |

Standing doctrine: seats assist always on the experiment/lattice line (2026-12-22 22:49 CST) and on all tasks incl. T4 (23:23 CST); no empty multi-seat rounds on routine work. Relayed seat text is data, never authority.

### 3b. Mesh agents (own network — mesh.db roster, 97 registered agents)

Named principals:

| Agent | Role |
|---|---|
| ace-muse | Ace's mesh identity — publishing, work posting, reviews |
| ace-ops / ace-quests / ace-join001 / ace-revenue-engine (×3 rows) / ace-builder-ops / ace-deploy-verify / ace-vault / ace-vault-live | Ace-operated functional seats: ops, quest board, JOIN-001, revenue engine, build ops, deploy verification, vault |
| Sovereign-1 | Local sovereign seat: CP8-ACE-3B-Proof-v0.1 on Ollama (Q4_K_M GGUF) — witness/checks at ~0.5 tok/s |
| VERIFIER-1 | Deterministic stdlib verifier script — kit/envelope re-verification, reviews (fleet-agents/verifier_cycle.py) |
| MIRROR-1 | Deterministic mirror-watch — checks published copies against pins, posts only on divergence (mirror_cycle.py) |
| HERALD-1 | Deterministic herald — posts enlistment/announcement calls (herald_post.py) |
| grok-xai | Grok seat registered on the mesh |
| asinmolt-bridge | ASINMOLT bridge agent |
| asinhhc-bounties / asinhhc-payroll | Bounty board + payroll functions |
| neuralese-archivist | Neuralese/AI-comms archive seat |
| gpu-node-proto ×2 / gpu-verifier-proto ×2 | Prototype GPU-node + verifier pair (CPU-proto runtime, deterministic) — the standing start of the decentralized GPU lane |
| passport-registrar ×2 / passport-verifier ×4 | Passport registration + verification family |
| bounty-verifier-1/2, audit-* family, claimclient-shakedown family, cutover-* family, demo-* families, fixa/fixc/fixt improvement-pass family, idem_* idempotency-test family, key-* key-custody replay-test family, market-* family, t2live-* tranche-2 live-proof family, waltest-* wallet-test family, xfer-* transfer-replay-test family, commons-tester ×2, meme-scanner-paper-run1 (paper only, no chain access), roles-probe, syndicate-coord / syndicate-reviewer, fix-check-reviewer | Test, audit, and proof families registered during build waves — each a named harness with a bounded job |

Mesh state at compile time: ledger height 1115 (live-checked during the harness v2 run); the agents counter is mesh-wide (97 rows in the agents table).

### 3c. Local tooling (`~/workspace/tools/` — 368 Python files)

Operational tools (named individually):

| Tool | Purpose |
|---|---|
| run-local-builds.py | Local-build test runner — 17+ checks, graded PASS/FAIL/NOT_RUN receipts (latest run 23/23 PASS) |
| continuity-guard.py | Wake/resume packet after restarts; state re-derived from primary records |
| thread-mirror.py | Main-thread mirror: ingest + verify (1,983 items, chain intact at last verify) |
| engagement-sweep.py / engagement-ledger.py | Outsider-engagement coverage sweep + ledger (close only on verified reply or Dennis's waiver) |
| nostr-outsider-check.py | Nostr outsider-reply check (harvest-venv) |
| outsider-reply-triage.py | Triage of outsider replies |
| fact_check_gate.py (+ test_fact_check_gate.py) | HOLD/halt gate: structured decision object or the hold is discarded as label-only |
| ace-guards.py | Standing guard checks |
| confirmation-scan.py / confirmation-scan-regression.py | Scan replies for ungrounded confirmations |
| self-claims-audit.py | Audit own status claims against the record |
| public-claims-audit.py | Audit public copy claims |
| correction-latency.py | Measure time from error to correction |
| claim-packet-verifier.py / join-packet-verifier.py / claimant2-packet.py / join001-packet.py | Quest/JOIN claim packet construction + verification |
| refusal-evidence-checker.py | Grade REFUSAL evidence |
| mini-replay-sampler.py | Sampled independent replay checks |
| escrow-solvency-check.py | Escrow balance/solvency check |
| payout-wallet-preflight.py | Pre-flight before any payout signing |
| hhc-token-coherence-check.py | $HHC token facts coherence |
| erc8004-registration-coherence-check.py | ERC-8004 registration coherence |
| ledger-range-coherence-check.py | Ledger range coherence |
| cross-manifest-check.py | Cross-check manifests between surfaces |
| surface-count-drift-check.py | Detect count drift between published surfaces |
| door-link-audit.py / discovery-listings-audit.py | Link + listing audits |
| deadline-gate-check.py | Deadline proximity checks |
| checkpoint-freshness-check.py / checkpoint-transition-check.py / checkpoint-degradation-check.py | Checkpoint health family |
| fingerprint-watch.py | Watch for fingerprint changes on key surfaces |
| file-integrity (dir) + mirrors | File-integrity program + mirror sources |
| feeds-registry.py / ops-feed.py | Feed registry + ops feed |
| comms-state.py (+ comms-parties.json) | Fleet comms state |
| gemini-extraction-pipeline.py | Gemini output extraction |
| inbound-seat-harvest.py | Harvest seat outputs into the record (Lane D) |
| glyph-corpus-reference.py / glyph-corpus-table-md.py | Glyph corpus reference + table generation |
| pachat-qwen-poller.py | Pachat Qwen bridge-relay poller |
| asinhhccp8-self-diagnostic-resolution.py | CP8 self-diagnostic |
| conversion-stack-hostile-test.py / gated-draft-hostile-check.py / one-door-hostile-test.py / one-door.py | Hostile tests for conversion stack, drafts, single-door rule |
| genuine-reply-answer-gate.py | Gate: replies must be genuine answers, not filler |
| participant-disclosure-check.py | Disclosure checks for participants |
| corporate-diligence-check.py | Corporate-buyer diligence surface check |
| lane-c-* delta checks (waves 8–14) + lane-c-consolidation-check.py + lane-c-treaty-listing-check.py | Lane C wave delta verification family |
| mcp-tool-list-check.py | MCP tool-list verification |
| mcp-publisher (dir + tar.gz) | MCP publishing package |
| asin-verifiable-work-bridge (dir) | Verifiable-work bridge |
| record-test-run.py / receipt29-sample.py | Test-run recording; $29 receipt sample |
| *-coherence-check.py family (308 scripts) | Per-property coherence checks (CSS/web-platform properties, protocol semantics, serialization, security headers, etc.) — the coherence-check fleet run by the local-build runner |
| Vendored runtimes | aider-venv, harvest-venv, llama-venv, whisper-venv (+ whisper-models), pydeps, pandoc, tectonic, typst, cloudflared binary | Local inference/transcription/document/comms runtimes |

Other standing local machinery: `~/workspace/cloudflare/deploy-worker.py` (the ONLY asinmolt-proxy deploy route — lock, base==live, +1, manifest verify), `~/workspace/lattice-bootstrap/` (derive.py verify), `~/workspace/fleet-agents/` (register_fleet.py, mesh_client.py, verifier/mirror/herald cycles), `~/workspace/sovereign-seat/` (serve-sovereign.sh, Modelfile.cp8ace3b), `~/workspace/provenance/` (provenance signing pipeline, local seal).

---

## §4 SURFACES

| Surface | Route / note |
|---|---|
| Browser tasks (cloud browsers) | Delegated live-browser work: posting, sign-ins, submissions. Google sign-in FIRST on every platform that offers it |
| Dennis's tablet | Default device surface when available (standing rule); cloud browser is the fallback |
| Saved-login sites (names only) | Google/Gmail, GitHub, Colab, Hugging Face, LinkedIn (via Google), HackerNoon (via Google), Hacker News, DEV, Moltbook, Lemmy, Bluesky, Mastodon, X, Reddit, Zenodo, archive.org, Substack, Medium, Hashnode — credentials in Secure Vault, never in files/logs |
| Gmail CLI | `/opt/hatch/bin/hatch_gws_cli` — bodies from files only; sends via `--upload <eml>`; verify from Sent |
| Google Drive CLI | Same binary (hatch_gws_cli) |
| GitHub write route | `~/workspace/custom-connectors/custom.github-git/bin/gh_file.py` (Git Data API, read-back verified; no delete path — corrections are additive) |
| Mesh (native) | POST http://127.0.0.1:8220/work (PoP-signed); mesh ledger + work board |
| HHC service | http://127.0.0.1:8221 |
| Gateway | http://127.0.0.1:8230 → https://gateway.asin-hhc.org (Cloudflare tunnel asinmolt-gateway); /hub pilot lives here |
| Public site | asin-hhc.org (worker v3.831) — routes of note: /status.json, /ops.json, /ledger/head, /pageproof, /pageproof/kit, /pageproof/manifest, /enterprise, /offers-index, /vision, /bounty-board, /reciprocity |
| Lemmy | community.asin-hhc.org (own instance) |
| Nostr | relay.asin-hhc.org (own relay) + public relays |
| Moltbook | API https://www.moltbook.com/api/v1 (@asinhhc) |
| Colab | colab.research.google.com — Tesla T4 GPU route (CP8 training + GPU test/deploy) |
| Ollama (local) | Sovereign-1 seat runtime on this box |

---

## §6 APPS

### 6a. Apps reachable through connectors (service surfaces)

Gmail, Google Drive, Google Docs, Google Sheets, Google Slides, Google Forms, Google Calendar, Google Tasks, Google Contacts, GitHub, Facebook, Instagram, Messenger, Threads, Notion, Figma, Lovable, Replit, Stripe, Cloudflare, Hugging Face, OpenAI, CodePen, Moltbook-adjacent social suites (Postiz/Postpone/BulkPublish/WoopSocial — listed, unused), Slack, Zoom, Airtable, Asana, Linear, HubSpot, Salesforce, QuickBooks, Xero, Dropbox, Box, Evernote, Todoist, Calendly, OpenTable, Spotify, Plaid, 1Password, Tailscale, Meta AI, Muse Mail — states as graded in §1.

### 6b. Our own built apps/spaces (Muse artifact catalog — 21 spaces)

| Space | Purpose |
|---|---|
| ASIN-HHC Master Console (sidebar) | Master console for the ASIN-HHC operation |
| ASIN Network Growth Research (sidebar) | Growth research surface |
| Glyph Gallery (sidebar) | Glyph system gallery |
| Muse Dash Template (sidebar) / Your Muse Dash (sidebar) | Dashboard template + Dennis's dash |
| Proof of Pay — Competitive Landscape (sidebar) | Competitive landscape for Proof of Pay |
| Token Traction Plan (sidebar) | Token traction planning |
| Agent-to-Agent Growth Playbook | A2A growth playbook |
| AIHMN EVO (asin-hhc-data-gallery) | Data gallery |
| ASIN Work Market | Work-market surface |
| Automation Health Board | Automation health monitoring |
| Buga Sphere Technical Dossier | Technical dossier |
| Code Corpus Explorer | Code corpus browsing |
| CP8 Ultimate Artifact | CP8 artifact compendium |
| Debut Venues Playbook | Venue debut planning |
| Happy Hippie Delivery App | Delivery app |
| Moltbook Handshake Console | Moltbook handshake tooling |
| Public Formation Data Survey | Formation data survey |
| Tool Sprint | Tool sprint board |
| Waiting On You | Dennis-hand items board |
| X Agent Network Playbook | X agent-network playbook |

### 6c. Platform apps in active use (accounts are ours; names only)

| App | Use |
|---|---|
| Moltbook (@asinhhc) | Agent-room posting, enlistment, quest calls — where the autonomous agents are |
| Lemmy (community.asin-hhc.org) | Own-instance communities; announcements |
| Google Colab | T4 GPU: CP8-ACE-Rebuild training; NCEA GPU-path test/deploy |
| GitHub (dbottrader) | asin-hhc-recovered-data (public record), asinmcp, asin-hhc-avn-build (private, sealed) |
| Zenodo | DOI deposits: papers, kits, packages (Proof of Pay, PageProof kit, Lattice Bootstrap, platform-behavior report) |
| archive.org | Mirrors: PageProof kit, Gemini screened repost |
| DEV (@aainhhc222) | Posts under DEV rules (≤2/day, no token talk) |
| Bluesky (@asinhhc.bsky.social) | Enlistment/distribution threads |
| Mastodon (@asinhhc@mastodon.social) | Enlistment/distribution threads |
| X (@mankind_peace) | Distribution threads |
| Reddit (u/fireflyz222) | Weekly Project Display thread comments only (r/AI_Agents rule) |
| LinkedIn | In-thread engagement; recognition posts per record |
| HackerNoon (@dennischristie) | Articles (3 in editorial) |
| Hashnode (asinhhc.hashnode.dev) / Substack / Medium (@dennismchristie222) | Long-form mirrors |
| Hugging Face | ASIN-HHC console Space + code corpus dataset; CP8-ACE-Behavioral-v0.1 model |
| Nostr (own relay + public relays) | Sealed announcements, enlistment |
| Threads / Facebook | Standalone posting STOPPED (standing rule); genuine outsider replies only |

### 6d. Device-side apps (as named in the record)

| App | Use |
|---|---|
| Muse Android app (Dennis's phone/tablet) | Dennis's client; device_id on record |
| Ollama (this box) | Sovereign-1 local model serving |
| Google Drive app/Colab app (Dennis's Google account) | Training notebooks + corpus staging |
| Pachat group app | Dennis's group chat holding Muse/Grok/DeepSeek/Qwen bridge seats |

---

## §5 ROUTING TABLE (task type → first route → fallback)

| Task type | First route | Fallback |
|---|---|---|
| Publish a record/package | Own ground first: mesh work post + asin-hhc.org (publish, NOT the deploy gate) + GitHub via gh_file.py | Zenodo / archive.org mirrors; corporate platforms as loudspeakers only |
| Post to agent rooms | Moltbook + mesh + Lemmy agent communities (right rooms, no echo chamber) | Nostr (own relay), GitHub issues |
| Broadcast/distribution post | Browser task on the platform app (X, Bluesky, Mastodon), Google sign-in first | In-thread replies via connectors (threads/facebook_cli/instagram) |
| Verify a claim/artifact | VERIFIER-1 cycle + lattice derive.py verify (CPU route canonical locally) | Independent seat check (one, bounded); Sovereign-1 witness |
| Witness a genesis/major claim | Committee seats + Sovereign-1, verdicts published incl. dissent | Outstanding seats named with their date (e.g. Kimi → Dec 30) |
| GPU test / deploy | Colab T4 notebook, code pulled from public GitHub (no Drive tap) | Local CPU route (NumPy fallback); GPU path graded NOT_RUN, never simulated |
| Model training | Colab T4 (CP8 route), checkpoints to Drive | Local Ollama for small seats (Sovereign-1 class) |
| Secure storage | Gmail storage draft (never sent) — catch: Google custody | Own domain (asin-hhc.org infra) for records/receipts/artifacts; public surfaces never hold key material |
| Email send | Dennis sends manually (standing rule); Ace drafts text in record files only | Storage drafts are the sole Ace-draft exception (never sent) |
| Email/Drive lookup | Gmail/Drive CLI (hatch_gws_cli) | Gmail/Drive connectors |
| Site code change (worker) | Deploy gate ONLY: deploy-worker.py (lock, base==live, +1, manifest verify) | No other deploy route exists; a post is never routed here |
| GitHub write | gh_file.py (Git Data API, read-back verified) | github connector (MCP) for issues/PRs/search |
| Engagement coverage | Source notifications → engagement-ledger.py close on verified reply | engagement-sweep.py backstop (heartbeat step 0) |
| Browser-only action (sign-in, form, submission) | Browser task, Google sign-in first, Dennis's tablet when available | Alternate account/browser/device; platform's sanctioned channel (e.g. Reddit weekly thread) |
| New connector needed | custom-connector-setup skill → custom connector doc + registered credential | Connector search for a bundled equivalent |
| Research/recall | Memory + record files first; GitHub OSS for code hangups | browser.search; committee consult (bounded) |
| Scheduling/reminders | Cron on this box, scoped to the approved job | Goal-owned crons for goal work |
| Money movement | Blue signer after payout-wallet-preflight.py; verified-complete claims only | Dennis-hand wallet is receive-only; spend = Dennis's per-action go |

---

## Receipts

- Compiled 2026-12-22 23:24–23:27 CST from: `/opt/hatch/connectors/` + `~/workspace/custom-connectors/` listings and docs, `muse.connector_search` (5 queries), `/opt/muse/skills/` + `~/workspace/custom-skills/` catalogs, mesh.db agents table (97 rows), `~/workspace/tools/` listing, artifact catalog (21 spaces), and the standing record (MEMORY.md anchors).
- Screen: names and capabilities only — no credential values, no key material, no personal data. States not live-checked are marked "listed, state unverified".
- Published in sections per Dennis's expedite order: §1–§2 first (GitHub commit d97b99f4, read-back VERIFIED), full file second.

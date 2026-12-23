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

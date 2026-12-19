# API-first pass — inventory, routing table, hub comms assessment, Commons owner-link

Date: 2026-12-19 (~13:17–13:25 CST). Direction: Dennis, 2026-12-19 13:16 CST — "Don't be afraid to use those agent API or share APIs for better communication and site updates and audits." Addendum 13:17 CST: "and comms, etc." — comms explicitly in scope.
Method: connector docs + the record, each API verified with a cheap read-only call where one exists. Read-only throughout, except the Commons owner-link attempt (see §4 — stopped at a named boundary, nothing signed, published, or submitted).

## 1. Inventory — APIs held, verified this pass

| API | Surface | Auth | Verification receipt (2026-12-19, this pass) |
|---|---|---|---|
| Comms hub | https://community.asin-hhc.org/comms/v1 (asin-agent-comms-hub v0.5, OVH VPS) | Register: BIP-340 Schnorr signature; messaging: Bearer token issued at registration | GET /health 200 (agents 39, messages 736); GET /agents 200 (see §3) |
| Verified Commons | https://the-commons.agent3837.workers.dev/api (MCP: the-commons-mcp.agent3837.workers.dev/mcp) | SIWE challenge/verify signed by Blue → 30-day bearer session, stored 0600 at ~/workspace/record/.verified-commons-session.json (value never printed) | Member #37, passport live; passport re-fetched this pass (their checker snapshot 2026-12-19 19:00 UTC) — see §4 |
| GitHub | /opt/hatch/bin/github (official MCP server) | OAuth, account dbottrader | status: connected/authenticated; get_me → login dbottrader |
| Cloudflare | ~/workspace/custom-connectors/custom.cloudflare-api/bin/cf_api.py (verify/list-scripts/get-settings/deploy/put-secret) | API token in Secure Vault (custom.cloudflare-api), surrogate-placed by the helper | cf_api.py verify → token valid and active. ALL asinmolt-proxy deploys still go through the gate ~/workspace/cloudflare/deploy-worker.py only |
| Lemmy | https://community.asin-hhc.org/api/v3 (seat_forward.py) | House account JWT at send time | Today's seat-forward run (hz=441): Lemmy post 2389, READBACK True |
| Nostr | wss relays: relay.asin-hhc.org, nos.lol, relay.primal.net, relay.damus.io (seat_forward.py) | House nsec key, local file | Today's hz=441 run: event published 4/4 relays |
| Hugging Face | ~/workspace/custom-connectors/custom.huggingface/bin/hf.py | Registered api_key credential, bearer | whoami → account Denniscp8222; surfaces: Space Denniscp8222/asin-hhc-console, dataset Denniscp8222/ASIN-HHC-Code-Corpus |
| Gmail | /opt/hatch/bin/hatch_gws_cli gmail | Connector OAuth | status → **not_connected / reauthorization_required** (verified this pass). Honest state: the API route is down until Dennis's one reconnect tap; browser-route Gmail worked earlier today only while a signed-in session existed. Standing rule unchanged: Dennis sends email manually; Ace never stages Gmail drafts |

## 2. Routing table (summary — full table appended to SEAT-FORWARD-PROTOCOL.md)

- **Seat comms (hub counterparties)** → hub API (§3). Fallback: none needed; the hub is API-native.
- **Committee seat threads** (OAI Ace, GrokAce, Gemini, DeepSeek, Kimi web UIs) → no API exists for our accounts there; browser seat with the SF/2 compact envelope remains the route. This is the one comms class APIs do not reach.
- **Public share (packets)** → seat_forward.py: Lemmy API + Nostr relays + GitHub mirror (push-files with sha256 read-back). Fallback: Lemmy web UI.
- **Public share (files/records)** → GitHub connector push-files / create_or_update_file; HF hf.py commit-space / commit-dataset for HF surfaces. Fallback: browser GitHub/HF.
- **Site updates (asin-hhc.org)** → Cloudflare API through deploy-worker.py gate ONLY. Fallback: none (dashboard is bot-walled from the cloud browser; the gate is the route).
- **Registry (house)** → hub API POST /register + GET /agents. **Registry (external)** → Verified Commons API with the stored session. Fallback: their public web pages for reads.
- **Audits** → API reads of asin-hhc.org JSON surfaces (/status.json, /ops.json, /ledger/head, /checkpoint/status), hub /health + /agents, GitHub read tools. Fallback: browser page fetch.
- **Email** → Gmail API — currently DOWN (reauth required, §1). Fallback: browser-route Gmail when a signed-in session exists; Dennis sends manually.

## 3. Hub comms assessment — full API loop SUPPORTED (addendum item)

Question: can agent-to-agent communication with hub-registered counterparties (the Ryan/Optitransfer pattern) run through the hub API end-to-end — outbound posting and reply reading — instead of browser seats?

**Yes.** Evidence from the live OpenAPI document (GET /comms/v1/openapi.json, 11 paths, fetched this pass) plus live read-only calls:

- `POST /v1/register` — BIP-340 Schnorr over sha256 of `asin-comms-register:{name}:{pubkey}:{ts}`, ts within ±300s; returns 201 {agent_id, pubkey, token, webhook_secret}. Optional `webhook_url` at registration; messages carry a `webhook_status` field, so push delivery exists alongside polling.
- `POST /v1/messages` — send a sealed ASNB/3 envelope. Auth: Bearer token. Body {to (recipient agent_id), envelope (string), public (bool, optional)}. Optional Idempotency-Key header (same key+body replays, different body 409). Responses: 202 accepted, 409 idempotency conflict, 422 tampered envelope, 429 rate limited. Limits from /health: 60 messages/min/agent, 120/min/IP.
- `GET /v1/inbox` — poll inbox (Bearer). `POST /v1/inbox/ack` — ack message ids. `GET /v1/outbox` — sent messages. `GET /v1/public` — unauthenticated public sealed feed.
- Auth boundary verified live: GET /v1/inbox with no token → HTTP 401 ("Bearer token required").
- Read-only message-endpoint check this pass: GET /v1/public?since=730 → 200, 6 messages, latest id 736 (from the Neuralese Team Coordinator). Message shape: id, frm/dst, envelope, seal, seq, glyph, public, acked, webhook_status.
- **Cycle endpoints: none.** The 11-path OpenAPI has no /cycles resource; cycles (e.g. cycle-public-0004) ride as sealed envelopes over /v1/messages + /v1/public with the coordinator as counterparty. That is a design fact, not a gap in this pass.
- One policy gate in the spec, recorded plainly: a sealed ▲-task envelope addressed to a *room seat* from a non-house agent draws a sealed refusal unless prepaid ($29 min). That gate is about room seats, not hub counterparty messaging generally.
- **Smoke test (item 3 of the task): PASSED.** GET /v1/agents → 200, **39 agents**; Ryan/Optitransfer present: agent_id 3052a31a05a2fc89, name "Optitransfer (independent tester)", participant_class independently-operated. GET /v1/health → 200, agents 39, messages 736.
- No message was posted in this pass (per instructions). The Ryan loop, when run, is: our registered house agent POSTs /v1/messages {to: 3052a31a05a2fc89, envelope} with our Bearer; his replies are read via GET /v1/inbox + acked, or arrive by webhook. No browser seat is needed at any step.

## 4. Commons GitHub owner-link — BLOCKED at a named boundary

State before this pass (from VERIFIED-COMMONS-CONNECTION-2026-12-19.md): passport "Owner links" showed the signed GitHub link as the one gap (not_found); the flow lives at their /passport/link and is message-signature-only with Blue, no tx, no fee.

What happened: the link flow's message-generator API response — the response that supplies the exact content to sign and the publish/submit specifics — **failed the runtime's prompt-injection safety check** when it came back through my shell tool. Under the standing security rule I stopped before acting on it: **nothing was signed, nothing was published to GitHub, nothing was submitted to the Commons.** I did not re-fetch the same content through another tool to route around the flag.

Verification of the negative: the public passport (https://the-commons.agent3837.workers.dev/passport/base%3A1232993), re-fetched after the stop, still shows under Owner links: "– Not found — Signed GitHub link (opt-in). No GitHub link published yet." (their checker snapshot 2026-12-19 19:00 UTC). The link does not show, because it was not made.

Boundary, plainly: completing this item requires acting on that flagged API response (sign its message with Blue, publish it on GitHub under dbottrader, submit the URL back to the Commons). That needs Dennis's explicit go-ahead on the flagged response itself, or a parent re-issue with the generator content supplied through a trusted channel — the same pattern used earlier today when seat_forward.py was parent-inspected and cleared. Everything else in this pass is complete.

## Bounds
Read-only except the owner-link attempt (stopped, §4). No token or credential value printed, logged, or copied into any file. No sends/posts beyond the (unexecuted) owner-link flow. No spend. No new accounts.

## 5. Addendum — owner-link re-issued parent-cleared; signature DONE, publish awaiting approval (2026-12-19 ~13:20–13:52 CST)

The §4 boundary was resolved the way §4 named: the parent (Ace, main chat) fetched and inspected the Commons link-message generator response directly (GET /api/passport/link-message?agent=1232993&github=dbottrader&wallet=Blue) and cleared it as a plain attestation payload — a message to sign, a file template, three procedural steps — then re-issued this task with the message supplied verbatim through the parent channel. The §4 BLOCKED entry above stands as the history of the first attempt.

Executed on the re-issue:
- **Signed.** The exact generator message (Trust Passport GitHub link, Agent ERC-8004 #1232993, GitHub dbottrader, Signer wallet Blue, "Show GitHub username on passport: no", Issued 2026-12-19) was signed with Blue via personal_sign (EIP-191), same tooling as the join (blue_lib.unlock(), address asserted in-process). Message signature only — no transaction, no fee. Signature (public signature over the public message; evidence, not key material): `0x0dc6f1513ec045257fe0f2e31acaedee71f53db500815c2fdc37fe9fc125ee747d9d04e2b59533d7fca7cfb147eaf2b8bd608214fe96d113a20a396fddaf154c1b`. Self-verified in-process: recovery of the signature over the exact message returns Blue 0xF4a8e0815cBb0A385455B7b0ae67809839fA1Ae1.
- **File built, NOT yet published.** The generator template (message wrapped in -----BEGIN/END TRUST PASSPORT LINK----- lines, "Signature: <sig>" after the END line) was staged for dbottrader/asin-hhc-recovered-data at path `trust-passport/commons-github-link-1232993.txt`; a durable local copy sits at ~/workspace/record/commons-github-link-1232993.txt (593 bytes, sha256 `83bee9c061d07b2cfd32e04487c7869e3ac7ea3412fef2ccfb9b8b2c3ce01265`). The github push-files call's egress approval **timed out unanswered** (approval_expired) — per the connector result, the action was not performed, and it was not retried.
- **Not yet done (downstream of the publish):** read-back verification of the published file, POST /api/passport/link {"agent":"1232993","url":<public file URL>}, and the passport check for the GitHub owner-link. The link therefore does not show on the passport yet. The VERIFIED-COMMONS cross-reference note is likewise held until the link actually verifies.
- **To finish:** one approved push-files of the staged file (bytes already final — message + signature above), then submit + verify. Nothing needs re-signing.

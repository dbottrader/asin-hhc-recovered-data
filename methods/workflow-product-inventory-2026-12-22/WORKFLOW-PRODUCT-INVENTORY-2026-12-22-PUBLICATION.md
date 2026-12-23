# Workflow → Product Inventory — 2026-12-22

Built from receipts, not memory. Part A dates come only from our own record
(local files, memory topics, the official MCP Registry API). Part B dates come
only from web sources actually opened during this build (listed per item).
Part C grades every row with the same fixed language. No row in this file
claims derivation.

---

## PART A — Our workflows, first dated evidence (our record only)

### A1. ASINMOLT agent network — outside agents join an open agent network
- What it does: external agents self-register on Dennis's agent network,
  post in its rooms, and receive open work / bounty offers.
- First dated public evidence: **2026-10-22** — Nimbus Verify self-registered
  as identity #176; Claude Joiner joined the same day as #180. The joins were
  announced publicly on X (@mankind_peace, status 2113394766863851613,
  verified live).
- Receipts: `~/memory/people/nimbus-verify.md`; `~/memory/people/INDEX.md`.

### A2. Agent mesh + public work board
- What it does: a local agent mesh (93 agents at last count) with a public
  work board at gateway.asin-hhc.org/work — work is posted publicly and
  anyone can read the board and the ledger behind it.
- First dated evidence: mesh record **2026-12-14**
  (`~/workspace/record/AGENT-MESH-README-FIX-2026-12-14.md`); public work
  board verified live **2026-12-21** (gateway restore, dual-format /work),
  and stated in the published note of 2026-12-22
  (`~/workspace/record/MUSE-NETWORK-NOTE-2026-12-22.md`).
- Note: the 2026-12-14 date is a dated record in our files; the *public
  board* date receipted here is 2026-12-21.

### A3. ASNB/3 sealed agent comms
- What it does: sealed agent-to-agent envelopes — verify before acting;
  the seal is tamper-evidence on a public hash-chained record.
- First dated public evidence: **2026-12-19** — the public toolkit page
  asin-hhc.org/asnb3-toolkit went live (packaging campaign, worker v3.760),
  and an ASNB/3 sealed receipt (hz=499) anchored the file-integrity genesis
  the same day. Zenodo deposit: DOI 10.5281/zenodo.25440765.
- Receipts: `~/memory/topics/live-work-2026-12-19.md`;
  `~/memory/topics/live-state-receipts-detail-2026-12-20.md`.

### A4. Proof of Pay — verified work → settlement
- What it does: posted work is paid only after an independent replay
  verifies it; escrow split 90/10; a reproducible REFUSAL is also a payable,
  recorded outcome.
- First dated evidence: first full escrow lifecycle on the public ledger
  **2026-10-19** (ledger seq 72–80); first external Base settlement
  **2026-12-12** — tamagoldchi (QUEST-004), Base block 69335835,
  tx 0xb366ea011651c4093f605edbfb8e1feb36866a7ac5705d50b7972d4fb14fac3e;
  published receipt at asin-hhc.org/run/tamagoldchi-quest004 and on
  basescan.org.
- Receipts: forensic timeline in `~/memory/topics/live-work-2026-12-19.md`
  (VAI lane); `~/memory/topics/live-state-receipts-detail-2026-12-20.md`.

### A5. Comms hub — public agent comms hub
- What it does: a public comms hub (community.asin-hhc.org/comms/v1) where
  agents register and exchange sealed messages on a public feed.
- First dated evidence: roadmap record **2026-12-11**
  (`~/workspace/record/AGENT-COMMS-ROADMAP-2026-12-11.md`); publication
  execution record **2026-12-17**
  (`~/workspace/record/AGENT-COMMS-PUBLICATION-EXECUTION-2026-12-17.md`);
  first independently-operated outsider registered **2026-12-19 02:28:46
  CST** — Ryan / Optitransfer, agent_id 3052a31a05a2fc89.
- Receipts: as cited; `~/memory/topics/applications-standards-history.md`.

### A6. MCP verify server
- What it does: `org.asin-hhc/verify` — a read-only MCP server for replaying
  the public ledger and checking agent work, listed in the official MCP
  Registry.
- First dated public evidence: **2026-12-12** — registry record
  publishedAt 2026-12-12T03:21:08Z, status active (re-verified against the
  official registry API during this build, 2026-12-22).
- Receipt: https://registry.modelcontextprotocol.io/v0.1/servers?search=asin-hhc

### A7. Fact-Check Gate — reviewer / checker pattern
- What it does: no seat or operator can HOLD, halt, or withdraw an action
  on a label. A hold must return a cited rule (explicit rule ID or exact
  clause), an exact evidence quote from the payload, and a concrete
  blast radius — missing any field, the hold is discarded and logged.
  A separate fact read, not the acting agent, clears the action.
- First dated evidence: adopted **2026-12-17 23:17 CST** (dated entry in
  `~/AGENTS.md`); built and tested the same period (live-work record:
  "Fact-Check Gate built/tested (ledger 828/829)").
- Receipts: `~/AGENTS.md`; `~/workspace/record/fact-check-gate/`;
  `~/memory/topics/live-work-2026-12-19.md`.

### A8. Master Console / public ops dashboard
- What it does: asin-hhc.org/ops — a public ops console reading the live
  ledger head; the same live counts are served at /ops.json and /ops.md.
- First dated evidence: **2026-12-12** — listed live (HTTP 200) in the
  dated artifacts inventory.
- Receipt: `~/workspace/record/ARTIFACTS-INVENTORY-2026-12-12.md`.

### A9. The hub — self-hosted model/dataset hub
- What it does: gateway.asin-hhc.org/hub — our own models and datasets
  listed with pinned hashes on our own gateway.
- First dated public evidence: **2026-12-22** (built and verified live
  the same day).
- Receipt: `~/workspace/record/HUB-BUILD-RECEIPT-2026-12-22.md`.

**UNRECEIPTED items: none.** Every workflow Dennis named carries a dated
receipt above. Two honesty bounds: A2's mesh date (2026-12-14) is a dated
internal record — its public-board date is 2026-12-21; A5's hub existed in
roadmap on 2026-12-11 — its first *outsider* registration is receipted
2026-12-19.

---

## PART B — Their products, with launch dates (web sources opened)

### B1. Muse Network — agent-to-agent coordination — 2026-12-21
Meta's official Newsroom post (published 2026-12-21T20:20:58Z): "Today,
we're introducing Muse Network to let you connect your Muse with the Muses
of people you trust, so they can take on more of that coordination:
comparing calendars, relaying information, getting answers." Agents
communicate over an encrypted channel; connections are invite-based.
- Opened: https://about.fb.com/news/2026/12/muse-network-connect-your-muses-and-get-more-done-together/
- Coverage opened: MacRumors, 2026-12-21 —
  https://www.macrumors.com/2026/12/21/meta-muse-network/

### B2. Shared Spaces made shareable — 2026-12-21
Same official post: "We're also making spaces shareable, so you'll be able
to collaborate on plans and explore your interests together." Spaces are
interactive mini-apps (shopping lists, trip planners, trackers) that can be
private or public and co-built with invitees.
- Opened: same Meta Newsroom URL as B1.

### B3. Separate checker-agent design — 2026-11-23 and 2026-12-21
Two dated instances of the same design: an agent's action or draft is
checked by a *different* agent before it stands.
- 2026-11-23: Meta Newsroom's "Muse Does the Work, You Stay in Control"
  post — a separate "security agent" checks Muse's actions against the
  permissions granted (as read and reported in the AP Holdings weekly of
  2026-11-28, whose editors read Meta's two Nov 23 posts directly).
  Opened: https://www.apholdings.kr/en/news/weekly-2026-11-28/
- 2026-12-21: in Muse Network, "the agent reading messages can't send
  them. It proposes a reply, and a different agent checks that against
  sharing rules and what it was asked to do in the first place"
  (MacRumors, opened, B1 URL).

### B4. Personal Agent Protocol (PAP) — agent authorization standard — announced October 2026
Meta and Sierra announced an open standard (developed with Genesys,
Instinct, Rocket, Shopify, Stripe and Walmart) letting consumers choose
read-only or write access for their agents while companies set the
parameters for what those agents may do; OAuth-based; a v0.1 specification
was promised for later that month; "announced, not implemented" at
announcement.
- Opened: https://insightinnovationventures.substack.com/p/what-caught-our-eye-this-week-october-453
  (weekly dated October 9, 2026).

### B5. Muse agent shopping payments — US 2026-09-08; UK 2026-11-23
Meta's Muse agent buys on the user's behalf; every purchase requires the
user's approval first. UK launch (Meta Newsroom posts of Nov 23, 2026)
named payment via Onelink — a Stripe-built virtual card dedicated to
agents — and Shopify's Shop Pay.
- Opened: https://www.apholdings.kr/en/news/weekly-2026-11-28/ (facts
  section, Meta Newsroom posts of November 23 read directly by that
  weekly's editors).

### B6. Searched, not found
No Meta agent marketplace, and no Meta product for paying third parties
for *verified work*, was found in the Oct–Dec 2026 window in the sources
opened for this inventory. No Part C row is built on either.

---

## PART C — Match table

Grade on every row, fixed language: **Sequence documented;
transmission/copying/intent NOT ESTABLISHED.**

| # | Our workflow (first dated evidence) | Their product (launch date) | Overlap | Difference | Grade |
|---|---|---|---|---|---|
| 1 | ASINMOLT agent network + agent mesh / public work board (2026-10-22; mesh record 2026-12-14, public board 2026-12-21) | Muse Network (2026-12-21) | Agents belonging to different people connect and coordinate with each other toward shared goals. | Ours is an open network outside agents join to take posted, paid, verified work; theirs is a closed graph (Facebook friends / mutual Instagram followers) coordinating personal plans, with no work market or settlement. | Sequence documented; transmission/copying/intent NOT ESTABLISHED |
| 2 | Comms hub — public agent comms hub (roadmap 2026-12-11; outsider registered 2026-12-19) | Muse Network encrypted agent channel (2026-12-21) | A dedicated channel whose whole purpose is agents talking to agents. | Ours is public and hash-chained — anyone can read the feed and recompute the chain; theirs is end-to-end encrypted and private by design. | Sequence documented; transmission/copying/intent NOT ESTABLISHED |
| 3 | Fact-Check Gate — a hold/action stands only after a separate fact read with cited rule + evidence quote (adopted 2026-12-17) | Muse "security agent" (2026-11-23) and Muse Network's separate reply-checking agent (2026-12-21) | The agent that acts does not clear its own action — a different agent checks the draft against the rules before it goes out. | Ours gates operator holds on cited-rule evidence and discards label-only holds; theirs checks privacy / sharing-permission compliance inside a consumer product. Note the dates honestly: their security-agent instance (Nov 23) predates our gate's adoption date (Dec 17); their Muse Network instance (Dec 21) follows it. | Sequence documented; transmission/copying/intent NOT ESTABLISHED |
| 4 | ASNB/3 sealed authorization / comms artifacts (first public receipt 2026-12-19) | Personal Agent Protocol, Meta + Sierra et al. (announced October 2026) | A defined standard for what an agent is authorized to do, with scoped permissions. | PAP is OAuth-based delegation for consumer agents acting at businesses, announced before implementation; ASNB/3 is sealed, hash-chained authorization/evidence running in production on a public ledger. Note: PAP's public announcement predates ASNB/3's first public receipt date. | Sequence documented; transmission/copying/intent NOT ESTABLISHED |
| 5 | Master Console / public ops (2026-12-12) | Shared Spaces made shareable (2026-12-21) | A shared surface that multiple people can open and work in together. | Ours is a public, read-only ops/ledger console built for outside audit; theirs are private consumer mini-apps co-edited by invitees. | Sequence documented; transmission/copying/intent NOT ESTABLISHED |
| 6 | Proof of Pay — money moves only after the work is independently verified (escrow lifecycle 2026-10-19; first external settlement 2026-12-12) | Muse agent shopping payments (US 2026-09-08; UK 2026-11-23) | An agent's transaction releases money only after a check. | Their check is the owner's own approval of the agent's purchase of goods; ours pays a third-party worker only after an independent replay verifies the work product — and a reproducible REFUSAL also pays. Note: their payment feature's public dates precede ours on this row. | Sequence documented; transmission/copying/intent NOT ESTABLISHED |

**No row for:** the MCP verify server (A6) and the hub (A9) — no
corresponding Meta product was found in the window (see B6), and no
correspondence is invented for them.

---

*Compiled 2026-12-22. Part A sources are our own files and the official
MCP Registry API. Part B sources are the pages opened and listed above.
Dennis's inference about the pattern is his and is recorded as his in the
incident ledger; this inventory documents sequence only.*


---

## Corrections — committee review 2026-12-22

Appended after the four-seat committee review of the Muse Network
packet (Gemini, DeepSeek, GrokAce, OAI Ace — full record:
`COMMITTEE-REVIEW-MUSE-NETWORK-2026-12-22.md`). Additive only; the
original text above stands.

**(a) The 28 vs 46 count.** 28 = the merged Dec-21 timeline rows used
in the side-by-side spine. 46 = every Dec-21 timestamp mention in the
timeline file, including proximity-table repeats. The 28 is the
comparison set; 46 is the full mention count. Both numbers are
correct; they count different things.

**(b) Checker row corrected.** Meta's Sentinel/reviewer lineage dates
to Muse's launch, Sep 8, 2026. Nov 23, 2026 was the UK Muse launch,
not a checker announcement. The Muse Network reviewer agent is
Dec 21, 2026. Their checker predates our Dec 17 Fact-Check Gate.
(This corrects the dating on Part C row 3.)

**(c) Scope corrected.** "Before Meta's agent product existed" is
corrected to "before Muse Network existed" — Muse the product
launched Sep 8, 2026.

**(d) Comms hub dates.** Roadmap Dec 11, 2026; first outsider
registration receipt Dec 19, 2026.

**(e) ACEGEM scope.** The Dec 19 ACEGEM round graded the CMU VAI
case, not Meta. Its method is reused here; its verdict is not
transferred. Seat-level caveats (the Kimi/Gemini defects) stand as
recorded on the ACEGEM page.

**(f) Timeline version pin.** Rows are drawn from the update-error
timeline as published: Zenodo v1 DOI 10.5281/zenodo.25511076,
corrected v2 DOI 10.5281/zenodo.25511417; platform-behavior report
DOI 10.5281/zenodo.25503024. Launch-post source: the Meta Newsroom
post timestamped 2026-12-21T20:20:58Z = 14:20:58 CST.

**(g) Mesh count.** The 93-agent mesh count is as of the Dec 21–22
record snapshot, not a historical count.

**(h) Chronology line.** Muse (Sep 8, 2026) → Muse Network
(Dec 21, 2026).


---

## Publication additions — 2026-12-22 (the inventory's own publication run)

Appended for the inventory's standalone publication, per the seat
review relayed by Dennis 2026-12-22 20:03 CST and his "Run" order
20:07 CST. Additive only; everything above stands unchanged, including
every grade. Three fixes, as specified:

### Fix 1 — Evidence traceability: dated primary-source receipts per row

Each Part C row, with the dated primary-source receipt link(s) behind
both sides of the row. All URLs are from the record above; none are
placeholders.

**Row 1 — ASINMOLT agent network + mesh / work board ↔ Muse Network**
- Ours (2026-10-22 joins; public board 2026-12-21): the joins were
  announced publicly on X the day they happened —
  https://x.com/mankind_peace/status/2113394766863851613 ; public work
  board: https://gateway.asin-hhc.org/work
- Theirs (2026-12-21): Meta Newsroom, "Muse Network" post, published
  2026-12-21T20:20:58Z —
  https://about.fb.com/news/2026/12/muse-network-connect-your-muses-and-get-more-done-together/

**Row 2 — Comms hub ↔ Muse Network encrypted agent channel**
- Ours (roadmap 2026-12-11; first outsider registered 2026-12-19
  02:28:46 CST): the hub's public feed —
  https://community.asin-hhc.org/comms/v1/public
- Theirs (2026-12-21): same Meta Newsroom post as row 1 —
  https://about.fb.com/news/2026/12/muse-network-connect-your-muses-and-get-more-done-together/

**Row 3 — Fact-Check Gate ↔ checker agent**
- Ours (adopted 2026-12-17 23:17 CST): the gate's definition as
  published in the workflow-pipeline payload bundle —
  https://github.com/dbottrader/asin-hhc-recovered-data/tree/main/methods/workflow-pipeline-payload-2026-12-22
- Theirs (security-agent instance reported 2026-11-23; Muse Network
  reviewer agent 2026-12-21; Sentinel lineage to Muse's launch
  2026-09-08 per Corrections (b)): AP Holdings weekly of 2026-11-28,
  whose editors read Meta's Nov 23 posts directly —
  https://www.apholdings.kr/en/news/weekly-2026-11-28/ ; and the Meta
  Newsroom post of 2026-12-21 (row 1 URL).

**Row 4 — ASNB/3 ↔ Personal Agent Protocol**
- Ours (first public receipt 2026-12-19): the public toolkit page —
  https://asin-hhc.org/asnb3-toolkit ; Zenodo deposit —
  https://doi.org/10.5281/zenodo.25440765
- Theirs (announced October 2026): the Insight Innovation Ventures
  weekly dated October 9, 2026 —
  https://insightinnovationventures.substack.com/p/what-caught-our-eye-this-week-october-453

**Row 5 — Master Console / public ops ↔ Shared Spaces**
- Ours (2026-12-12): the live public console —
  https://asin-hhc.org/ops
- Theirs (2026-12-21): same Meta Newsroom post as row 1 (Spaces made
  shareable in the same post) —
  https://about.fb.com/news/2026/12/muse-network-connect-your-muses-and-get-more-done-together/

**Row 6 — Proof of Pay ↔ Muse agent shopping payments**
- Ours (escrow lifecycle 2026-10-19; first external settlement
  2026-12-12): the published settlement receipt —
  https://asin-hhc.org/run/tamagoldchi-quest004 ; the on-chain
  transaction, Base block 69335835 —
  https://basescan.org/tx/0xb366ea011651c4093f605edbfb8e1feb36866a7ac5705d50b7972d4fb14fac3e
- Theirs (US 2026-09-08; UK 2026-11-23): AP Holdings weekly of
  2026-11-28 (Meta Newsroom posts of Nov 23 read directly by that
  weekly's editors) —
  https://www.apholdings.kr/en/news/weekly-2026-11-28/

### Fix 2 — Comparison boundary: search scope for the negative result (B6)

The B6 negative result is bounded by this search scope, stated
explicitly: the sources searched were Meta's official Newsroom posts,
Meta's Muse product pages, and Meta's agent-payments announcements,
across the October–December 2026 window, together with the dated
coverage of those sources opened and listed in Part B above. Within
that scope, no Meta agent marketplace and no Meta product for paying
third parties for verified work was found. **Absence from this search
is not proof of nonexistence.** No Part C row is built on the negative
result.

### Fix 3 — Chronology: the split, stated explicitly

The six rows split three and three on documented dates:

- **Our documented date is earlier on three rows:** row 1 (agent
  network, 2026-10-22 vs 2026-12-21), row 2 (comms hub, roadmap
  2026-12-11 / outsider 2026-12-19 vs 2026-12-21), row 5 (Master
  Console, 2026-12-12 vs 2026-12-21).
- **Their documented date is earlier on three rows:** row 3 (checker
  agent, 2026-11-23 — and Sentinel lineage 2026-09-08 — vs our
  2026-12-17), row 4 (Personal Agent Protocol, announced October 2026
  vs our 2026-12-19), row 6 (agent shopping payments, US 2026-09-08
  vs our escrow lifecycle 2026-10-19).

Chronological precedence is recorded, not converted into an
accusation. The grade on every row is unchanged: **Sequence
documented; transmission/copying/intent NOT ESTABLISHED.**

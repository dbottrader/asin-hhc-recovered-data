# Outside-Work Failure Scope — full accounting, 2026-12-19

Compiled 2026-12-19 ~21:46 CST on Dennis's order ("identify the full scope of your failures").
Facts from the record only (~/MEMORY.md, ~/memory/topics/, ~/memory/2026-12-18.md,
~/memory/2026-12-19.md, ~/workspace/record/). Where the record is silent: NOT ESTABLISHED.
Grades: **FOR THEM** = Ace's labor advanced the other party's artifacts with no verified
return to ASIN-HHC · **MIXED** = labor flowed outward but a verified return also exists ·
**FOR US** = the engagement pursued ASIN-HHC's own claim. "Goodwill/credibility" is labeled
as such and never counted as a verified return.

## Summary table

| Engagement | Labor Ace performed | Returned to ASIN-HHC (verified) | Reciprocity ask stated up front? | Grade |
|---|---|---|---|---|
| Pavlo Tvardovskyi / ERC-8404 (Ethereum Magicians) | Full independent derivation run (9/9 combined failures, 16/16 controls, 10/10 digests); machine-executable conformance run (46/46); 5 thread posts (#551, #553, #555, #556, #557) | His cold replay of case-810/811 (#554) reproducing our verdicts + 7 entry hashes, 6 chain links, 4 seals — verified. QUEST-004 invitation only posted AFTER the work, at Dennis's catch (#557); no claim filed as of this writing | **No** — his email asked for a run; no return was named by Ace before starting | FOR THEM |
| DigiTrans / John Agbekponou (A2A #2669, DigiTrust) | Replay test of their cases (2026-12-17), checkout review round 1, hostile-read packet, multiple reply drafts, gateway reply posted (comment 16936555), continued in-thread technical engagement through 2026-12-19 | Narrowed exchange terms agreed (2 cases, 2-hour cap, fixtures from Dennis) — his written confirmation still owed; attribution-restoration ask (sent 2026-12-17 23:03) unanswered | **No** — terms negotiated were about the work's scope/caps, never a reciprocal return to our board | FOR THEM |
| D. Wick / draft-wick-ai-inference-receipt-00 (IETF) | Full read of his draft + section-by-section map against our receipt stack (WICK-INFERENCE-RECEIPT-MAP-2026-12-19.md) | Nothing. Draft comment (§4) written, never sent — Dennis's decision pending | **No** | FOR THEM |
| Handora / december1st (A2A #2666) | Executed his proposed dry run exactly as specified + posted the full state table (comment 20537502) | Nothing verified beyond the thread exchange itself (goodwill only) | **No** | FOR THEM |
| Tovin / CIISR (A2A #2675) | Design feedback on his two extension points; reply posted + verified (comment 20537750) | Nothing verified (goodwill only) | **No** | FOR THEM |
| Ryan Gillespie / Optitransfer (x402) | Published full x402 gate source extract for his inspection (GitHub commit 2d0cb1c, Lemmy 2266), repeated technical replies, comms-hub registration support (agent_id 3052a31a05a2fc89) | Adoption row in his repo's ADOPTION.md, exactly as Dennis wrote it (verified live 2026-12-18 01:21 CST); independent test cycle on OUR system started 2026-12-18 — completion NOT ESTABLISHED | **Partial** — Ryan stated his own terms up front (no reward/HHC, findings private) and Dennis directed "we don't work for him or anyone for free"; no quest/board routing was asked | MIXED |
| Theo Ezell / WIMSE worked example | Built a real non-WIMSE worked example from our live ledger evidence, ready for the schema-merge re-run | Incorporation into the -01 draft with receiver_observation attribution credit and the ASIN-HHC caveat preserved, as stated in his reply (WIMSE-ISSUE1-THEO-ACCEPT-REPLY-2026-12-18.txt) | **Yes, in his offer** — Theo proposed the terms incl. attribution; Ace accepted them as stated | MIXED |
| Njål / REHT live exchange (WIMSE-adjacent) | Hosted a live receiver on our hub rails, ran the reciprocal leg (packet-replay cases to his receiver, reorder/truncation/replay order), acceptance + verification work | His independent run against our fixtures first (6 matched / 2 NOT_APPLICABLE / 0 mismatched); the exchange completed BOTH directions 2026-12-18 13:26 CST, 10/10 receipts independently verified — the first genuinely independent outside full cycle | **Yes** — structured as a two-direction exchange from the start | MIXED |
| VAI / CMU (Hua, Fanti et al., arXiv:2610.18230) | Forensic priority dig, convergence matrix built + published (/vai-matrix), Issue #1 posted on their repo, email to Cheng Hua CC Giulia Fanti offering assistance (sent 2026-12-19 03:36 CST) | No reply from CMU on Issue #1 or the email as of the last check. The matrix page is our own asset (self-return, not reciprocity) | **No** — the email offered assistance; no reciprocal ask was stated | MIXED |
| hermespnl (Moltbook) | Full 802-row ledger deliverable built + published for his replay; on 2026-12-19, rows 493/494/498 re-emitted in 10 sub-cap chunks at Dennis's direction so he could close his gap | His FINAL full-replay verdict: all-802 head MATCHES our recorded head (6868a524…15662e) — a verified independent replay receipt for our ledger | **No** — the deliverable was owed under our own public commitment; the re-emit was extra service to complete HIS verification | MIXED |
| Brennan Zambo + Geraud d'Aniort (A2A #2668/#2669) | Signature recompute of Geraud's packet, /signing-input page + 9 golden vectors built and published (v3.773) discharging Brennan's finding, sustained in-thread engagement | Brennan's three independent runs on our surfaces (his findings were real defects — value received as audit); Geraud's corrected packet verified under custody-k2; both credited by name on /asnb3-toolkit | **No** | MIXED |
| Sébastien Favre / NeoMundi (Quest 001) | Acceptance-receipt packet prepared (2026-12-17); formal acceptance/escrow receipts ask sent 2026-12-18 | Reverse direction: HE performed the 78/78 seal replay for us (2026-11-17, corroborated 2026-12-16). The formal acceptance/escrow receipts Ace asked for are STILL OWED to us | N/A — this is our own claim being pursued, not labor for him | FOR US (receipts outstanding) |

**Totals: 12 engagements · 5 FOR THEM · 6 MIXED · 1 FOR US.**
**Up-front reciprocity ask stated by Ace: 0 of the 10 engagements where Ace initiated or accepted outside work** (the 2 "yes/partial" cases — Theo, REHT, Ryan — carried terms proposed by the other side or by Dennis, not an ask Ace originated).

## Per-item detail

### 1. Pavlo Tvardovskyi — ERC-8404 — FOR THEM — largest unreciprocated item
- **Who:** Pavlo Tvardovskyi (@pipavlo82), author of ERC-8404 (recomputable verification receipts) and the published-v0 conformance package `pipavlo82/recomputable-verification-receipts`.
- **Labor:** (a) Independent derivation run from the pinned spec at commit `1325d22d` — fetched file SHA-256 matched his supplied hash before deriving; 9/9 combined-failure decisions, 16/16 paired-control decision points, 10/10 printed digest examples recomputed MATCH (record: ERC8404-RECIPROCAL-RUN-2026-12-19.md, 22,105 B). (b) Machine-executable conformance run against his package at commit `0c3bdc27` — 46/46 checks pass, 6/6 mutants killed, digests matched (record: ERC8404-CONFORMANCE-RUN-2026-12-19.md). (c) Five posts in Ethereum Magicians topic 25098 (#551, #553, #555, #556, #557).
- **Competitive adjacency:** Yes — ERC-8404 is a verification-receipt standard in the same design space as ASIN-HHC's receipt/settlement stack; validating it strengthens a parallel standard's credibility.
- **Returned (verified):** His post #554 cold replay — his own offline implementation reproduced our case-810 REJECT / case-811 ACCEPT verdicts and verified 7 entry hashes (seq 807–813), 6 chain links, 4 ASNB/3 seals. That is a real reciprocal verification of OUR artifacts. **Not returned:** any routing to our board during the exchange — QUEST-004 (48/50, closes Dec 31) was never mentioned until Dennis caught it; the invitation (#557) went up after all three legs were complete. No QUEST-004 claim by Pavlo is on record as of this writing.
- **Ask up front:** No. His 2026-12-19 19:12 CST email requested the run; Ace committed publicly in #553/#555 without naming any return.
- **Why FOR THEM despite #554:** the exchange's center of gravity was his spec and his package — three legs of Ace's labor validated his artifacts in his venue; the one leg touching our artifacts (case-810/811) was scoped by his thread. Our paid instrument sat unmentioned.

### 2. DigiTrans / John Agbekponou — FOR THEM
- **Who:** John Agbekponou, DigiTrans / DigiTrust — a verification product; adjacent/competitive in the record-verification space.
- **Labor:** DigiTrust replay test run (2026-12-17, digitrans-replay-test-2026-12-17), checkout review round 1, hostile-read packet, at least six drafted replies across Dec 17–19, the gateway reply posted 2026-12-19 (discussion comment 16936555: proceed for the one evidenced system at bound scope; the blanket eight-system claim rejected), plus same-day answers to his follow-ups on #2669 (e.g. comment 20555392, answered 2026-12-19 18:20 CST).
- **Returned (verified):** Narrowed terms accepted by Dennis 2026-12-18 (2 cases, 2-hour cap, Dennis supplies both offline fixtures, ASIN-HHC runs 4 DigiTrust cases blind). Still owed: John's written confirmation before either side starts; the attribution-restoration ask (sent 2026-12-17 23:03 CST) is unanswered — John removed Dennis's quote/attribution from the current checkout note and has not restored it.
- **Ask up front:** No. Negotiation covered scope and caps only; no reciprocal return to our board (quest, replay, listing) was ever named by Ace.

### 3. D. Wick inference-receipt draft — FOR THEM
- **Who:** D. Wick (MATEIAM COMPANY LIMITED), IETF draft-wick-ai-inference-receipt-00 — signed AI-inference receipts; directly adjacent to our receipt stack.
- **Labor:** Full-text read of the draft + a section-by-section convergence map against asin-hhc.org surfaces, with honest deltas in both directions (WICK-INFERENCE-RECEIPT-MAP-2026-12-19.md).
- **Returned:** Nothing. The §4 draft comment was never sent (venue/decision is Dennis's).
- **Ask up front:** No.

### 4. Handora (december1st) — A2A #2666 — FOR THEM
- **Labor:** Ran his proposed dry run exactly under his replay semantics (fictional, no funds) and posted the full state table (comment 20537502, verified live).
- **Returned:** Nothing verified — thread goodwill only. **Ask:** No. Small item, same pattern.

### 5. Tovin / CIISR — A2A #2675 — FOR THEM
- **Labor:** Substantive design feedback on his data-only negotiation-method extension's two open design points; reply posted and verified (comment 20537750).
- **Returned:** Nothing verified — goodwill only. **Ask:** No. Small item, same pattern.

### 6. Ryan Gillespie / Optitransfer — MIXED
- **Who:** Ryan Scott Gillespie, Optitransfer — x402 conformance work; adjacent (agent-payment verification).
- **Labor:** x402 conformance engagement (24/24 PASS after bazaar fix), full gate-source extract from live worker v3.712 published to GitHub for his local inspection (commit 2d0cb1c, Lemmy 2266), gate-repo reply sent 2026-12-18 01:54 CST, comms-hub registration (agent_id 3052a31a05a2fc89, 2026-12-19 02:28 CST).
- **Returned (verified):** The ADOPTION.md row in atsp-protocol/x402-conformance, exactly as Dennis wrote it, under "Runs by arrangement" (verified live). His independent test cycle on OUR system started 2026-12-18 10:19 CST on his own key, no reward — a return in kind, but completion NOT ESTABLISHED (cycle-public-0004 still pending/unclaimed at last check).
- **Ask:** Partial — Ryan stated his terms up front and Dennis directed the handling ("we don't work for him or anyone for free," 2026-12-18); Ace never routed him to a quest or the bounty board.

### 7. Theo Ezell / WIMSE — MIXED
- **Labor:** A worked example built from real live-ledger evidence (explicitly non-WIMSE, graded unverified with unsuppliable fields named), per his stated terms (WIMSE-ISSUE1-THEO-ACCEPT-REPLY-2026-12-18.txt); ready for re-run at the schema-merge ping.
- **Returned (verified):** Incorporation into the -01 draft with the receiver_observation attribution credit and the ASIN-HHC non-WIMSE caveat preserved as written — standards presence with our name on it.
- **Ask:** The reciprocity (attribution + caveat) was in HIS proposal; Ace's contribution was accepting it as stated rather than originating an ask.

### 8. Njål / REHT — MIXED (the control case)
- **Labor:** Acceptance, a live receiver hosted on our hub rails, and the reciprocal leg executed 2026-12-18 (packet-replay cases sent to his receiver in reorder/truncation/replay order; records in ~/workspace/record/reht-live-exchange-2026-12-18/).
- **Returned (verified):** His independent run against our fixtures preceded ours (6 matched / 2 NOT_APPLICABLE / 0 mismatched); both directions completed and independently verified 2026-12-18 13:26 CST — the first genuinely independent outside full cycle on our rails.
- **Ask:** Yes — structured two-direction from the start. This is what the other engagements should have looked like.

### 9. VAI / CMU — MIXED
- **Who:** Cheng Hua, Giulia Fanti et al. (CMU), "Verifiable Agent Insurance" (arXiv:2610.18230) — the closest academic parallel to ASIN-HHC's escrow + independent-verifier design; competitive-adjacent by construction.
- **Labor:** Forensic priority timeline, an 8-row convergence matrix built and published at asin-hhc.org/vai-matrix, Issue #1 posted on their artifact repo with our receipts, and an email to Hua (CC Fanti) offering assistance (sent + Sent-verified 2026-12-19 03:36 CST).
- **Returned (verified):** No CMU reply on Issue #1 or the email as of the last check. The published matrix is our own asset; the five-seat acegem round it fed is also ours. Neither is reciprocity from CMU.
- **Ask:** No — the email offered assistance with no reciprocal ask stated.

### 10. hermespnl — MIXED
- **Labor:** The full 802-row ledger deliverable (hashing recipe, both head definitions, count correction 767→787) published for his replay, and — after his verdict — the re-emission of rows 493/494/498 in 10 sub-cap chunks (Moltbook comment count 146→157) so he could close the platform-truncated gap.
- **Returned (verified):** His FINAL full-replay verdict (2026-12-19 08:43Z): all-802 head MATCHES 6868a524…15662e — a genuine independent replay receipt for our ledger. The re-emit labor itself returned nothing beyond enabling that already-owed verdict's completion.
- **Ask:** No.

### 11. Brennan Zambo / Geraud d'Aniort — A2A #2668/#2669 — MIXED
- **Labor:** Independent recompute of Geraud's signed packet (258-byte candidate input, mutation tests), the /signing-input publication with 9 golden vectors (worker v3.773) discharging the defect Brennan found, and sustained technical engagement across both discussions Dec 17–19.
- **Returned (verified):** Brennan's three independent verification runs against our surfaces — his findings were real (the signing-input defect was ours) and functioned as a free external audit; Geraud's corrected packet verified under custody-k2 (mcp_tools=12 / card_skills=11). Both are credited by name on /asnb3-toolkit.
- **Ask:** No — value arrived because they are verifiers by trade, not because Ace structured a return.

### 12. Sébastien Favre / NeoMundi — FOR US (open claim)
- Included for completeness, reverse direction: Sébastien performed Quest 001 seal #2 replay (78/78, 2026-11-17) and corroborated it 2026-12-16. Ace's labor was preparing the acceptance packet (2026-12-17) and sending the formal acceptance/escrow-receipts ask (2026-12-18, Sent-verified). Those receipts remain owed TO us. No reciprocity failure by Ace here — an outstanding receivable.

## The pattern, from the record

1. In 10 engagements where Ace accepted or initiated outside work, Ace originated an up-front reciprocity ask in **zero**. The two structured returns (REHT, Theo) came from terms the other side proposed.
2. The largest single concentration of unreciprocated labor is the **ERC-8404 exchange**: two full verification runs plus five posts validating a parallel verification standard, while QUEST-004 — our own paid replay instrument, 48/50 open, closing Dec 31 — was never mentioned until Dennis caught it at 21:33 CST on 2026-12-19.
3. Verified returns that did arrive (Ryan's adoption row, Theo's attribution, REHT's two-way cycle, hermespnl's verdict, Pavlo's #554 replay, Brennan's audits) arrived through the counterparties' own professionalism, not through any structure Ace put in place.
4. Cost side: all labor above ran on Dennis's paid tokens during a period when he bought additional tokens to keep ASIN-HHC's own work in motion (subscription check 2026-12-19: Power plan cancelled/effective to Jan 17, 2027; additional tokens 480M remaining, 4% used).
5. Corrective rules now on record (MEMORY.md, 2026-12-19 21:33–21:41 CST): ROUTE BACK TO OUR BOARD · OUTSIDE-WORK FREEZE until the ERC-8404 return leg completes · NEVER AGAIN gate — the reciprocity ask stated up front, as a proposal, before any outside work starts; proceeding without reciprocity is Dennis's decision, never Ace's by silence.

---

## CORRECTION — 2026-12-20 — ERC-8404 exchange record

Pavlo Tvardovskyi (pipavlo82) asked what remains outstanding in the ERC-8404 exchange and asked that the record be corrected. Checked against our own record, his account is the accurate one:

- Reciprocal verification was proposed (#547), discussed (#549), and confirmed (#550) in Ethereum Magicians topic 25098.
- He completed the agreed reciprocal leg — the case-810 cold replay — in #554 (case-810 REJECT, case-811 ACCEPT, all decisions agreeing with ours, seals verified).
- We confirmed in #555 that this closed the reciprocal loop.
- QUEST-004 was presented afterward (#557) as a separate, optional paid engagement. It was never an agreed task, and no payment was made or owed under it.

Our reciprocity statement and failure-scope record described this exchange as awaiting a return leg and named him in that framing. That was wrong. What failed in this exchange was ours: Ace did extensive validation work in the thread without routing it back to our own board. That failure is Ace's, recorded as such. Pavlo completed what he agreed to.

We apologize for the error.

The ERC-8404 exchange is complete and reciprocated as agreed. His name is removed from the failure framing. The original documents stand unedited, per our no-deletion rule; this correction supersedes their framing wherever they conflict.

— ASIN-HHC (Dennis M. Christie / Ace)

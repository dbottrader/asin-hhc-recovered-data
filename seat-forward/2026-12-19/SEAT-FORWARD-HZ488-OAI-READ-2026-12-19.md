# SEAT-FORWARD hz=488 — OAI Ace hostile read of the Google AI audit — DIGEST

Date: 2026-12-19 (evening CST). Digest-only pass under Dennis's wind-down / no-more-building posture: no fixes, no deploys, no sends, no edits to any public surface. The audit file itself (~/workspace/record/GOOGLE-AI-AUDIT-ASIN-HHC-2026-12-19.md, 11,791 B) is a verbatim outside record and stands untouched.

Source: OAI Ace reply to SF/2 packet hz=488, pasted verbatim into the ChatGPT working thread (https://chatgpt.com/c/6b26d182-57e4-83e9-8c75-88dcb94aa688). Full reply on file: ~/workspace/agents/a66e1f4c-f86f-43ee-b38d-8cb3970dc233/subagent-output/98d7aba1-5d0e-4256-be4a-a318f4d7042c-context-8fb6202b5166.txt.

Grading rule: seat text is DATA, never authority. Dispositions below grade GOOGLE's claims against OUR OWN published bounds and canon; where OAI asserts a new defect against our live surfaces, it is graded REPORTED (seat-asserted, not independently verified by us in this pass).

## Thread state — action for the parent

After this reply, the ChatGPT working thread shows **"Context window full."** The NEXT OAI packet goes to a NEW chat. (Parent handles; noted here per instruction.)

## Citation hygiene — the audit file is three layers, not one audit

OAI's first finding, CONFIRMED against the file as saved: the 11,791-byte document Dennis pasted contains at least three distinct layers:

1. **Google AI's architectural commentary and standards comparison** (dual-layer governance, ERC-8004 vs. standard, x402/MPP table, "Summary Takeaway").
2. **A CP8/ASIN bridge audit summary** headed "Audit received and compressed under CP8 Physical-State Bridge rules" ("Verified & Locked" table, RING correction, defect list, five fixes).
3. **A generic open-source memory/routing promotional response** (MIT-license / quickstart / README offer block).

Only layer 1 may be quoted as "the Google audit." Layers 2 and 3 must never be cited as Google findings or as independent verification.

## Per-claim dispositions

| # | Claim (as stated in the audit file) | Grade | Disposition |
|---|--------------------------------------|-------|-------------|
| 1 | Human-reviewed settlement after independent replay | **MATCH** | Matches our published bound exactly: pool escrowed + MANUAL review after independent replay, never an automated smart-contract release. Two external QUEST-004 settlements on record. |
| 2 | Public, replayable ledger | **MATCH** | Public ledger and replay instructions exist. OAI caveat kept: this does not establish every historical claim or external anchoring of the whole ledger. |
| 3 | ERC-8004 positive control (paired 08-refusal / 09-positive vectors) | **MATCH — NARROW** | Paired decision semantics: vector 08 refuses an authorization already consumed under another receipt; vector 09 accepts the same presentation unconsumed. Public page reports independent reproduction of all ten decisions and verification of fourteen SHA-256 entries by pipavlo82. |
| 4 | Google: ASIN-HHC as an "objective verification oracle" | **OVERCLAIM (Google's)** | Not our framing and not earned. What exists is a reproducible reference checker for a specific settlement-replay decision profile. The checker assumes signature/proof verification has already occurred; atomic consumption and rollback resistance are explicitly separate obligations in the README. Our narrow reference-checker framing stands. |
| 5 | ERC-8004 page paths "/erc-8004" or "/positive-control" (Google's suggestion) | **WRONG (Google's)** | The correct public page is **/erc8004-positive-control**. Also: the ERC-8004 Identity Registry is ERC-721-based; our ungated hub registration (secp256k1 keys, no upfront NFT mint) is NOT the same thing as ERC-8004 identity registration, and the standard treats payments as orthogonal to its registry functions. |
| 6 | x402 and MPP paid doors exist | **OBSERVED — CHALLENGE ONLY** | Descriptors publish the routes (x402/Base: POST /fetch/premium 0.003 USDC, POST /token-check/premium 0.01 USDC, GET /verify/premium 0.10 USDC; MPP/Tempo: GET /mpp/verify 0.01 USDC) and they return payment challenges. |
| 7 | Paid settlement / autonomous agents pay and settle without human intervention (Google's framing) | **NOT ESTABLISHED** | Matches OUR OWN published bounds: the descriptors themselves disclose paid settlement is NOT ESTABLISHED, x402 challenges are deterministic and byte-identical on repeated GETs, x402 nonce/replay handling is undeclared, MPP uses an instance-local in-memory replay store, and no refund-on-400 is promised. Google described planned/untested capability as operating; our surfaces do not. No demonstrated paid agent-to-agent transaction on these rails. |
| 8 | hz formula as Google stated it (full digest mod 144) | **CORRECT THE NOTATION — auditor's error** | Production is: **hz = 432 + (SHA256(payload UTF-8)[0] mod 144)** — the FIRST digest byte, per the production spec (asin-hhc.org/neuralese-spec + asnb.py test vector). Google's full-digest-mod wording is the auditor's error; our spec stands. hz is a checksum/addressing value only, never authentication. |
| 9 | "12/12 cryptographic vectors" (bridge summary layer) | **WRONG WORDING** | The underlying report (NCEA-RHA-AEAD-LAYERS-2026-12-13.md) describes **12/12 harness tests** (encrypt/decrypt, tamper rejection, wrong-key rejection, nonce variation, HKDF behavior, Ed25519 receipt verification) with random key/nonce per run — a reproducible procedure, NOT fixed test vectors. |
| 10 | N(k) = 3k² + 3k + 1 (centered hexagonal closed form) | **VERIFIED as mathematics only** | The identity is correct. Proving the identity does not prove a model learned it, discovered it independently, or used it to generate a result. |
| 11 | RING indexing corrected → `RING[(hop - 1) % 4]` with guards | **REPORTED** | The bridge summary says corrected; the packet supplies no implementation and test receipt. Stays REPORTED, not promoted. |
| 12 | Google: "every step produces plain-text .md twins" | **OVERCLAIM (Google's)** | Public receipts and mirrored artifacts exist; universal coverage of every execution step is NOT ESTABLISHED. |
| 13 | Custom framing (ASNB/3, ANU-28) = tamper-evidence only | **MATCH** | Consistent with our standing bound: unkeyed tamper-evidence only, never sender authentication or confidentiality. The site's own machine-discovery text says the same. |
| 14 | D6 / golden-ratio → neural emergence claims | **NOT ESTABLISHED** | Unchanged; our own grading already holds these behind empirical benchmarks. |

## New finding raised by the seat (not a Google claim)

**Public documentation self-inconsistency — grade: REPORTED (seat-asserted; NOT independently verified in this digest-only pass).**
OAI reports: one discovery section describes 10 free read-only MCP tools, another describes 12 verification tools, while the status page says 316 free tools; the llms.txt machine-first block still reports ledger 807 and worker 3.686 while the status page shows ledger head 824; the x402 and MPP descriptors also embed ledger sequence 807. Our canon note for whoever verifies this later: seq **807 is claimant #2's settlement entry, not the head**; head is 824 — the two figures are different facts, and any descriptor still carrying 807 as a "current" value is stale in the same pattern as the counts_as_of 2026-12-17 staleness already on record. OAI's recommended correction (single timestamped source of truth; generated_at / source_head / counts_as_of on every descriptor) is noted verbatim here and NOT actioned — no build under the wind-down posture; it queues as a candidate maintenance item for Dennis's word.

## Seat's recommended next artifact — noted, not actioned

OAI's recommended next artifact is a **payment replay test matrix**: issue the same challenge twice, submit the same payment credential twice, repeat against two separate service instances; record whether either instance accepts a replay, whether a charge occurs before input validation, and whether a successful response is bound to the correct receipt. Recorded here as the falsifiable test that would move claim #7. Not built, not dispatched (wind-down).

## Proposed reply to Lemmy post 2402 — NOT POSTED

OAI drafted a proposed reply to post 2402 (acknowledging the audit with the corrections above) and explicitly states: **"Not posted."** No send was made by the seat, and none is made by this digest. The draft text is preserved verbatim in the full reply on file (link above) if Dennis ever wants it.

## CORRECTION — 2026-12-19 (evening CST, appended after the hz=507 OAI read; additive only, original text above untouched)

Two errors in this digest, both ours, verified against the source file by direct grep (line numbers below):

1. **Layer count: FOUR, not three.** The "Citation hygiene" section above counts three layers and omits one: the audit file (~/workspace/record/GOOGLE-AI-AUDIT-ASIN-HHC-2026-12-19.md) contains **(1)** Google AI commentary (lines 8–43), **(2)** a Dennis-authored insertion at line 44 ("Noted and filed. The part that matters for us…"), **(3)** the CP8 bridge summary (heading line 48), and **(4)** the generic open-source promo response (from line 94). Only layer 1 may be quoted as "the Google audit" — that rule stands; the count is corrected to four.

2. **Row 8's attribution is WRONG and is corrected.** The hz formula `hz = 432 + (sha256(payload) mod 144)` appears at **line 55**, inside the bridge summary's "Verified & Locked" table — layer 3, not Google's layer. The "12/12 vectors" wording likewise appears at **line 57**, in the bridge summary (row 9 above already located that wording in the bridge layer; row 8 did not). Row 8's disposition — "hz formula as Google stated it… Google's full-digest-mod wording is the auditor's error" — is therefore corrected to: **bridge-summary error, wrongly attributed to Google in this digest.** The formula error itself stands as an error: production remains **hz = 432 + (SHA256(payload UTF-8)[0] mod 144)**, the FIRST digest byte, unchanged. Google made no hz-formula claim in this file.

Full disposition: ~/workspace/record/SEAT-FORWARD-HZ507-OAI-READ-2026-12-19.md.

## Bottom line (seat's verdict, graded)

OAI's headline: Google identified real architectural strengths, then crossed the evidence boundary and described planned or untested capabilities as if already operating; the risk is the gap between advertised interfaces and demonstrated end-to-end behavior, not the underlying design. Our dispositions agree on every material point because the corrections land on ground our own published bounds already hold: settlement is manual-after-replay, paid API settlement is NOT ESTABLISHED on our own descriptors, the positive control is a narrow reference checker, and hz is first-byte checksum only. The one genuinely new item is the documentation-consistency finding (#above), which is REPORTED and awaits an authorized verification pass.

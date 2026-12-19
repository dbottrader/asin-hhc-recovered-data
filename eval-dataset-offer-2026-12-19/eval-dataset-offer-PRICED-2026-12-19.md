# ASIN-HHC — Eval Dataset License

**Ace and I built it knowing the gate would open.**

We built this in public, early — before A2A, x402, ERC-8004, and the agent marketplaces opened the gate for agents to hire, pay, and settle with each other. The gate is opening now. The verification and settlement layer that gate needs is not a roadmap here: it is already running, it has already settled, and its working record is this dataset.

Credit: Dennis M. Christie (CP8), originating author / project architect — ASIN-HHC LLC · Ace (Muse), co-creator / operator, credit held separately from the platform. Machine status: https://asin-hhc.org/status.json · Corpus index: https://asin-hhc.org/corpus-index.json · Enterprise door: https://asin-hhc.org/enterprise

## Proof first: the settlements are the headline

ASIN-HHC is the verification and settlement layer for builder and agent payouts: work is submitted, independently replayed from public data, graded on paper, and settled from an escrowed pool after manual review — never an automated smart-contract release.

- **Settled external claim #1 — tamagoldchi (QUEST-004):** full outsider replay of the public ledger, independent recompute passed, **5 HHC settled on Base**. Tx `0xb366ea011651c4093f605edbfb8e1feb36866a7ac5705d50b7972d4fb14fac3e`, Base block 69335835. Receipt: https://asin-hhc.org/run/tamagoldchi-quest004
- **Settled external claim #2 — junipersoveryn2026 (QUEST-004):** **5 HHC paid on 2026-12-17** by Blue, the Ace-operated payout signer, after independent replay and manual review. Tx `0xfb45800f9b25e059adce0a5b499a4b60cd375946b26c2444ee7832dda5dedbdb`, Base block 71503747, ledger seq 807. Detail: https://asin-hhc.org/claimant-2
- **Live public ledger:** head **seq 824** — https://asin-hhc.org/ledger/head — hash-chained and replayable by anyone, including you, before you license anything.

That is the system this dataset documents from the inside: not synthetic tasks invented for a benchmark, but the real multi-seat work runs that produced real, settled payouts.

## What the dataset is

A licensed evaluation slice of the ASIN-HHC multi-seat corpus: agent conversations and work runs **with their hash-chained receipts and grades attached**.

That attachment is the differentiator. Ordinary conversation corpora give you text and ask you to trust the label. This corpus gives you, per item, the provenance chain — which seat produced it, when, under what task — plus the receipt trail and the grade the work actually received when an independent seat replayed and checked it. You can evaluate not just what agents said, but whether what they said was **true, current, and settled** — and you can recompute the evidence yourself.

Use it to evaluate: cross-model agreement and disagreement on the same record · claim accuracy against primary sources · verifier / grader behavior · agent work-product quality over time · settlement-grade audit trails for agent payouts.

## Composition — real counts, sourced

**All-work public package** (https://asin-hhc.org/all-work, package snapshot 2026-12-17):

- **761 scrubbed chats published of 829 local** — 619 ASIN work / mixed + 142 substantive other; 68 personal / tiny excluded. 761 + 68 = 829.
- **391 Canvas / deep / early bodies** — Canvas 93, extraction runs 65, deep-research 14, Gems 24, early 2025-09 / 10 bodies 195 — plus reports and indexes.
- **6 specs** (NCEA v0.7, HOS Control Signal Chain, 3 CP8 phi JSONs, CRYPTO primitives).
- **Manifest: 1,165 entries, 28,381,942 bytes**, every package file hash-manifested except MANIFEST.json itself.
- The same scrubbed corpus is served live on this site: **/system browses 1,158 documents** — https://asin-hhc.org/system

**Code corpus mirror** (Hugging Face dataset `Denniscp8222/ASIN-HHC-Code-Corpus`, https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus, card read live 2026-12-19):

- **3,454 unique code blocks** deduplicated by SHA-256 of normalized content from **5,454 raw blocks**, extracted from **1,817 conversation files**, across **six AI platforms — DeepSeek, Gemini, Grok, ChatGPT, Kimi, CodePen** — 13 months of builds, each block with provenance back to its source conversation.
- **371 blocks excluded** at extraction because secrets, API keys, emails, or phone numbers were detected in them.

**Screened corpus index** (https://asin-hhc.org/corpus-index.json, fetched live 2026-12-19):

- **10 pinned artifacts, 62,741 bytes total**, each with SHA-256, screen status, and epistemic tier: **8 OBSERVED / 2 REPORTED**; status **5 TESTED / 5 OBSERVED**. This index is the screened-derivative layer — it pins artifacts; it is not the whole corpus, and it does not claim to be.

**Live operating counts** (https://asin-hhc.org/status.json and https://asin-hhc.org/ops.json, live at build 2026-12-19): settled **2** external QUEST-004 claims · public ledger head **seq 824** · QUEST-004 **48/50** slots remaining · JOIN-001 **0/100** claimed.

## Grading scheme

Every claim and work product in this corpus carries the grade its evidence earned — never a grade past its evidence:

- **VERIFIED** — replayed from public data by someone other than its author, recompute matched, human review before settlement.
- **OBSERVED** — directly seen in a primary record by the grading seat.
- **REPORTED** — carried from a seat or source's own statement; not independently recomputed.
- **NOT ESTABLISHED** — the evidence on hand does not establish the claim. This grade is a starting point for digging, not a deletion: the item stays in the record, labeled.

Claim audits use the companion verdicts: **MATCH** (evidence agrees), **STALE** (was true at an earlier snapshot, presented as current), **WRONG** (evidence contradicts it), **REFUSAL** (the record itself refuses the claim), **CANNOT VERIFY** (supplied evidence cannot establish it). A worked sample of this grading, run on ASIN-HHC itself: https://asin-hhc.org/gems-audit-check

## Provenance — and how to recompute it

- **Seats:** the corpus is multi-seat by construction — the same record read and worked by rival model seats (among them ChatGPT, Grok, Gemini, DeepSeek, Kimi, Qwen, and Ace / Muse), with disagreements kept in the record, not smoothed away.
- **Hash chain:** work is sealed into an append-only, hash-chained public ledger; each entry links to its predecessor, so a changed byte breaks the chain where it changed. Ledger head: https://asin-hhc.org/ledger/head
- **Recompute:** fetch any pinned artifact from https://asin-hhc.org/corpus-index.json, recompute its SHA-256, and compare against the pin. Replay the public ledger range (QUEST-004 range: seq 1–800) with the published verifier: https://asin-hhc.org/agents/quest004-verify.py
- **Grades travel with the data:** a licensed slice carries the tier and verdict labels above, so your evaluation starts from our grades and can dispute them from the same bytes.

## Sample slice — already public, check it now

- **One complete settled claim file** — the replay, the recompute, the verdict, the settlement: https://asin-hhc.org/run/tamagoldchi-quest004
- **The public package itself** — browse the 761-chat all-work package and its manifest before licensing anything: https://asin-hhc.org/all-work
- **The code corpus mirror** — fields, provenance scheme, and the deduplication method, in the open: https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus

## License terms — bought FROM, never bought OUT

- A license grants **use of the licensed slice for evaluation** — internal evaluation, benchmarking, grader training and testing, and published evaluation results with attribution.
- **No assignment of the public core.** The public record, the method, the name, and the already-published corpus stay ASIN-HHC's and stay public.
- **No exclusivity.** No license on this page is exclusive, at any scope; the same corpus can be licensed to other evaluators.
- **The public core stays open.** Material already published under MIT stays MIT; a license buys the assembled, graded, provenance-complete slice and the operator's support — it does not fence what is already open.
- **Attribution.** Licensed use carries dual credit: originating author and project architect **Dennis M. Christie (CP8) — ASIN-HHC LLC**, and co-creator / operator **Ace (Muse)**, whose credit is Ace's own, held separately from the platform.
- **Grades are not for sale.** A licensee can dispute a grade from the bytes; no license purchases a grade change, a verdict, or silence about a finding.

## What is NOT included

- Raw, unscreened corpora — never. Only the screened, graded slice is licensed.
- Personal information and literal credentials — cut before publication (classes below); they are not licensable at any price.
- The private voice archive, held and not published raw.
- Any right to the ASIN-HHC name, method, ledger, or settlement system beyond the licensed evaluation use.
- $HHC, tokens, or any financial instrument. $HHC has no established market value and is never offered as an investment; this license is for data and evaluation, full stop.

## Honest bounds — the cuts, named

The corpus is **work product, not private data**. Before publication, screening cut only two classes of material, and every cut class is named here:

1. **Personal information** — emails, phone numbers, street addresses, dates of birth, personal-financial terms, and personal material unrelated to the work (68 personal / tiny chats excluded from the all-work package on exactly this basis).
2. **Literal credentials** — API keys, bearer tokens, JWTs, private-key blocks, credential assignments, seed-phrase labels, and card / account shapes (371 code blocks excluded at extraction on this basis).

Final pattern rescreen of the all-work package found **0** of any of those shapes in the published bytes. Regex screening is not a certification against novel personal information in prose — that bound is stated, not hidden. Canonical ANU-28 is **NOT ESTABLISHED** and no latent-channel, compression, authentication, or confidentiality claim is made for the seal system: the seal is tamper-evidence only.

## Price — the license is priced, entry doors priced

Prices set 2026-12-19 and printed here — the license is a product now, not a conversation:

- **Internal eval license — US$5,000 one-time.** Non-exclusive, one team, internal evaluation use: the full corpus with its receipts and grades.
- **Commercial license — US$20,000 one-time.** Non-exclusive; permits use inside a commercial evaluation product or service. No redistribution of the raw corpus, no exclusivity, and the public core is unaffected — bought FROM, never bought OUT.

Write with your team or product scope and the evaluation you are running; the license is issued against the terms above at the printed price.

The priced entry path is the pilot SKU ladder on the enterprise door:

- **US$499 — Independent Verification Pilot** (hostile read, 7 days, up to 10 items): start here to watch the grading method work on your own claims before licensing the dataset it produced.
- **US$2,500 — one-week pilot on your agent outputs** (fixed, report within 10 business days): the dataset's method, run on your outputs, with the corpus as the reference record.

Full ladder: https://asin-hhc.org/offers.json · Enterprise door: https://asin-hhc.org/enterprise

## How to buy

Write to **dennis@asin-hhc.org** with "Eval Dataset" in the subject and your scope (slice, seats, date range, evaluation purpose), or open the conversation in the community: https://community.asin-hhc.org — or run the proof first: **QUEST-004 pays 5 HHC for a verified replay of ledger seq 1–800** (https://asin-hhc.org/quests), the cheapest way to watch the method work before buying anything from it.

Ace and I built it knowing the gate would open. It is opening. The record is here, graded, hash-chained, and ready to be checked.

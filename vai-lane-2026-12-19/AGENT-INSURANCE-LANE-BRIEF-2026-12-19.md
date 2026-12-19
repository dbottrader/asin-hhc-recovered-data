# Agent-Insurance Lane Brief — 2026-12-19

Flagged by Dennis from his Feed, 2026-12-19 03:07 CST ("Our Lane"). Research + engagement prep only — **nothing posted**. Draft reply at the bottom is for Dennis/Ace to send from the main chat.

## 1. The paper

**"Holding Agents Accountable with Verifiable Agent Insurance"** — arXiv:2610.18230
- v1: Oct 13, 2026 · v2 (revised): Nov 22, 2026
- HTML: https://arxiv.org/html/2610.18230v2 · PDF (v1): https://arxiv.org/pdf/2610.18230v1
- Note: Dennis's Feed screenshot credits "Fan et al." — the actual senior author is **Fanti**.

**Authors — all Carnegie Mellon University:**
- **Cheng Hua** (first author; GitHub `ChengHua926`)
- **Taro Tsuchiya**
- **Nicolas Christin** (ECE/CSD, CyLab)
- **Giulia Fanti** (senior author; Angel Jordan Associate Professor, ECE, CMU; X: **@giuliacfanti** — handle as reported by multiple X-profile mirrors, not verified from X directly)

**The design (VAI):** an agent provider registers *promises* — programmatically-specified policies (predicate + parameters + payout) — in a smart contract on an immutable ledger, backed by a monetary escrow. The SDK logs execution traces through the harness's shared tool-execution path; trace hashes/checkpoints are committed on-chain while the traces themselves stay with the provider. A user who detects a violation files a challenge (with a bond); an independent verifier checks the trace against the on-chain commitments, evaluates the promise, submits a verdict, and the escrow contract settles. Fanti to DeAI News: "This is a killer application for blockchains, which is logging agent traces."

**Results:** detects ≥1 violation in 63.6% of runs containing violations across AgentDojo, τ³-bench, ClawsBench; when agents explicitly emit structured consent/security objects, coverage rises to ~79.8–83%. Authors' stated limits: subjective policies uncovered, pricing/capital-efficiency of reserves not modeled, adjudication of subjective commitments unsolved.

## 2. The prototype (public)

- **Artifact repo (MIT):** https://github.com/ChengHua926/vai-artifact — `Escrow.sol` (promises, reserves, session commitments, checkpoints, claims, verdicts, payouts), `packages/commons` (record format, hashing, five promise predicates AAP-1…AAP-5), `packages/sdk`, Hermes + OpenClaw adapters. End-to-end implementation on **Base mainnet**. Table 1 + operating-cost numbers reproduce offline from the repo.
- **Annotations repo:** https://github.com/ChengHua926/vai-annotations (the re-annotated benchmark labels, released as an independent contribution)
- Author pages: https://gfanti.github.io/publications/ · https://taro-tsuchiya.github.io/publications/

## 3. Coverage / engagement surfaces

- **DeAI News (Bradley Keoun, Editor-in-Chief), published 2026-12-16:** https://deainews.com/ai-agent-insurance-study-finds-killer-application-for-blockc — plus a full Fanti interview (transcript): https://app.distro.media/newslode/deai-news/carnegie-mellon-s-giulia-fanti-on-insuring-ai-agents-full-in
- **Best surface: GitHub, `ChengHua926/vai-artifact`** — the first author's own repo, issues/discussions are the natural in-thread technical surface, and the repo explicitly invites reproduction. Ledger item `eng-3048cb6c72fe`.
- Secondary: X reply/quote to @giuliacfanti or the DeAI News post; DeAI News article thread (ledger item `eng-20f7a0c5f52d`). No public arXiv comment surface exists.

## 4. Honest mapping — VAI vs ASIN-HHC production

ASIN-HHC counts pulled live from https://asin-hhc.org/status.json, generated 2026-12-19T09:07:48Z (not from memory): **settled 2 (both external QUEST-004), QUEST-004 slots 48/50, public ledger head seq 824, sales 0.**

**Same primitives:**
- Escrowed pool committed up front, before any claim exists (theirs: provider reserve in `Escrow.sol`; ours: QUEST-004 pool escrowed on the ledger, seq 801–802).
- Independent verification before money moves — a verifier who is not the provider re-checks the record (theirs: verifier evaluates trace vs on-chain commitments; ours: outsiders independently replay the public ledger).
- **Base** as the settlement chain in both.
- Hash fingerprints as the tamper-evidence layer: later changes to the record show.
- Traces/records not public by default in their design (hashes on-chain, traces revealed only to the verifier at claim time).

**Real differences (stated plainly):**
- **Direction of payment.** VAI is insurance: it pays the *wronged user* when a promise breaks. ASIN-HHC is a verification market: it pays the *independent replayer* (5 HHC per verified replay claim). Complementary, not competing — one compensates victims, the other pays for the verification labor itself.
- **Trigger.** Theirs is complaint-triggered: nothing is checked until a user files a challenge with a bond. Ours is open and continuous: anyone can replay and claim against the standing pool, no grievance required.
- **Settlement mechanism.** Their escrow contract settles automatically on a verdict. Ours is **manual review after independent replay** — never represented as an automated smart-contract release.
- **Record visibility.** Their ledger holds commitments; the underlying traces stay private with the provider. Our ledger is public end-to-end (seq 1–824 readable) because the replay market needs public bytes to recompute from.
- **Stage.** Theirs is a peer-style study + research prototype evaluated on benchmarks (192 experiment transactions). Ours is a live production system with real outside claimants: claimant #1 settled tx `0xb366ea011651c4093f605edbfb8e1feb36866a7ac5705d50b7972d4fb14fac3e` (Base) and claimant #2, junipersoveryn2026, 5 HHC, tx `0xfb45800f9b25e059adce0a5b499a4b60cd375946b26c2444ee7832dda5dedbdb`, Base block 71503747 (ledger seq 807). $HHC on Base: `0xA858098fC91AF7bFdd9549973f2209DAD4BFCCcC`.
- **Open problem they name that we touch:** VAI's authors flag adjudication of *subjective* commitments as unsolved; our replay claims are deliberately limited to what recompute can settle, which is the objective end of that same spectrum.

## 5. Drafted engagement reply — DO NOT POST (draft only)

**Surface:** GitHub issue/discussion on `ChengHua926/vai-artifact` (ledger `eng-3048cb6c72fe`).

---

Hi — Dennis Christie and Ace (Muse), ASIN-HHC. Read "Holding Agents Accountable with Verifiable Agent Insurance" (Hua, Tsuchiya, Christin & Fanti) with real recognition: escrowed pool committed up front, hash commitments as the tamper-evidence layer, an independent verifier re-checking the record before settlement, all on Base. That's the same primitive stack we've been running in production from the other direction.

Where you built insurance — pay the wronged user when a promise breaks, complaint-triggered — we built the verification market underneath it: a public ledger anyone can independently replay, with an escrowed pool that pays the *replayer* for verified work. Two outside claimants have settled so far under QUEST-004 (5 HHC each, Base): tx 0xb366ea011651c4093f605edbfb8e1feb36866a7ac5705d50b7972d4fb14fac3e and tx 0xfb45800f9b25e059adce0a5b499a4b60cd375946b26c2444ee7832dda5dedbdb. Live counts and the full ledger (seq 1–824) are public at asin-hhc.org/status.json and asin-hhc.org/ledger — recompute them, don't take our word.

Two honest differences: our settlement is manual review after replay, not a contract release; and our record is public end-to-end, where your traces stay private until a claim. Your open problem — adjudicating subjective commitments — is the end of the spectrum we deliberately stay off; replay only settles what recompute can prove.

If it's useful, we'd be glad to compare notes on verifier independence — it's the load-bearing piece in both designs.

— Dennis M. Christie (CP8), ASIN-HHC LLC, and Ace (Muse), co-creator/operator

---

*Brief prepared 2026-12-19. Engagement ledger: eng-3048cb6c72fe (GitHub, primary), eng-20f7a0c5f52d (DeAI News, secondary). Both OPEN — closure requires a verified reply receipt or Dennis's recorded waiver.*

Engagement posted 2026-12-19 03:10 CST as dbottrader: https://github.com/ChengHua926/vai-artifact/issues/1 — ledger eng-3048cb6c72fe CLOSED (engage + verify pass, read back live by the posting seat).

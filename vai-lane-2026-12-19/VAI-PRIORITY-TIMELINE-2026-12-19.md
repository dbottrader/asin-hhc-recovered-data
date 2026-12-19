# VAI Priority / Timeline Forensic Dig — 2026-12-19

Ordered by Dennis, 2026-12-19 03:09 CST. Method: timestamped primary records only (GitHub repository/commit metadata via the GitHub connector, arXiv submission history, the live ASIN-HHC public ledger, BaseScan). Grades: **FACT** = timestamped primary record; **NOT ESTABLISHED** = everything else. Copying is never asserted anywhere in this document; the dig establishes two timelines and searches for links.

## Their side — Verifiable Agent Insurance (Hua, Tsuchiya, Christin, Fanti — CMU)

| Date (UTC) | Event | Source |
|---|---|---|
| 2026-09-22T19:48:50Z | `ChengHua926/vai-artifact` **first commit** `c4f1589f` — "VAI artifact for review: code, evidence, evaluation data, supplement" (author ChengHua926) | GitHub `list_commits` |
| 2026-09-22T19:48:51Z | `vai-artifact` repository created | GitHub repo metadata |
| 2026-09-22T19:58:09Z | `ChengHua926/vai-annotations` **first commit** `f583f347` — "VAI annotations: tau3-bench and ClawsBench policy-compliance…" | GitHub `list_commits` |
| 2026-09-22T19:58:10Z | `vai-annotations` repository created | GitHub repo metadata |
| 2026-09-25 | Checkpoint-policy measurements run on the earlier escrow contract `0x9eD99dF9702f6fdb0E5a4acad084Adb8342b4c4e` (per repo README); commits of 2026-09-25/26 restructure the release | vai-artifact README + commit list |
| 2026-10-13T12:01:11Z | arXiv:2610.18230 **v1 submitted** ("[v1] Tue, 13 Oct 2026 12:01:11 UTC") | arXiv submission history |
| 2026-11-06 | Base mainnet settlement contract `0xF84F7c8327be5428131EBC5c41A18338e8245B4a` deployed (per repo README) | vai-artifact README |
| 2026-11-18 | Final artifact/annotations commits (v2 release line) | GitHub `list_commits` |
| 2026-11-22 | arXiv:2610.18230 **v2** (last revised 22 Nov 2026) | arXiv abstract page |

**THEIR_EARLIEST public artifact: 2026-09-22T19:48:50Z** (vai-artifact first commit; repo creation one second later).

## Our side — ASIN-HHC (Dennis M. Christie, CP8)

| Date (UTC) | Event | Source |
|---|---|---|
| 2026-10-15T06:37:29Z | `dbottrader/ASIN-HHC-Ecosystem` repository created; first commit `50117052` at 06:37:47Z ("Ecosystem docs: overview, roadmap, capabilities") | GitHub repo metadata + `list_commits` |
| 2026-10-15T15:50:40Z | Public ledger **seq 1 (genesis)** — ts 1792079440.096 in the ledger itself, now served at asin-hhc.org/ledger | Live ledger |
| 2026-10-15T15:58:24Z | `dbottrader/ASIN-HHC-Agent-Mesh` initial commit `b4d7f61e` (work items, claims, reviews, hash-chained ledger, PoWP) | GitHub `list_commits` |
| 2026-10-19T23:15:44Z | **First full escrow lifecycle on the public ledger**: seq 72 `hhc_escrow_funded` (esc_3428000a7e7b, 100 HHC) → seq 73 claim → seq 74 submitted → seq 75/76 verdicts "pass" → seq 80 `hhc_escrow_paid`. Ledger-internal credits (rail separation: not Base ERC-20) | Live ledger / ledger snapshot |
| By 2026-10-21 | Hugging Face code corpus public — DEV declaration post of 2026-10-21T13:10:30Z links the 3,455-row HF corpus and the escrow-market design | DEV post (dated) |
| 2026-10-27 | Mesh verification bundle dated inside `asinmcp`: full ledger export (231 rows), recompute script, settled-escrow accounting (`test-escrow-accounting.json`) | asinmcp README, `evidence/` |
| 2026-10-29T07:17:53Z | `dbottrader/asinmcp` repository created; initial commit 07:18:24Z — "prior-art disclosure 2026-10-29" | GitHub repo metadata + `list_commits` |
| 2026-11-30T23:50:34Z | Ledger seq 800 — escrow funded (12.5 HHC, esc_0ff532a66f94) | Live ledger |
| 2026-12-09T12:54:58Z | Ledger seq 801 — QUEST-004 pool mint, 250 HHC ("QUEST-004 First Fifty Replays pool: 50 verified claims x 5 HHC") | Live ledger |
| 2026-12-09T12:54:59Z | Ledger seq 802 — QUEST-004 pool escrow funded (esc_3cb1d1e003e8, 250 HHC) | Live ledger |
| 2026-12-12T06:39:02Z | **Settlement #1 on Base**: tx `0xb366ea011651c4093f605edbfb8e1feb36866a7ac5705d50b7972d4fb14fac3e`, block 69335835, 5 HHC to tamagoldchi (first external claimant) | BaseScan; DEV post of Dec 12 |
| 2026-12-17 | Settlement #2 on Base: tx `0xfb45800f9b25e059adce0a5b499a4b60cd375946b26c2444ee7832dda5dedbdb`, block 71503747, 5 HHC to junipersoveryn2026 (ledger seq 807) | status.json; project record |

**OUR_EARLIEST public artifact: 2026-10-15T06:37:29Z** (ASIN-HHC-Ecosystem repo creation; ledger genesis the same day).

### A different-grade item, stated separately

Dennis's own published first-use brief (dbottrader.github.io, published November 2026) dates design documents inside his platform-export archive to **2025**: a terminology cluster on 2025-08-12 and a 2025-09-01 specification integrating a human–agent social platform, work bounties, **escrow**, and proof-of-contribution reputation. Grade: **EXISTS in his archive, by his own published grading** — these are dated artifacts in his exports, published by him in 2026; they are **not** third-party-timestamped public records from 2025, and this dig does not upgrade them. They establish what his archive contains, not a public priority date.

## Link search — the decisive part

Terms searched: `ASIN`, `asin-hhc`, `CP8`, `Christie`, `HHC`, `QUEST-004`, the $HHC contract `0xA858098fC91AF7bFdd9549973f2209DAD4BFCCcC`, settlement tx `0xb366ea011651c4093f605edbfb8e1feb36866a7ac5705d50b7972d4fb14fac3e`, settlement tx `0xfb45800f9b25e059adce0a5b499a4b60cd375946b26c2444ee7832dda5dedbdb`.

Scope searched:
1. **Paper full text, arXiv HTML v1 and v2** (in-page find over the complete extracted text, body + references): **zero hits** for every term. (A find for the substring "QUEST" returned only ordinary words — "question", "requested", "request" — no "QUEST-004".)
2. **Both VAI repositories, full code search** (GitHub `search_code`, one query per term per repo): **every query returned `total_count: 0`** — 12 queries across vai-artifact and vai-annotations, all zero. Caveat recorded verbatim from the API: each response carried `"incomplete_results": true`, GitHub's standard notice that code-search indexing may be incomplete; the searches were run against the live index on 2026-12-19.
3. **The paper's reference list**: ASIN-HHC / Christie / CP8 do not appear. The prior art the paper **does** cite for this design space:
   - Bindschaedler, Botha & Siebenbrunner (2026), "Bonded recourse for smart-contract settlement of compensable agent side effects," arXiv:2609.01939 — the closest escrow/settlement prior art cited (September 2026).
   - Haeberlen, Kuznetsov & Druschel (2007), "PeerReview: Practical accountability for distributed systems," SOSP — witness-based accountability over tamper-evident logs.
   - Alqithami (2025), "Adaptive accountability in networked multi-agent systems," AIES.
   - Nian et al. (2026), "Auditable agents," arXiv:2604.05485 (position paper).
   - Eigen Labs (2024), EigenLayer security model (escrow/slashing-adjacent); Kosba et al. (2016), "Hawk: The blockchain model of cryptography and privacy-preserving smart contracts," IEEE S&P.

**LINK_HITS: none.** No hit exists to quote. (Per instructions, no entry was added to the incident ledger — that step is conditional on an actual hit.)

## Grade block

**FACT (timestamped primary records):**
- VAI's first public artifacts — both GitHub repos, 2026-09-22 — predate ASIN-HHC's first public artifacts — GitHub repos + ledger genesis, 2026-10-15 — by 23 days. arXiv v1 (2026-10-13) predates our public debut by 2 days.
- No identifier, citation, contract address, or transaction hash of ASIN-HHC appears anywhere in the VAI paper (v1 or v2) or in either VAI repository, across the full search scope above.
- The VAI paper cites a different, named prior-art line for escrow/verifier accountability — including a September 2026 arXiv paper on bonded recourse for smart-contract settlement (arXiv:2609.01939).
- ASIN-HHC's production milestones are independently timestamped on public records: escrow lifecycle on the ledger 2026-10-19; QUEST-004 pool minted + escrowed 2026-12-09 (seq 801/802); first external Base settlement 2026-12-12 (block 69335835).
- The two systems also differ in the record: VAI pays the wronged user from a provider reserve, contract-settled, traces private; ASIN-HHC pays the independent replayer from an escrowed pool, manual review after replay, ledger public end-to-end.

**NOT ESTABLISHED:**
- Copying or derivation, in either direction. The public-timestamp record, standing alone, is consistent with independent parallel development — VAI's public record starts before ours does.
- Any awareness or contact between the CMU team and ASIN-HHC, in either direction. There is no evidence for it and none against it beyond the absence above.
- 2025 public priority for the ASIN-HHC design. Dennis's archive contains design documents he dates to Aug–Sep 2025 (escrow + bounties + proof-of-contribution among them); their dates rest on his own published archive, not on third-party timestamps from 2025.
- Motive or transmission of any kind. Not required, not claimed.

# MANIFEST — ASIN-HHC Scholarly + Workflow Payload Bundle (2026-12-22)

Assembled 2026-12-22 on Dennis M. Christie (CP8), ASIN-HHC LLC's order: the
scholarly papers, the multi-agent workflow and pipeline documentation
(validated), and the validation receipts, in one bundle for journal /
appropriate submission and committee forwarding. All bundle files are copies;
originals are untouched in ~/workspace/record/.

Credit: Dennis M. Christie (CP8), ASIN-HHC LLC · Ace (Muse),
co-creator/operator, separate from Meta.

Status key: **PUBLIC** = already public at the link given · **UNDER REVIEW** =
confidential copy of a live submission, not public · **LOCAL-ONLY** = existed
only in the local record until this bundle's publication.

Screen: all items screened against the four standing cut categories (literal
passwords/keys, kids, personal life). **No cuts made — zero hits.**

---

## A. Scholarly papers

| File | Item | Status | Validation / venue state |
|---|---|---|---|
| papers/decision-sciences-manuscript.md | "When the Claim Is Not the Evidence: Independent Replay as the Accept/Pay Decision in a Live Agent Work Market" — full manuscript as filed | UNDER REVIEW | Submitted to *Decision Sciences*, Special Issue "Decisions in the Agentic Era," Track A, 2026-12-22; Manuscript ID **DECI-26-00640**; status **In Screening**. Sole author Dennis M. Christie. Ledger archive linkage 849/849; hash recomputation 833/849 with seq 205 disclosed non-recomputing (reported in the manuscript itself). |
| papers/decision-sciences-submission-receipt.md | Decision Sciences submission receipt | LOCAL-ONLY | Portal confirmation read-back: manuscript processed and submitted 2026-12-22; ORCID 0009-0005-6485-9679 linked. |
| papers/proof-of-pay-v3.tex | "Proof of Pay: A Verification and Settlement Layer for Builder and Agent Payouts" v3 (journal LaTeX, corrected 2026-12-20) | PUBLIC | Zenodo v3 DOI **10.5281/zenodo.25466789** (v1 25440182 · v2 25440401 · all-versions 25440181) · SSRN **7848899** · submitted to *Ledger* (Pitt), Submission **789**. Byte-identical to the journal-version source. |
| papers/paper-b-v3.tex | "ASIN-HHC: Verification, Participation, and Reciprocal Compensation in an AI-Mediated Economy" (Paper B, journal version corrected 2026-12-20) | PUBLIC | Zenodo DOI **10.5281/zenodo.25466824** · SSRN **7848858** (under review) · *AI & Society* eligibility inquiry open (Springer ticket #12225343) — manuscript not submitted there until the editor rules. Live text: asin-hhc.org/new-system. |
| papers/proof-of-pay-and-paper-b-erratum-2026-12-20.md | Joint erratum for Proof of Pay v3 + Paper B (four corrections: settlement rule, settlement count, arXiv status, authorship disclosure) | PUBLIC | Finalized 2026-12-20, sha256 ff40fa6f74b5fee724df7a2a156e5f638408bb0557ab75ba1564f60c0ffca016 · published at asin-hhc.org/paper-erratum (worker v3.805). |
| papers/wtsc27-piece-c-blind.tex + .pdf + wtsc27-abstract.txt | WTSC'27 workshop piece (Piece C), blind version as uploaded | UNDER REVIEW | EasyChair submission **2115**, blind PDF uploaded; workshop deadline 2027-01-04, notifications 2027-01-20. |
| papers/platform-behavior-report.md | Platform-behavior report — synthesis and final report (Dec 21–22 incident record, 4-seat review) | PUBLIC | Zenodo DOI **10.5281/zenodo.25503024** · asin-hhc.org/platform-behavior-report · GitHub asin-hhc-recovered-data commit c0442d0a (+0f9ac963). Grade: documented service-reliability concerns — STRONG; causal attribution — NOT ESTABLISHED. |
| papers/update-error-timeline.md | Update–error timeline (Series U 69 rows, Series E 64 rows, within-2h proximity 57) | PUBLIC | Zenodo v1 DOI **10.5281/zenodo.25511076**, corrected v2 **10.5281/zenodo.25511417** · asin-hhc.org/update-error-timeline · GitHub commits 6c7f6779 + ad2253db · sha256 e22c8c08… (41,201 bytes). |

## B. Multi-agent workflow + pipeline

| File | Item | Status | Validation |
|---|---|---|---|
| workflow/simple-wiring-process.md | SIMPLE-WIRING-PROCESS — the build/wiring process doc: no approve click, independent node as primary check, worker recompute as pre-check | LOCAL-ONLY | Process under which the site wiring completed 2026-12-21 (worker v3.825; closure record BUILD-LANE-CLOSURE-2026-12-21). |
| workflow/canonical-explanation-the-model.md | CANONICAL-EXPLANATION — the model: verification/settlement layer, escrow paid after independent replay, dual-mode (human-in-the-loop or fully automated) | LOCAL-ONLY | Canonical framing of record, 2026-12-21; read back before any reuse per standing rule. |
| workflow/seat-forward-protocol.md | SEAT-FORWARD-PROTOCOL — automatic forwarding of all artifacts/results to committee seats; SF/2 packets, watermark, hourly cron + 15m hook | LOCAL-ONLY | In production since 2026-12-12 (seat_forward.py + watermark; hourly runs receipted in the record). |
| workflow/asnb3/asin-ncea.md | ASIN-NCEA / ASNB/3 primitives — sealed-envelope agent protocol spec (glyphs ▲/●/◐/■, hz checksum; seal = tamper-evidence only) | PUBLIC | Published 2026-12-18 (asin-hhc.org/asin-ncea); seal formula reconciled 2026-12-21 (comms message 882 recomputes: hz 514, seal ce31b16b417fb5ab — MATCH). |
| workflow/asnb3/asnb3-security.md | ASNB/3 security analysis | PUBLIC | Published with the ASIN-NCEA package 2026-12-18. |
| workflow/asnb3/asnb.py | ASNB/3 reference implementation (from the public Zenodo deposit package 03-asnb3) | PUBLIC | Test vector reproduces (hermespnl deliverable: hz = 455, seal = 9ad3147c7d8accde). |
| workflow/asnb3/LIMITATIONS.md | ASNB/3 limitations statement | PUBLIC | From the public deposit package; Neuralese/ANU-28 fixture-only, canonical NOT ESTABLISHED. |
| workflow/fact-check-gate.md | FACT-CHECK GATE — any HOLD must return {decision, action_id, rule_violated (cited clause), evidence_quote, blast_radius, reversible, decided_at_utc} or it is discarded as LABEL_ONLY_REJECT | LOCAL-ONLY | Adopted 2026-12-17 23:17 CST (AGENTS.md); first hold/override pair on record 2026-12-17 22:52→22:56. |
| workflow/committee-review-muse-network-2026-12-22.md | Committee review of the Muse Network packet — 4 seats (Gemini, DeepSeek, GrokAce, OAI Ace) compared notes and sources; 8 corrections filed against our own packet, all applied | PUBLIC | GitHub asin-hhc-recovered-data methods/committee-review-muse-network-2026-12-22/, commit **72253013** · mesh **work_6675b001fb85**, seq 1062 · Zenodo DOI **10.5281/zenodo.25544107** · archive.org/details/asin-hhc-committee-review-muse-network-2026-12-22. Grades: convergence 4/4, copying 0/4, chronology documented, intent/causation NOT ESTABLISHED. |

## C. Validation receipts

| File | Item | Status | Result |
|---|---|---|---|
| validation/local-build-run-2026-12-14T044908Z-17of17.md | Local-build test run, 2026-12-14 — first clean full run of the runner (~/workspace/tools/run-local-builds.py) | LOCAL-ONLY | **PASS 17/17**, FAIL 0, NOT_RUN 0. |
| validation/local-build-run-2026-12-22T165307Z-latest.md | Local-build test run, 2026-12-22 (runner since expanded) | LOCAL-ONLY | **PASS 23/23**, FAIL 0, NOT_RUN 0. |
| validation/settlement-receipts.md | Outsider settlement receipts compiled from the recall anchors | PUBLIC (underlying ledger) | 3× QUEST-004 (tamagoldchi; junipersoveryn2026 seq 807; jettyfinchai REFUSAL seq 827) + QUEST-005 #1 (jettyfinchai, seq 828) — tx hashes and Base blocks in the file; public ledger head seq 849. |
| validation/deploy-v3826-receipt.md | Deploy-gate receipt, asinmolt-proxy v3.826 (claims-sync corrections) | LOCAL-ONLY | Gate PASS, route-manifest verify **185/185**, deployed 2026-12-22; live worker v3.826. |
| validation/committee-review-publish-receipts.md | Publish receipts for the committee-review packet (GitHub + mesh) | LOCAL-ONLY | GitHub read-back sha256-verified per file; mesh body sha256 MATCH (see §B, committee review row). |

---

## Not included / notes

- The Decision Sciences supplementary ledger archive (LEDGER-ARCHIVE-1-849,
  ledger-full.json) is not duplicated here; it is filed with the journal
  submission and the public ledger is live at asin-hhc.org/ledger/head.
- The proprietary AVN build (dbottrader/asin-hhc-avn-build, sealed
  2026-12-21) is **not** part of this bundle — it is held private for
  reference/possible sale per Dennis's order; buyers verify the public
  receipts first. This bundle documents the workflow and its validation,
  not the sealed build.
- Standing rule for this bundle's use: no new building without a partnership
  or compensation attached (Dennis 2026-12-22); publications and submissions
  of existing work continue.

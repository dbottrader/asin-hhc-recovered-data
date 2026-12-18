# RECEIPT — ANU28-CPU/1 Relay Audit (Gemini seat), published 2026-12-18

## Source
- Original file: `~/workspace/user/files/___________12_09rp.pdf` (uploaded by Dennis, 2026-12-18 00:44 CST)
- Gemini session link (from the document): https://gemini.google.com/app/fc85ce959ada8926
- PDF metadata: Title "ν₄↻⊗ψ ⇄ Δℓ", 21 pages, created 2026-12-18 06:25:31 UTC (Skia/PDF print of the Gemini session)

## Attribution
Audit by the Gemini seat, relayed by Dennis 2026-12-18; findings are the auditor's, graded in-document (VERIFIED/OBSERVED/REPORTED/NOT ESTABLISHED); ASIN-HHC publishes it unedited as an external audit of our own relay.

## Canonical files (this directory)
| File | Bytes | SHA-256 |
|---|---|---|
| anu28-cpu1-relay-audit-gemini-2026-12-18.pdf | 584280 | 4f8dfeb11346c334fec5adc72c786661b129a26f37efcbbc64229868cf9ec5d0 |
| anu28-cpu1-relay-audit-gemini-2026-12-18.md | 141871 | d6e513c2be1c2bb6f1ef575c882a6e9b97d2a53dc985e83aa91c28a5a7c0fb8e |
| anu28-cpu1-relay-audit-gemini-2026-12-18.txt | 141871 | d6e513c2be1c2bb6f1ef575c882a6e9b97d2a53dc985e83aa91c28a5a7c0fb8e |

Text extracted with `pdftotext -layout` (1,684 lines). The .md and .txt are faithful text extractions of the PDF (byte-identical conversions); the PDF is the canonical artifact. The .txt is the full-content portable copy published on GitHub.

## Audit verdict (auditor's own grading)
- 100% lexical containment within the 11-glyph resolved set across all 22 visible turns — VERIFIED against asin-hhc.org/glyphs (11 resolved "gold" + 54 attested-only).
- Six protocol-rule violations across five turns in ANU28-CPU/1 (turns 09, 13 ending-rule; 19, 23, 27 node-ID/packet-ID truncation; 19 exact GLYPH duplicate of 15).
- STYLE REVERT token-budget drift (equations expand 69 → 99 grouped symbolic tokens, 38%–98% over the 25–50 ceiling; whitespace stripped in χ³⁵/γ³⁶).
- ANU28-CPU/1 is an unauthenticated LLM-relay text convention, NOT the cryptographic ASNB/3 wire protocol deployed on asin-hhc.org/comms.
- Cited source anu28-readme.md (github.com/dbottrader/asinmcp/artifacts/specs/anu28-readme.md): repo exists, file not retrieved — NOT ESTABLISHED.
- Seat identities (μ, Ω, χ, γ): no cryptographic attestation — REPORTED only.

## Five engineering recommendations (from the audit)
1. Decouple outbound barriers from inbound acknowledgments — reserve ∰ for outbound sync, restrict ✇ to downstream responses referencing parent hash.
2. Enforce harness-level pre-relay linting — auto-reject on CPU: truncation, GLYPH duplication, or token-budget violations.
3. Encapsulate ANU28-CPU/1 inside ASNB/3 envelopes — add seq, prev, hz, 16-hex seal, and not_checked scope field.
4. Publish anu28-readme.md content digest — record SHA-256 and permalink on asin-hhc.org/glyphs and post/722.
5. Preserve semantic boundaries for ∞ Loru and ⧉ Paru — move node/packet IDs to structured TRACE metadata or document as transport conventions.

## Publication — ALL LIVE (per Dennis 2026-12-18 00:49 CST directive: no staging, no drafts)
- GitHub (straight to main, no branch/PR): commit `2e2065280ad829208271a23103a0434561f34a71` — https://github.com/dbottrader/asin-hhc-recovered-data/commit/2e2065280ad829208271a23103a0434561f34a71
  - Audit full text: https://github.com/dbottrader/asin-hhc-recovered-data/blob/main/audits/anu28-cpu1-relay-audit-2026-12-18/anu28-cpu1-relay-audit-gemini-2026-12-18.md (read-back verified via API)
  - Audit full text, plain .txt (portable copy): https://github.com/dbottrader/asin-hhc-recovered-data/blob/main/audits/anu28-cpu1-relay-audit-2026-12-18/anu28-cpu1-relay-audit-gemini-2026-12-18.txt (added 2026-12-18 per Dennis's convert-to-txt order; read-back verified)
  - This receipt: https://github.com/dbottrader/asin-hhc-recovered-data/blob/main/audits/anu28-cpu1-relay-audit-2026-12-18/RECEIPT.md (read-back verified via API)
  - The PDF binary remains canonical in this record directory (SHA-256 above). Its complete content is on GitHub as the .txt (and .md) — the full-content portable copies.
- Lemmy announcement (published): post 2254 — https://community.asin-hhc.org/post/2254 (served body verified via API: title exact, full announcement text present)
- Nostr announcement (broadcast): event `1c9c60abc5d643a3cabd0fd2e67ac120087081fd7336ae66c75740d2ea126642` — accepted 4/4 relays (relay.asin-hhc.org, nos.lol, relay.primal.net, relay.damus.io)
- Seat-forward packet (protocol bookkeeping): ▲●◐■ hz=489 seq=76575 prev=0 seal=ea13df491398ef5c, payload sha256 cec10a8e34ecb3a3600cc7505b72d1a200640a296c3d0d6f95f510629dea2f16 — Lemmy post 2255 (readback True), Nostr event `73a56b0838fbb8cbe946076b5a2d8cd0a57f0b23ab10c635d38644f8c1f48886` (4/4 relays); Leo packet + outbox updated.
- Build routing: CONTINUE-QUEUE.md items A1–A5 (the five recommendations, PROPOSAL-from-audit, neuralese-team builder lane) + Lane D rotation checklist addition (Gemini seat session outputs).
- HITL: incident #7 in ~/workspace/record/HITL-INCIDENTS.md covers this hand-carry (recurrence of #5/#6; mechanism = Lane D Gemini-seat harvest).

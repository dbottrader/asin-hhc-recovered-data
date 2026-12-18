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

Text extracted with `pdftotext -layout` (1,684 lines). The .md is a faithful text extraction of the PDF; the PDF is the canonical artifact.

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

## Publication
- GitHub: the full-text .md and this RECEIPT.md are pushed to github.com/dbottrader/asin-hhc-recovered-data under `audits/anu28-cpu1-relay-audit-2026-12-18/` (commit SHA + verified URLs appended below after read-back). The PDF binary itself is NOT on GitHub: the only authenticated GitHub write route from this VM is the connector's snapshot push, which accepts UTF-8 text only (no binary contents), and direct git network egress from this VM is blocked; the canonical PDF lives in this record directory (SHA-256 above) and its complete text is the .md on GitHub.
- Lemmy: PENDING
- Nostr: PENDING
- Seat-forward packet: PENDING

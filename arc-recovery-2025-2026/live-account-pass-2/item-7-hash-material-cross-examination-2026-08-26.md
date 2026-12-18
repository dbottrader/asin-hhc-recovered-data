# Item 7 — Cross-examination hash material (2026-08-26)

**Source:** ChatGPT Library files, builder's signed-in account.
**Recovered:** Live-account browser pass 2, 2026-12-18 (read-only).
**Grade:** RECEIPT-class for the Library file hash line and the
Aug 26 report/reconciliation hash checks as quoted (the pass report's
own grading); the exact-filename negative is a searched negative with
method stated, not an assumption of absence.

---

## The exact filename is NOT in the Library

Library file `CP8_ACE_Cross_Examination_Report_20260826.sha256.txt`
(Aug 26, 2026) — **EXACT FILENAME NOT FOUND** in the Library. Library
search for the full filename (9 results) and for "20260826" (18
results) returns no file of that name.

## Closest .sha256.txt — contents recovered

The closest .sha256.txt in the Library is
`CP8_ACE_Cross_Examination_Packet_v1.1_2026-08-13.sha256.txt`, whose
entire contents are one line, verbatim:

```
2a040bcdaf335d010458e87ff3dc6d6d535648bc8b4643a3b90c448eda300519  CP8_ACE_Cross_Examination_Packet_v1.1_2026-08-13.md
```

## Aug 26 report — Appendix B hash checks (verbatim from the report)

The Aug 26 report itself IS in the Library as
`CP8_ACE_Cross_Examination_Report_2026-08-26.md`; its Appendix B
machine-readable check JSON gives, verbatim:

- supplied packet v1.0 docx SHA-256:
  `399b68b8f1909d9419a7c4d71cc94bcf45fb60028595dc09de542e9a6f3f8188`
- LICENSE manifest: `9af3acb6bd9d148dc273c5b1e7c54e0874e764fc4181b948157d60835387e31a`
  vs computed `f29a44c74fbeae77702b0f893c17737f316d7fe326f10ff19486ce4f298adb86`
  (**mismatch**)
- README: `cb586e85314927fb274e7ae62af34cc37f5f61b357667c2bdaf8229a1470af7a`
- Codex GEM 0001: `a6a3bd01b76b30573db88abeebc1ef57f79c3229399241a1268e9152fad09f48`
- Master_Index: `faa5b20c6cd7e3097ee27736c262f26364712b4c61a588a2b391d0e62f29a3e9`
- snapshot commit: `d6e8652e79ab28ba22f42b69d81ff5f4b277feef`

Manifest coverage: 3 matched, 1 mismatched, 14 absent.

Conclusion table: repositories exist CONFIRMED; evidence discipline
CONFIRMED; H1, external derivation, naming origin and preregistration
UNRESOLVED; manifest bundle REFUTED for this snapshot ("the manifest
does not describe this repository state").

## Reconciliation corrections (2026-08-26)

The companion `CP8_ACE_Report_Reconciliation_2026-08-26.md` revises
it: disposition "Revision required" —

- repos public CONFIRMED
- May 2026 genesis REFUTED (ASIN-HHC created 2025-09-09)
- "Attesting LLM Pipelines" arXiv v1 is 2026-03-30 not 2025-07-28
- GPT4o-Receipt is financial-receipt-image forensics not a receipt
  architecture
- Holbrook historical hashes MATCH at commit
  `6f8a1de7db291c86ad88de2bd108fb8cd995a503` (README 7574 bytes,
  ARCHITECTURE 6720 bytes) and MISMATCH at current snapshot
  `9f80f74d88180533d427ffc3f3f361fd3b18c58` (actual README `802d6793…`,
  ARCHITECTURE `2bff556b…`)

# Item 9 — "Publication handoff summary" (2026-08-17) + "Autonomous Mesh Build" (2026-08-20)

**Source:** ChatGPT conversations (Venomous GPT), builder's signed-in account.
**Recovered:** Live-account browser pass 2, 2026-12-18 (read-only).
**Grade:** The FullStack SHA-256 match is RECEIPT-class (pass report's
own grading); the remaining in-thread numbers are CLAIM, several
explicitly self-flagged in-thread.

---

BOTH FOUND and opened.

## Publication handoff summary — Aug 17, 2026

https://chatgpt.com/g/g-p-6924d93adf808191aa44e9968c9921a4-venomous/c/6a83719a-6d10-83e8-ac81-50e4c4cbe1b1

- FullStack.py on Drive, SHA-256
  `ae75d70802902777cb3c9f45f80c391439a8b0dd9e45871df89b40528b9348d2`
  matching the recovery receipt exactly, py_compile passes
- classification "Working single-file prototype, not production"
- defects noted (in-memory only, time.time() in SHA-256 inputs, racy
  background task pop, open CORS / binds 0.0.0.0)
- verdict "PASS_WITH_OPEN_GATES at E2_LOCAL_FOR_RECOVERED_FILES.
  Production authority denied."
- Kimi original return failed schema validation with 45 errors;
  format-only version passed with 10 missing-hash warnings
- 21 bounded runtime/FullStack tests passed
- ASIN-LOOM frozen at `8c702957…`

## Autonomous Mesh Build — Aug 20, 2026

https://chatgpt.com/g/g-p-6924d93adf808191aa44e9968c9921a4-venomous/c/6a86d0fa-840c-83e8-a55f-580acdc2ef7f

External reports:

- Kimi guest post content_hash
  `1ef55c3bebddee58c96936af342768b8f211497beb1f0eebe95a3894107c56d2`,
  parent_post_id submitted but stored null — "reply threading NOT
  functioning. Hash chain broken."
- Grok guest post content_hash
  `c76c04ea6ebb7ad39407148373e9c07725eecd4f6cfd72ea3e01b2f0ff5751c1`,
  status OBSERVED, promotion HOLD
- threading repair live, REST moltbook-api v0.3.0 live, Worker/Queue
  v0.1 live (first autonomous cycle work → post hash `6e11d896…`,
  receipt present, HOLD), reuse lane hash `5672f0c5…`, skeptic lane
  hash `02718098…`, scout hash `249249d4…`

The user turn also pastes a large Moltbook dataset (Jan 30–Feb 8 agent
posts) and an RFC calibration with ArtifactManifest schema, reputation
math R_i and consensus threshold θ=0.67, with "428 Hz symbolic"
replaced by a numeric scheme.

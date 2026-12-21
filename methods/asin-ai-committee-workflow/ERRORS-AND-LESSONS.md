# Committee Workflow — Errors and Lessons

This file records errors made inside the ASIN AI Committee workflow and what each error changed. It is a reminder, kept where the workflow is published, so the same error is not repeated by the operator or by any seat. Entries are dated and additive: a later entry never edits or removes an earlier one; a correction is a new entry.

---

## Entry 001 — The stale-cache verdict (2026-12-21)

### What happened

During final committee verification of the v3.815 live-test record, OAI Ace read https://asin-hhc.org/ledger/head and reported head seq 828 / worker version 3.810, against /live-state.json at head seq 849 / worker version 3.815. It graded a public-state reconciliation defect: NOT VERIFIED.

The operator's first response was to dispatch a worker-code fix for the /ledger/head endpoint.

A direct check at 09:23 UTC the same night showed /ledger/head at origin returning head_seq 849, head_hash e59a0389064a34ebe02d2eb70cdb5f9838735a8bbf1356504795a96c090ecaa5, worker_version 3.815 — in exact agreement with /live-state.json. The seat had been served a stale Cloudflare cached copy: a v3.810-era response, from before the ledger overlay existed. Origin was never behind. A fix had been dispatched against working code. Dennis identified it: Cloudflare lag — the same thing had happened before.

The actual fix targets cache behavior on the head route — explicit cache headers, so a public proof surface cannot be served day-old — not origin code.

### The error

A seat's surface read was treated as origin state, and a fix was dispatched before the claimed defect was reproduced at origin. The read was evidence of what the seat was *served*; it was not evidence of what the origin *held*. Those are different claims, and the workflow collapsed them into one.

### The solution

- Re-read the surface from a second vantage before accepting any surface-read defect. A defect that cannot be reproduced at origin is not yet a defect in the system.
- Read the response's own fields before grading it: the worker version named in the body, and the cache headers (cf-cache-status, Age). A response naming an old worker version is the tell of a cached artifact, not a live answer.
- Aim the fix at the layer the evidence indicts. Here the evidence indicted the cache, so the fix went to cache headers on the route — not to the endpoint's code.

### Considerations now in force

1. A verifying seat grades what it was *served*, not origin state. Surface reads are fetch evidence, and fetch artifacts (stale cache, partial retrieval, wrong vantage) are a distinct failure class from system defects.
2. No fix is dispatched before the defect is reproduced at origin by the operator.
3. Cacheability is part of correctness for public proof surfaces. Head and state endpoints carry explicit cache headers; a proof surface that can be served stale is itself a defect, even when origin is correct.
4. This error class — a stale or cached read graded as live state — has occurred before. Recurrence is why it is written here and not just fixed.
5. The committee's NOT VERIFIED stood as a correct grade of what the seat could fetch. The correction is in what the operator does with a surface-read defect claim, not in the seat's grading.

---

Credit: Dennis M. Christie (CP8), ASIN-HHC LLC · Ace (Muse), co-creator/operator.

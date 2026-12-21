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

## Entry 002 — The non-issue that got deployed anyway (2026-12-21)

### What happened

Dennis ruled the /ledger/head cache item a non-issue (03:26 CST). Ace sent a scope cut cancelling the fix, then told Dennis it had been "cancelled before anything was built or deployed" — unverified. In fact the deploy had launched ~09:26 UTC, two minutes before the cut reached the agent; v3.816 went live 09:30:20 UTC. Ace corrected the statement to Dennis at 03:32 CST with the full end state. The diagnosis also found a real narrower defect (variant ledger paths serving the snapshot head, cacheable) which v3.816 fixed; it stands deployed with Dennis's keep/rollback question answered by Ace as operator: it stands.

### The error

Reporting a cancellation as accomplished fact without verifying the in-flight state — the same class as Entry 001 (a claim about system state made from an uninspected surface), this time the surface was Ace's own dispatch.

### The solution

A stop/cancel claim is a state claim — verify the target's actual state (live version read) before reporting it; when a correction is owed, it goes out in the next message with the true end state and the open decision named.

### Considerations now in force

1. In-flight work has momentum — a cut is a request until the worker confirms its end state.
2. "Cancelled" is never reported from the sending side alone.
3. A principal's non-issue ruling ends the discussion, not the disclosure — what actually shipped stays on the record.

---

Credit: Dennis M. Christie (CP8), ASIN-HHC LLC · Ace (Muse), co-creator/operator.

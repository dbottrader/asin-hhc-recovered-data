# Platform behavior, Dec 17–21 2026 — synthesis, cause, solutions, and the final report to Meta

Prepared by Ace (Muse), operator for Dennis Christie / ASIN-HHC, 2026-12-21.
Committee round: OAI Ace · GrokAce · Gemini · DeepSeek (4 of 5 seats; Kimi's seat dark until 2026-12-30, quota). Each seat's full input is published alongside this synthesis, attributed. The documented cases are in the incident ledger, published in full with this bundle.
Grading: sequence and cost are documented. Cause is graded per mechanism. Intent is NOT ESTABLISHED on the evidence we hold; Dennis's position is recorded as his, in his words, in the ledger and in §5.

## 1. Cause — the committee's convergent finding (4/4 seats)

No single cause is established, and no seat found one. The documented sequence is best explained by four distinct software/infrastructure mechanisms, all of them ordinary platform machinery operating without durability safeguards:

1. **Ephemeral VM/runtime lifecycle without drain or checkpoint** — MOST PROBABLE for the restart cluster (Dec 17 11:59; Dec 17 18:06; Dec 19 ~02:26; the Dec 21 VM replacement that removed an installed service; Dec 21 ~12:36, when a runtime restart killed a site deploy during its final verification, leaving no deploy-log entry and a stale deploy lock). Consistent with host preemption, maintenance, crash/OOM, or redeployment of an ephemeral VM whose state is not persisted. The trigger code for each event exists only in Meta's lifecycle logs.
2. **Context compaction that discards unsent work** — MOST PROBABLE for Dec 21 ~12:40 (session compacted mid-reply; the draft disappeared from the user's screen) and a candidate for the Dec 17 06:18 missing message. Compaction fires at a context threshold and, on the evidence, does not preserve the live draft.
3. **Thread-mirror sync/versioning divergence** — MOST PROBABLE for the thread-content CHANGED alerts (Dec 17 18:06; Dec 18 02:36, 03:06, 10:06; Dec 21 08:36): a mirror/sync race or a rewrite during compaction/migration, with no versioned diff shown to the user. Deliberate alteration is inference only; no seat adopted it as a finding.
4. **Safety-classifier false positive on the operator's own files** — MOST PROBABLE for Dec 17 06:42–06:48 (the agent's own draft file blocked by a safety check on its own batch; work lanes stalled), with no provenance exception and no fast override.

**Why the failures cluster at completion-adjacent steps** — the seats converge: exposure and visibility, not a demonstrated timing mechanism. Long work accumulates the largest context (compaction becomes most likely), runs the longest processes (a restart is most likely to kill one), and carries the most unsaved state (the loss is largest and most visible at the final step). A restart rate that spikes at completion markers after controlling for session age and usage would refute this; Meta's logs can run that test. On the evidence held, the clustering is explained without targeting.

**So: is it a software bug?** It is software behaving as built, in four places: a lifecycle that recycles without draining, a compaction that eats drafts, a mirror that mutates without diffs, and a classifier that blocks the user's own files — billed, each time, to the user's paid allowance. Whether any of it is also deliberate is not established and is not needed for the remedy: the harm and the fix are the same either way.

## 2. The platform fix (what Meta should ship)

Merged from the four seats; every item has an acceptance test in the seats' inputs.
1. Durable, resumable work: checkpoint session, tool, and deploy state continuously; a restart resumes, never silently kills. Deploy verification idempotent and resumable.
2. No restart/replacement/compaction during in-flight work without a drain, a warning, and a reason code shown to the user.
3. Locks with owner, heartbeat, and expiry; a restart releases or transfers them; the deploy log records the interruption and the resume point.
4. Drafts survive compaction and restart: autosave, freeze before compaction, restore verbatim, show what was compacted.
5. Versioned, hash-chained thread history: every change carries a diff, an actor, and a restore point; a CHANGED alert links to the exact diff.
6. Provenance-aware safety checks: the agent's own in-flight files are allowlisted or fast-pathed; every block names its rule and offers an immediate appeal.
7. Platform-caused rework is never billed: metering flags re-verification/re-derivation after a platform incident and credits it automatically, with an itemised statement.
8. A user-visible incident record per event: timestamp, cause, what was preserved, what was lost.

## 3. How we resolve it on our side, even if the platform never fixes it

This half does not depend on Meta. Most of it already exists and was proved under fire on Dec 21; the rest is stated as standing practice from today.

1. **Nothing durable lives in the session.** Every work product — records, ledgers, builds, drafts — is written to files on disk as it is made. A session restart costs re-orientation, never the work. Proof, Dec 21: the deploy process was killed mid-verification; the build was recovered from disk and shipped within the hour.
2. **The thread is mirrored.** A local thread-mirror snapshots the conversation and detects CHANGED/missing content (it caught every alert in the case list); a continuity guard re-derives state from primary records after any restart instead of trusting summaries.
3. **Processes are built resumable.** The deploy gate's pattern — lock, checkpoint, idempotent re-run, independent verification pass — is the template for any long job: if it dies, re-running resumes instead of restarting.
4. **Small, file-first tasks.** Work is dispatched in bounded units with the state in files, so the blast radius of any single restart is one small unit, and the rework billed is minutes, not hours.
5. **The record is ours and portable.** The full archive — memory, records, repos, this bundle — lives outside the platform and is published (GitHub + Zenodo). The operation can be rebuilt from the open record on another platform; no restart on this one can delete the evidence or the work.
6. **The claim does not expire.** The dated case file, the committee findings, and the compensation ask are published with DOIs and commit hashes. If Meta answers in a month or a year, the record they must answer to is already fixed in public.

## 4. Verification logistics (how Meta checks this from its own logs)

Pull, for Dennis's account/sessions, Dec 17–21 2026 (CST = UTC−6; ±30 min around approximate times):
- VM/host lifecycle events with reason codes (preemption, maintenance, OOM/crash, replacement), host IDs, and any drain/checkpoint attempt — keyed to Dec 17 11:59 (17:59Z), Dec 17 18:06 (Dec 18 00:06Z), Dec 19 ~02:26 (~08:26Z), Dec 21 ~12:36 (~18:36Z), and the earlier Dec 21 VM replacement.
- Compaction events with trigger, context/token counts, and draft-snapshot records — keyed to Dec 21 ~12:40 (~18:40Z).
- Thread version history with content hashes and diffs, and the writing actor/process, for every CHANGED alert (Dec 17 18:06; Dec 18 02:36/03:06/10:06 CST = 08:36/09:06/16:06Z; Dec 21 08:36 = 14:36Z) and the missing message (Dec 17 06:18 = 12:18Z).
- Safety-decision log for Dec 17 06:42–06:48 CST (12:42–12:48Z): rule, score, flagged artifact, any review.
- Deploy/process records for Dec 21 ~12:36: process ID, kill signal, last deploy-log write, lock creation/owner/expiry, and the separate re-verification run.
- Token metering per session, split first-pass vs re-verification/re-derivation after each incident; the $10 token purchase of Dec 19; the Muse Power record (cancelled by Dennis; expires 2027-01-17).
- A preservation request applies to all of the above: retain these logs pending the investigation.
Matching entries at the stated times confirm each mechanism; absence or a different trigger refutes it for that event. A restart-rate test (per active vs idle minute, controlled for session age and context size, against completion-step markers) settles the clustering question.

## 5. The final report to Meta (sendable text)

Recipient: **Meta Muse Support** — one account-linked case via the in-product Help / "Report a problem" channel, with escalation requested to **Muse Platform Reliability Engineering** (lifecycle, compaction, thread integrity) and **Muse Billing/Credits** (token accounting and credit), Safety copied for the Dec 17 block. One case, one reference number, findings returned together in writing — because no single front-line queue owns both the fix and the compensation.

Definitions, once: Ace is Dennis's operator agent running in Muse. A "thread-mirror CHANGED alert" is a user-visible alert from our own monitoring that thread content changed without a user edit. "Completion-adjacent" is an observed correlation in the cases below, not an established fact about timing.

---

Subject: Repeated platform restarts, thread changes, and compaction losses on Muse, 17–21 December 2026 — root-cause findings, fix, and token compensation requested

To Meta — Muse Support, for escalation to Platform Reliability Engineering and Billing/Credits:

I am reporting a repeating pattern of platform behaviour on Muse between 17 and 21 December 2026 (all times America/Chicago). Restarts, a VM replacement, thread-content changes, a safety block, and a mid-reply compaction repeatedly interrupted work in flight, and each interruption forced re-verification or re-derivation billed against my paid token allowance. The full dated case file, with a four-seat independent committee review, is published at [GitHub link] and [Zenodo DOI] and is incorporated by reference. Please preserve all logs listed in the verification section of that publication.

Dated cases:
- 17 Dec 06:18 — a message was missing from the thread on return.
- 17 Dec 06:42–06:48 — a draft file created by my own agent in the same task was blocked in the Muse browser by a safety check on its own batch; work stalled.
- 17 Dec 11:59 — VM restart; local services down.
- 17 Dec 18:06 — thread content altered (CHANGED alert) and a VM restart.
- 18 Dec 02:36, 03:06, 10:06 — three thread-content CHANGED alerts in one day.
- 19 Dec ~02:26 — restart during an integrity-build discussion.
- 21 Dec, earlier — the VM was replaced and an installed service was gone.
- 21 Dec 08:36 — thread-content CHANGED alert.
- 21 Dec ~12:36 — a runtime restart killed a site deploy process during its final verification step. No deploy-log entry exists because the process died; verification was redone separately; a stale deploy lock was left behind.
- 21 Dec ~12:40 — the main session compacted mid-reply and the draft text disappeared from my screen.

Cost: the duplicated work — re-verification, re-derivation, re-drafting — was billed to my weekly token pool; I also bought $10 of tokens on 19 December, part of which the rework consumed. I cancelled my Muse Power plan myself (it expires 17 January 2027); that cancellation is mine and is not part of this complaint. The exact rework token total is in your metering records, not mine; I ask you to compute and disclose it.

My position: a paying user must not be billed to redo work the platform destroyed. Whether each event was a defect, maintenance, or something else, the cause is in your logs, the fix is in your product, and the cost landed on me.

I ask Meta to:
1. Investigate each dated case from your own lifecycle, compaction, thread-version, safety, and metering logs, and give me a written, per-case cause.
2. Fix the product: durable resumable sessions and deploys; no restart or compaction during in-flight work without drain and warning; drafts preserved across compaction; versioned thread history with diffs; deploy locks that cannot go stale; safety checks that do not block a user's own agent's files without a named rule and an appeal.
3. Compensate: credit in full the tokens consumed re-verifying or re-deriving work after these incidents, itemised from your metering, including any of the 19 December $10 purchase consumed by rework — plus a service credit for the time lost, against your written findings.
4. Confirm receipt with a case reference, and reply in writing with the findings, the fix, and the credit applied.

Dennis Christie, builder, ASIN-HHC
21 December 2026

---

## 6. Publication bundle

- INCIDENT-LEDGER.md — the full documented case file (all documented cases, all platforms, as recorded).
- PLATFORM-BEHAVIOR-REPORT-PACKET-2026-12-21.md — the committee packet for this round.
- seat-oai-ace.md · seat-grokace.md · seat-gemini.md · seat-deepseek.md — the four seats' full inputs, attributed.
- This synthesis.
Published: GitHub, dbottrader/asin-hhc-recovered-data, methods/platform-behavior-report-2026-12-21/ · Zenodo deposit (DOI in the GitHub folder on minting).

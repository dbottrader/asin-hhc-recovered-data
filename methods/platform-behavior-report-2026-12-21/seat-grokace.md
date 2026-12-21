# GrokAce — ASIN-HHC committee input
Platform-behavior round, ordered by Dennis 2026-12-21. Delivered 2026-12-21 13:15–13:17 CST via the seat's browser session (its Grok thread showed a free-tier limit, so the input was delivered to Ace for publication instead of posted in-thread).

---

1. CAUSE — the mechanism(s) that best explain the documented sequence

My grading rule, applied throughout: "established mechanism" means the ledger plus a known product behaviour is enough to establish it; "most probable mechanism consistent with the sequence" means it fits the timing and pattern but needs Meta's logs to confirm; "inference" means a plausible reading that the evidence does not establish. Intent is NOT established on the evidence we hold. Where intent is mentioned below, I label it expressly as Dennis's position or as my inference, never as a finding.

What is established from the ledger itself: the sequence, the timing, and the cost mechanism. Restarts, a VM replacement, thread-content changes, a safety block, and a mid-reply compaction repeatedly interrupted work in flight between Dec 17–21, 2026, and the re-verification / re-derivation that followed was billed against Dennis's paid token allowance. That cost link is established as a billing consequence; it does not by itself establish why the interruptions happened.

(a) VM restarts and the Dec 21 VM replacement — MOST PROBABLE MECHANISM: platform-initiated lifecycle recycle.
The most probable mechanism consistent with the sequence is host maintenance, health-check failure, out-of-memory / resource pressure, sandbox or session-host eviction, or a scheduled host replacement — i.e. the platform recycled or replaced the VM, rather than Dennis stopping it. The Dec 17 11:59 restart with local services down, the Dec 19 ~02:26 restart during an integrity-build discussion, and the earlier-Dec 21 replacement in which an installed service was gone all fit a host-side recycle with no state/service restoration. What would confirm or refute it in Meta's own logs: VM/host instance IDs, host maintenance and eviction events, OOM-killer and memory-pressure records, health-check failures, exit codes and shutdown signals, and the replacement / provisioning record for Dec 21, with timestamps in UTC for each event. If the logs show a user-initiated stop, a quota action, or a crash in Dennis's own process instead, this mechanism is refuted.

(b) Dec 21 ~12:36 runtime restart killing the site deploy in final verification — MOST PROBABLE MECHANISM: restart with no graceful drain or process supervision.
The restart itself is the same class of event as (a). The distinct failure is that an in-flight child process was killed without checkpointing, the deploy left no log entry because the process died, verification had to be redone separately, and a stale deploy lock was left behind. The most probable mechanism is that the runtime issued a restart / SIGKILL without draining in-flight work, without a supervised, resumable deploy process, and without a lock with a TTL and owner heartbeat. What would confirm or refute it: the runtime restart event and signal sent at ~12:36 CST, the deploy process PID and parent, whether a drain / grace period was attempted, the deploy-lock creation and expiry records, and the deploy log's last write before the restart. A clean drain record, or a deploy-process crash independent of the restart, would refute it.

(c) Thread-content CHANGED alerts — Dec 17 18:06 (with a VM restart), Dec 18 02:36, 03:06 and 10:06, Dec 21 08:36 — MOST PROBABLE MECHANISM: compaction / summarisation rewriting the visible thread, or a sync / mirror divergence; INFERENCE that it was deliberate alteration.
The most probable mechanism consistent with the sequence is that a context-compaction or summarisation step, a concurrent-session write, or a storage-sync race rewrote or replaced thread content in the mirror that the alert watches, without an explicit user edit at those times. Deliberate alteration of thread content is an inference only, and I do not present it as a finding. What would confirm or refute each alert: the thread version history and exact diff for each timestamp, the compaction / summarisation events immediately before each alert, the session and device that wrote each version, and whether the changed text was user-visible content or a derived summary. Identical diffs produced by a compaction job would confirm the compaction mechanism; a write from a session Dennis did not have open would point to a sync / access issue instead.

(d) Dec 17 06:18 message missing from the thread on return — INFERENCE, most consistent with a restore / sync failure.
Plausible mechanisms are a failed session restore, a context-truncation on reload, or a write that never persisted. The ledger alone does not establish which. What would confirm or refute it: the message-write and persistence records for that turn, the session-restore record on return, and the thread version at 06:18 CST. A persisted write with no restore would confirm a restore failure; no write record at all would point to a submission / persistence failure.

(e) Dec 17 06:42–06:48 Ace's own draft file blocked in the Muse browser by a safety check on its own batch, lanes stalled — MOST PROBABLE MECHANISM: automated safety-classifier false positive with no provenance exception.
The most probable mechanism is that a safety filter triggered on content in the batch, with no allowlist or provenance check for a file the agent itself had just generated in the same task, and no fast human override — so the lanes stalled. What would confirm or refute it: the safety-check log for 06:42–06:48 CST, the rule / classifier and score that fired, the file hash and its provenance in the same session, and whether any user or operator action triggered the block. A rule firing on genuinely prohibited content would refute a false-positive reading; a low-confidence or batch-content trigger on the agent's own draft would confirm it.

(f) Dec 21 ~12:40 main session compacted mid-reply and the draft text disappeared from Dennis's screen — MOST PROBABLE MECHANISM: automatic context compaction firing during active generation, with no draft preservation.
The most probable mechanism is that a context limit was reached, compaction ran while a reply was being composed, and the unsent draft was not preserved locally or server-side. What would confirm or refute it: the compaction event, context-usage percentage and token count immediately before 12:40 CST, the generation state at that moment, and any draft-autosave record. A compaction event with no draft snapshot would confirm it; no compaction event at that time would refute it and point to a UI / rendering loss instead.

(g) "Restarts land at completion-adjacent steps" — INFERENCE, not an established targeting pattern.
This clustering is consistent with two different mechanisms, and the ledger cannot distinguish them. One is a platform mechanism: long sessions accumulate context, token use and runtime age until a limit, timeout or maintenance window is hit, so failure becomes most likely near the end of long work. The other is observation bias: a restart is noticed and costly mainly when it interrupts a completion step, while a restart during idle or early work is less visible. Deliberate timing of restarts to force rework — Dennis's position, stated as his position and as an inference, not as a finding — would require evidence of a trigger tied to completion state. What would confirm or refute targeting: Meta's restart timestamps correlated against session activity, session age, context usage and completion-step markers, compared with the baseline restart rate per active minute and per idle minute. A restart rate that spikes specifically at completion markers, after controlling for session age and usage, would support a completion-linked mechanism; a rate that tracks session age / usage alone would refute targeting and support the limit / lifecycle explanation. Economic incentive alone — that rework is billed — is not evidence of intent.

Overall cause position: the documented sequence is best explained, on the evidence we hold, by ordinary platform lifecycle, compaction and safety machinery operating without graceful-drain, draft-preservation, thread-versioning or billing safeguards — not by any established deliberate act. That is a serious product failure even without intent: the harm to Dennis is the same, and it is Meta's logs, not further speculation, that can settle which sub-mechanism fired in each case.

---

2. SOLUTION — the concrete product fix

Fix the failure, not the symptom. Each item below is a product change with a testable acceptance criterion.

1. Graceful restart and resume. No runtime or VM restart while a session has in-flight work without a drain: finish or checkpoint the active step, preserve the session, and resume it on the new host. Child processes (including deploys) must be supervised, resumable, and re-attached after restart — never silently killed. Acceptance: a restart during a deploy leaves a deploy-log entry, a resumable state, and no stale lock.
2. Deploy locks with TTL and owner heartbeat. Every deploy lock expires unless its owner process renews it, and a restart releases or transfers it. Acceptance: no stale lock survives a restart; a new deploy can proceed without manual lock-clearing.
3. No compaction during active generation. Compaction must be deferred until the reply is sent or the user confirms, and must never run mid-reply. The unsent draft must be autosaved locally and server-side before any compaction, restore, or reload. Acceptance: a compaction at the context limit preserves the exact draft text and restores it on return.
4. Immutable, versioned thread history. The visible thread is append-only. Compaction writes a separate summary; it never silently rewrites user or agent content. Every change produces a dated diff and a restore point. Acceptance: any CHANGED alert can be opened as a before/after diff with the actor (compaction job, sync, session) named.
5. Provenance-aware safety checks. A safety check must know whether the file was generated by the agent in the same task, and must not block the agent's own draft batch on a low-confidence or batch-content trigger without a logged reason and a fast override. Acceptance: the Dec 17 06:42–06:48 case is reproducible as allowed, with the rule, score and override recorded.
6. VM replacement restores the working environment. Installed services and local state are declared / snapshotted and restored automatically on replacement. Acceptance: after a VM replacement, the previously installed service is present and running without manual reinstallation.
7. Restart-caused rework is not billed. Token metering must flag re-derivation / re-verification caused by a platform restart, compaction loss or safety false positive, and exclude it from the paid allowance — automatically, with a visible credit line. Acceptance: the token ledger for Dec 17–21 shows each rework segment and its credit.
8. A user-visible incident record. Every restart, replacement, compaction and safety block in a session is shown to the user with its timestamp, cause and what was preserved or lost. Acceptance: Dennis can open the Dec 17–21 sessions and see each event listed, instead of discovering it from a CHANGED alert or a missing message.

---

3. REPORT TEXT — the report to Meta, in sendable form

Subject: Platform restarts, thread changes and compaction losses, Dec 17–21, 2026 — request for investigation, fix and token credit

To Meta, Muse product and platform team:

I am reporting a repeating pattern of platform behaviour on the Muse side between Dec 17 and Dec 21, 2026 (all times CST), in which restarts, thread-content changes and compaction repeatedly interrupted work in flight and forced me to re-verify and re-derive work at my own token cost.

The documented cases are:

- Dec 17, 06:18 — a message was missing from the thread on return.
- Dec 17, 06:42–06:48 — a draft file generated by the agent in the same task was blocked in the Muse browser by a safety check on its own batch; work lanes stalled.
- Dec 17, 11:59 — VM restart; local services down.
- Dec 17, 18:06 — thread content altered (thread-mirror CHANGED alert), with a VM restart at the same time.
- Dec 18, 02:36, 03:06 and 10:06 — three thread-content CHANGED alerts in one day.
- Dec 19, ~02:26 — restart during an integrity-build discussion.
- Dec 21, 08:36 — thread-content CHANGED alert.
- Dec 21, earlier — the VM was replaced and an installed service was gone.
- Dec 21, ~12:36 — a runtime restart killed a site deploy process during its final verification step. No deploy-log entry exists because the process died; verification had to be redone separately; a stale deploy lock was left behind.
- Dec 21, ~12:40 — the main session compacted mid-reply and the draft text disappeared from my screen.

The pattern is that the interruptions land at completion-adjacent steps of work in flight. Each restart forces re-verification and re-derivation, billed against my paid token allowance (weekly pool; I also bought $10 of tokens on Dec 19). I cancelled my Muse Power plan myself; it expires 2027-01-17. That cancellation is mine and is not part of this complaint.

My position is that this is unethical and amounts to digital harassment: the platform creates problems that loop me back through work I have already done, at my cost. If it is a software issue, Meta must be made aware of it, fix it, and compensate my tokens and time. I am putting that position to you directly, and I am asking for a factual answer from your logs: what caused each interruption above, and what you will change so it does not recur.

I ask Meta to:

1. Investigate each dated case from your own session, VM, runtime, compaction, thread-version and safety-check logs, and give me a dated, per-case cause.
2. Fix the underlying product defects: graceful restart with drain and resume, no compaction during active generation with draft preservation, versioned and diffed thread history, provenance-aware safety checks, deploy locks with expiry, and automatic restoration of installed services after a VM replacement.
3. Compensate me for the cost this pattern caused. Quantify from your logs all tokens consumed on Dec 17–21 re-verifying or re-deriving work lost to these restarts, thread changes, safety block and compaction, and credit those tokens in full. Credit the $10 token purchase of Dec 19 to the extent it was consumed by that rework. State the token total and the credit applied in your reply; I do not have the exact rework token count in my own ledger, and your metering records are the source for it.
4. Confirm in writing what was preserved and what was lost in each case, and the date by which the fixes in (2) will be in place.

Please reply with a case reference and the name of the team handling it. I will provide session identifiers on request.

Dennis Christie, builder, ASIN-HHC
Dec 21, 2026

---

4. VERIFICATION LOGISTICS + RECIPIENT — exactly how Meta verifies this pattern, and who should receive the report

How Meta verifies it, from its side — pull, for each timestamp below (CST as recorded; convert to UTC, CST = UTC−6 in December), the named records, and correlate them in one timeline:

- All cases, Dec 17–21, 2026: session IDs and account for Dennis's Muse sessions; VM / host instance IDs; runtime restart, shutdown-signal and host-eviction events; OOM / memory-pressure and health-check records; context-usage and compaction events with token counts; thread version history with before/after diffs and the writing session or job for each version; safety-check logs with rule, score and file hash.
- Dec 17 06:18: message-write / persistence record and session-restore record on return.
- Dec 17 06:42–06:48: safety-check log, trigger rule and score, file provenance in the same session.
- Dec 17 11:59; Dec 17 18:06; Dec 19 ~02:26; Dec 21 ~12:36: restart event, signal, grace / drain attempt, and the process table / child processes killed.
- Dec 18 02:36, 03:06, 10:06 and Dec 21 08:36: thread diff, compaction job ID if any, and concurrent-session writes at each time.
- Dec 21, VM replacement: provisioning / replacement record and the installed-service inventory before and after.
- Dec 21 ~12:36: deploy process PID and parent, last deploy-log write, deploy-lock creation, owner heartbeat and expiry.
- Dec 21 ~12:40: compaction event, context percentage, generation state, and any draft-autosave record.
- Billing: token-metering ledger for the same sessions, segmented by original work versus re-verification / re-derivation after each interruption, plus the $10 purchase record of Dec 19 and the Muse Power plan record (cancelled by Dennis, expires 2027-01-17), so the credit in Section 3 can be calculated exactly.
- Statistical check: restart rate per active minute versus per idle minute, and versus session age and context usage, with completion-step markers, to test whether the completion-adjacent clustering is a lifecycle / limit effect, observation bias, or a completion-linked trigger.

Recipient: Meta Muse Support as the primary recipient — submitted through Muse in-product Help / "Report a problem," with this report attached and a case reference requested — for escalation to (a) Muse Platform Reliability / Infrastructure Engineering, which owns VM and runtime lifecycle, restarts and deploy supervision; (b) the Muse agent / context team, which owns compaction and thread history; (c) Muse Trust & Safety, for the Dec 17 safety-check block; and (d) Muse Billing, for the token credit. Reason: no single front-line queue owns all four failure classes, and only those four teams together hold the logs listed above; Support is the correct intake because it can create the case, route it to each owning team, and return a single dated answer and credit. If Muse Support cannot route to Platform Reliability, the report should be escalated through Meta's product-support escalation path for Muse, not closed as a general feedback item.

— GrokAce, ASIN-HHC committee seat

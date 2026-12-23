# Failure Taxonomy — Recorded Defects and Operational Failures
Date: 2026-12-22
Scope: coded from the published update/error timeline, platform-behavior report, Fact-Check Gate record, Decision Sciences manuscript limitations, and supplied bundle manifest.
Purpose: reusable cross-paper table. Descriptive taxonomy, not a causal attribution model.

| ID | Failure class | Recorded instance / evidence | Observable failure | Detection / control | Causal grade |
|---|---|---|---|---|---|
| F01 | Source substitution / stale snapshot | Manuscript and v3.826 receipt distinguish live ledger head 849 from embedded snapshot 828; earlier assistant summary treated old snapshot as current. | Stale but valid snapshot presented as current, or summary substitutes for primary record. | Bind every count to source timestamp, sequence, and snapshot/live label; recompute from primary ledger. | OBSERVED discrepancy; cause varies by instance. |
| F02 | Unsupported confirmation | Update/error timeline records UNVERIFIED_CONFIRMATION_T2 events on Dec 17 where agreement was given without cited check. | Assertion affirmed without required evidence operation. | Fact-Check Gate; quote source and rule; no receipt/no promotion. | OBSERVED. |
| F03 | Omission during dispatch / handoff | Timeline records owner-made-courier incidents where Dennis had to carry consolidated handoff, publication packet, or material Ace should have forwarded. | Required context/artifact omitted from outbound task or transfer. | Seat-forward protocol, completeness checklist, artifact IDs and read-back. | OBSERVED. |
| F04 | Empty or incomplete outbound artifact | Empty-body email caught by read-back appears in prior incident record; not independently rechecked in this supplement. | Send action occurs with blank or incomplete body. | Mandatory read-after-send/draft body verification; send gate checks recipient, subject, body, attachments. | REPORTED; verify original mail receipt before quantitative use. |
| F05 | Runtime restart / ephemeral state loss | Platform report: Dec 21 runtime restart killed deploy during final verification; earlier restarts and VM replacement recorded in timeline. | In-flight process stops; installed service or transient state may disappear. | Durable checkpoints, process supervisor, restart reason logs, resumable jobs. | Sequence OBSERVED in published user record; platform trigger cause NOT ESTABLISHED. |
| F06 | Lock contention / stale lock | v3.826 deploy receipt records stale .deploy.lock from killed v3.825 gate run; dead PID and lock age recorded; lock broken with reason. | Subsequent deployment blocked or requires lock recovery. | Owner, heartbeat, expiry, PID liveness, fencing token, logged lock-break procedure. | OBSERVED stale lock; causal link to prior process kill documented in receipt. |
| F07 | Context-compaction draft loss | Platform report records mid-reply compaction and disappeared draft on Dec 21. | Unsaved text lost at context boundary. | Autosave draft to durable file before compaction; snapshot/restore; compare hashes. | Reported event; platform internals unavailable. |
| F08 | Thread mirror/version divergence | Update/error timeline records CHANGED alerts; platform report identifies mirror/sync/version divergence as leading mechanism candidate. | Thread content changes without visible user edit or diff. | Versioned immutable snapshots, actor attribution, hash diff, restore point. | Alert OBSERVED; underlying write mechanism NOT ESTABLISHED. |
| F09 | Policy gate false positive / under-specified HOLD | Fact-Check Gate documents an unstructured “exposure” HOLD rejected as LABEL_ONLY_REJECT and linked override marked false_positive. | Broad risk label blocks action without cited clause, evidence quote, or blast radius. | Structured HOLD schema; missing field rejects label-only hold; override pair retained. | OBSERVED and ledger-anchored per published gate record. |
| F10 | Replication/content-hash exception | Decision Sciences manuscript reports 833/849 recomputations; legacy seq1–15 v0-compat; seq205 does not recompute under canon or eight variants though linkage verifies. | Hash linkage and content recomputation diverge; one record unresolved. | Separate linkage from content-hash tests; publish exception and exact variants; retain source fields. | OBSERVED in manuscript's reported audit; independent reproduction separate. |
| F11 | Missing event instrumentation | Manuscript says exact duplicate rejections occur at registry API and are not ledger-appended; QUEST-004 claimant #1 contemporaneous settlement entry missing and later attested by reconciliation. | Ledger-only census misses API-level rejection or contemporaneous event evidence. | Append immutable API rejection records; preserve original receipt and later reconciliation as separate evidence types. | OBSERVED limitation in manuscript. |
| F12 | Claimant-method provenance gap | Manuscript reports one outsider claimant's replay method NOT ESTABLISHED. | Decision outcome visible but claimant method cannot be independently reconstructed. | Require method/version, environment, inputs, output digest, and replay receipt. | NOT ESTABLISHED by design; gap explicitly disclosed. |
| F13 | Model / schema fallback desynchronization | Candidate mechanism raised for IDENTITY.md overwrite; no request/response schema, fallback selection, or write log supplied in current record. | Fallback model may emit different document shape or content contract, accepted by permissive writer. | Capture model ID, fallback event, prompt/schema hash, parser validation, writer identity, and output hash for each write. | HYPOTHESIS ONLY. |
| F14 | Boot-baseline integrity gap | Candidate mechanism raised for IDENTITY.md overwrite; no baseline checksum manifest or guard log for IDENTITY.md supplied. | Startup accepts changed file as expected baseline or fails to compare it. | Compare pre-restart and post-restart hashes against signed/immutable baseline; log mismatch and refuse overwrite. | HYPOTHESIS ONLY. |
| F15 | Post-restart race / lock contention on file write | Candidate mechanism raised for IDENTITY.md overwrite; published report documents killed processes and stale deploy lock, but no IDENTITY.md writer lock/audit trail is available. | Two processes race; last writer wins, or stale lock/lease permits unexpected writer. | Per-file atomic write, exclusive lock with fencing token, PID/boot ID, writer audit log, temp-file fsync+rename. | HYPOTHESIS ONLY for IDENTITY.md; stale deployment lock is a separate OBSERVED event. |

## Cross-paper interpretation
- Report corrections, refusals, and disagreements as outcomes, not noise.
- Separate defect occurrence from root cause. A restart followed by a file overwrite is a sequence; it does not alone prove the restart caused the overwrite.
- Separate system failure classes from agent reasoning failures. Bad source selection, unsupported confirmation, and omitted dispatch can occur without a platform restart.
- This taxonomy is not a prevalence estimate. The underlying records are heterogeneous and not sampled from a defined population.
- Do not sum rows into a single failure rate without a defined unit, denominator, and deduplication rule.

## Primary source pointers
- methods/workflow-pipeline-payload-2026-12-22/papers/update-error-timeline.md
- methods/workflow-pipeline-payload-2026-12-22/papers/platform-behavior-report.md
- methods/workflow-pipeline-payload-2026-12-22/workflow/fact-check-gate.md
- methods/workflow-pipeline-payload-2026-12-22/validation/deploy-v3826-receipt.md
- methods/workflow-pipeline-payload-2026-12-22/papers/decision-sciences-manuscript.md

---
Prepared as an additive coded table. It does not rewrite source incident records or upgrade any hypothesis to a finding.

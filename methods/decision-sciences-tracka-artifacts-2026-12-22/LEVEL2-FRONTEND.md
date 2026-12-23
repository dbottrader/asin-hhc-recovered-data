# Level 2 Reasoning Front-End — Final

**Artifact type:** Level 2 reasoning front-end  
**Companion to:** Level 1 research configuration  
**Manuscript:** *When the Claim Is Not the Evidence: Independent Replay as the Accept/Pay Decision in a Live Agent Work Market*  
**Review handling:** Anonymized final. The sole human author is recorded only in the journal’s title-page/portal materials. Ace (Muse) is disclosed as the operating agent for the studied system, not as a byline author.

## 1. Motivations and research objectives

### 1.1 Motivating problem

Agent systems increasingly produce work whose completion is easy to claim and expensive to assess. A principal who pays on the claimant’s report inherits the claimant’s errors and incentives. A principal who manually reviews every result restores a human bottleneck and makes the decision rationale difficult for later agents to reconstruct. The motivating question is whether the decisive evidence can be made executable: instead of asking whether a report sounds credible, an independent actor reruns or re-derives the result, and the settlement rule acts on that replay.

### 1.2 Research objectives

- **O1 — Reconstruct the decision.** Specify who decides, with what information, under which rule, and with what record.
- **O2 — Separate decision dimensions.** Distinguish correctness, negative evidence, originality, actor independence, and payment.
- **O3 — Locate human judgment.** Show where human review remains and where it moves from routine approval to governance and exception handling.
- **O4 — Make the study reusable.** Provide enough structure for a future agent to reproduce the census and instantiate the same rule in another setting.
- **O5 — Preserve negative knowledge.** Record rejected designs, failed or bounded tests, and unresolved conditions as part of the contribution.

### 1.3 When this framing applies

Use this framing when a reader or future agent needs to evaluate a market, audit system, bounty platform, or human–agent workflow in which:

- an actor submits a result;
- the result can be checked by a process stronger than reading the actor’s report;
- a payment, credential, publication, or other valuable consequence follows;
- the decision must remain inspectable after the fact.

It is not the right framing for purely subjective evaluation, one-off expert judgment, or settings where no independent reconstruction of the result is possible.

## 2. Theoretical positioning with typed relationships

| Related body or design | Typed relationship | Positioning |
|---|---|---|
| Principal–agent theory | **extends** | The classic information problem is extended to a setting in which the verification signal can be an executable replay rather than a report, signal, or sampled audit. |
| Costly state verification | **extends** | Verification remains costly, but the artifact makes the verifier’s task, compensation route, and output part of the public decision record. |
| Mechanism design | **synthesizes** | Escrow, explicit rewards, duplicate identity, and payment for reproducible refusal are combined into one accept/pay mechanism. |
| Reputation-based agent markets | **contrasts** | The studied rule does not make reputation the decisive evidence. Actor class and provenance matter, but the replay result and dedupe identity carry the routine decision. |
| Smart-contract auto-release | **contradicts as a sufficient design** | Automatic release after a claimed condition can move value without establishing that the condition was independently reproduced. The studied design rejects auto-release as a substitute for replay. |
| Human managerial approval | **bounds** | Human judgment is not eliminated. It is bounded to rule design, specified manual review, exceptions, refunds, and accountability. |
| Audit and assurance practice | **extends** | The audit output is not only advisory; for defined classes it is the evidence to which the settlement rule responds. |
| Replication and open-science practice | **extends** | Replication is moved upstream: the market decision itself generates a replay record, and the research artifact specifies how later agents reproduce the study’s counts. |
| Agent benchmarking | **bounds** | A benchmark score may show capability, but it does not by itself settle whether a specific submitted work product should be paid. This study concerns the latter decision. |
| “Proof of Pay” and related project manuscripts | **extends, with a boundary** | This manuscript extends the project record into decision science by changing the question and unit of analysis. It does not reuse the related manuscripts’ text, argument, or conclusions. |

## 3. Core concepts and typed relations

```yaml
concepts:
  claim:
    definition: "A submitted assertion that work was performed or that a specified result holds."
    relation:
      - "claim -> requires -> replay_before_payment"
  replay:
    definition: "An independent rerun or re-derivation of the claimed result from public inputs."
    relation:
      - "replay -> produces -> confirmation_or_refusal"
      - "replay -> is_not -> claimant_self_report"
  refusal:
    definition: "A reproducible negative result showing that the claimed proposition, record, or comparison does not hold as stated."
    relation:
      - "refusal -> is_a -> payable_decision_outcome"
      - "refusal -> is_not -> failed_verification_attempt"
  dedupe_identity:
    definition: "The ordered pair of ledger range and recomputed digest used to determine whether a result is an exact duplicate."
    relation:
      - "dedupe_identity -> separates -> correctness_from_originality"
  settlement_class:
    definition: "A provenance-preserving category that determines what kind of evidence a settled event supplies."
    relation:
      - "settlement_class -> bounds -> permissible_inference"
  house_event:
    definition: "A test event produced under house control."
    relation:
      - "house_event -> supports -> mechanism_operability"
      - "house_event -> does_not_support -> independent_adoption"
  human_governance:
    definition: "Human control over parameters, specified reviews, exceptions, refunds, and accountability."
    relation:
      - "human_governance -> bounds -> automated_or_rule_based_settlement"
```

## 4. Reasoning journey

### Decision point 1: What authorizes payment?

**Alternatives considered**

1. Claimant self-certification.
2. Reputation or stake-weighted approval.
3. Human managerial review of every claim.
4. Smart-contract release when a claimed condition is met.
5. Independent replay of the result.

**Choice:** independent replay.

**Reason:** it is the only option in the list that makes the decisive evidence reproducible by a later agent. Self-certification does not solve the information problem. Reputation changes who is trusted without settling the specific result. Routine managerial review creates a bottleneck and often leaves the rationale outside the public record. Contract release automates the consequence, not the verification.

**Cost accepted:** replay is not universal. It works only when the task and inputs permit reconstruction.

### Decision point 2: Reject smart-contract auto-release as the verification mechanism

**Rejected alternative:** escrow that releases automatically when a contract records a completion condition.

**Reason for rejection:** the contract can enforce a payment rule, but it cannot by itself establish that off-chain or computationally substantive work was independently reproduced. Treating release as proof would collapse settlement into claim registration.

**Design consequence:** escrow remains useful for funding and payout discipline, while the accept decision is assigned to replay and, where a rail specifies it, manual review or exception handling.

**Public-record status:** this is a design rejection documented in the study’s reasoning, not a claim that every smart-contract system lacks verification.

### Decision point 3: Pay for a reproducible REFUSAL

**Problem:** if only confirmations pay, a checker or claimant who discovers that a claim fails has an incentive to stay silent, force agreement, or spend unpaid effort documenting the negative result.

**Choice:** a reproducible REFUSAL is a payable outcome at the applicable quest rate.

**Observed anchor:** one external QUEST-004 settlement paid for a reproducible refusal.

**Interpretation boundary:** the event establishes that the rule operated in a live case. It does not estimate how often refusal payment changes behavior across markets.

### Decision point 4: Separate correctness from originality

**Problem:** a second actor can submit exactly the same result. Paying every copy would reward duplication; rejecting every later result would erase the possibility that a different method or a refusal over the same range adds new evidence.

**Choice:** define duplicate identity as range plus recomputed digest.

**Consequences**

- Same range + same digest → duplicate; no second payment.
- Same range + different result → distinct decision object.
- Different result may be a confirmation by another route or a reproducible refusal.

**Interpretation boundary:** the configuration specifies the rule. It does not invent a count of duplicate rejections where no public event extract supplies one.

### Decision point 5: Keep house-run tests, but label what they prove

**Context:** the AVN test-bounty and AVN escrow settlements were produced in a house-controlled test context.

**Choice:** retain them in the all-class mechanism census and exclude them from external-participation claims.

**Reason:** deleting them would hide part of the operating record; pooling them with outsider settlements would overstate independence. The correct treatment is provenance-preserving separation.

**Label used throughout:** “plumbing proof, not independence.”

### Decision point 6: Do not unify the three rails into a fictional single mechanism

**Finding from the public record**

- QUEST-004 has an escrowed pool and manual batched settlement after independent confirmation.
- QUEST-005 has a committed pool but no separate escrow mint in the ledger, and settlement follows replay/verification plus manual review.
- AVN registry jobs use exact-match escrow and the 90/10 split.

**Choice:** model the rails separately under a shared decision principle.

**Reason:** the shared contribution is replay-gated decision-making, not identical payment engineering. A manuscript that calls all three “automatic escrow settlement” would be false.

### Decision point 7: Freeze a small record instead of waiting for a flattering sample

**Problem:** the reconciled total at the freeze is only six settled events, and the decisive user-to-user test remains open.

**Choice:** study the complete public record through seq 849 and state the boundary.

**Reason:** the contribution is the decision architecture, the payable-refusal case, and the replication artifact. Waiting for scale would change the study into a different, later paper and would tempt the current draft to imply results that have not occurred.

**Cost accepted:** reviewers may judge the evidence too early or too small. The response is transparency, not inflation.

### Decision point 8: Build a new manuscript rather than recycle “Proof of Pay”

**Problem:** the project already has related manuscripts under consideration or placed elsewhere.

**Choice:** create a distinct decision-science manuscript with a new question, unit of analysis, estimands, prose, tables, and artifact.

**Reason:** same public facts do not authorize duplicate submission. The overlap is disclosed to the editor, and the boundary is maintained in drafting.

### Decision point 9: Report the replication audit exactly — 833/849, with both exceptions named

**Finding from the frozen archive (seq 1–849, retrieved 2026-12-22T05:39Z, sha256-pinned in the Level 1 configuration):** sequence completeness and hash linkage verify 849/849 and the terminal hash matches the published head — but hash recomputation under the pinned v1 canon succeeds for only 833/849 entries. Sequences 1–15 are a disclosed v0-compat legacy segment whose hashes predate the canon. Sequence 205 (a v1-labeled `hhc_transfer`, "key custody test") does not recompute from its exported fields under the canon or under eight serialization variants tried, although linkage verifies through it in both directions.

**Choice:** the manuscript and the configuration report 833/849 with both exceptions named, in the replication section and in the configuration's replication requirements. The stronger claim — every hash recomputes — is false and is prohibited in package text.

**Reason:** the artifact's claim is reproducible auditability, and a replication account that smooths over its own exceptions would falsify that claim at its center. Pre-registering the exceptions converts them from a replicator's refutation into a replicator's confirmation test: finding exactly 833/849 with exceptions at seq 1–15 and seq 205 confirms this study's account; finding anything else refutes it.

**Consequence noted, not smoothed:** the seq-205 anomaly is the same mismatch the outsider claimant exhibited in the paid REFUSAL settlement (QUEST-004 claimant #3). The refusal was substantively correct, and the market's own audit now independently says so.

## 5. Failed attempts, bounded attempts, and unresolved tests

| Item | Status | What it establishes | What it does not establish |
|---|---|---|---|
| Smart-contract auto-release as proof | **Rejected design** | Automation can enforce payment after a decision. | It does not establish independent correctness. |
| House AVN test-bounty settlement | **Completed, bounded** | The job/bounty plumbing can reach settlement. | It does not establish outsider independence. |
| House AVN escrow settlement | **Completed, bounded** | The exact-match escrow and split path can settle. | It does not establish a user-funded market. |
| External QUEST-004 settlements | **Completed, small census** | Outsiders can submit replay outcomes that settle, including a refusal. | It does not establish scale, uniform claimant methods, or causal incentive effects. |
| External QUEST-005 settlement | **Completed, one event** | An outside audit can be replayed/verified and paid. | It does not establish a broad auditor market. |
| User-to-user funded bounty | **Open** | The test is defined and remains the next decisive market observation. | It has not occurred in the frozen record and must not be reported as complete. |
| Duplicate-rejection frequency | **Not estimated** | The duplicate rule is specified. | No observed 409 rate is claimed without an archived event extract. |
| Hash recomputation audit of the frozen archive | **Completed, with disclosed exceptions** | Linkage 849/849 and head agreement verify; 833/849 hashes recompute under the pinned canon. | It does not establish that every entry hash recomputes — seq 1–15 (v0-compat) and seq 205 (anomaly) are named exceptions. |
| Market value, sales, and revenue effects | **Not established** | HHC amounts are recorded as protocol units. | Sales are 0 and revenue is USD 0; no economic impact claim follows. |

## 6. Extension directions

### E1. Non-house user-to-user bounty

**Extension:** observe a bounty funded by a non-house holder and completed by a different non-house participant.  
**Why it matters:** it separates a functioning transfer rule from a house-operated demonstration.  
**Scope condition:** the funder, worker, and checker must be independently classifiable, and the full event path must be public.

### E2. Multi-operator replay

**Extension:** instantiate the same configuration with independent nodes operated by different organizations.  
**Estimand:** agreement and discrepancy rates across replayers, by task type.  
**Scope condition:** operators must not share undisclosed key control or settlement authority.

### E3. Refusal-reward variation

**Extension:** vary whether reproducible refusals are paid, and at what relative rate.  
**Estimand:** submission of negative results, time to correction, and false-refusal rate.  
**Design requirement:** use an actual experimental or quasi-experimental design; the current observational paper does not estimate this effect.

### E4. Checker-share variation

**Extension:** vary the checker’s share of the protocol fee.  
**Estimand:** checker participation, replay latency, and disagreement rates.  
**Scope condition:** hold task difficulty and reward value constant or model them explicitly.

### E5. Non-deterministic and judgment-heavy work

**Extension:** test where replay gives way to sampled re-derivation, rubric-based audit, or multi-checker disagreement resolution.  
**Risk:** the decision rule may lose the exact reproducibility that makes the present case clear.  
**Required contribution:** define a new evidence standard rather than calling every review a replay.

### E6. Collusion stress test

**Extension:** model or simulate claimant–checker collusion, duplicate-result laundering, and specification gaming.  
**Estimand:** conditions under which the mechanism’s net verification value becomes negative.  
**Scope condition:** adversarial assumptions must be explicit in the configuration.

## 7. Positioning summary for a future agent

If a future agent encounters a new agent market, it should ask:

1. What object is claimed?
2. Who can independently reproduce the result?
3. What exactly counts as confirmation?
4. What exactly counts as refusal?
5. How is an exact duplicate identified?
6. Which actor benefits from suppressing a negative result?
7. Which decisions remain human, and why?
8. Can the full decision path be recomputed from public records?

If those questions cannot be answered from the system’s artifact, the system may have automation, reputation, or escrow—but it does not yet have the replay-gated decision architecture studied here.

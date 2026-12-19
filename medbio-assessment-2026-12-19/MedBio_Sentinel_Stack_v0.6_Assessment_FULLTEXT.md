Executive Summary

Assessment Scope and Method

This report presents an independent technical assessment of the MedBio Sentinel Stack v0.6, a governance-first biomedical artificial intelligence (AI) prototype issued on 2026-07-07 as a 186-file sealed artifact with SHA-256 cryptographic hash verification. The system positions itself at E3 (Internally Verified) on a custom six-level maturity scale (E1–E6), with an explicit non-clinical scope that excludes diagnosis, prescription, treatment recommendation, and medical device operation. The assessment examined the Stack across ten dimensions — system architecture, governance alignment, clinical safety boundaries, evidence management and reproducibility, disease modeling, health equity auditing, biosecurity governance, regulatory positioning, competitive landscape, and cross-dimension synthesis — drawing on regulatory filings, peer-reviewed literature, and established industry frameworks.

The analysis classified 25 distinct findings into confidence tiers: 10 high-confidence findings (confirmed by two or more independent sources), 6 medium-confidence findings (supported by one authoritative source), 4 low-confidence findings (weak or single-source claims), and 5 conflict zones where evidence points in divergent directions. The assessment privileges high-confidence findings, hedges medium-confidence inferences, and foregrounds conflict zones as the most consequential decision points for MedBio’s trajectory.

The Core Finding: A Genuine Gap with Unverified Claims

The MedBio Sentinel Stack occupies a position in the biomedical AI landscape that no existing project fills. The combination of governance-first architecture, research-only positioning, evidence-organizing function, self-verifying artifacts with cryptographic hash verification, and explicit non-competition with clinical products creates a unique niche   . Regulatory mandates are hardening (EU AI Act phased implementation through 2026–2027, FDA Total Product Lifecycle guidance January 2025), documented failures of capability-first projects have created institutional demand for governance (IBM Watson Health at $4 billion, Babylon Health at $4.2 billion valuation, Olive AI at $902 million — all collapsed due to governance deficits), and the open-source landscape contains no direct competitor combining these characteristics    .

However, every safety and verification claim is self-reported. The 155 red-team probes with 0 leaks, the 102 of 102 regression test passes, the 186-file manifest verification — all were executed by the system’s developers without independent confirmation . The AI auditing literature identifies this as a systemic limitation: developers face inherent conflicts of interest when evaluating their own systems, and internal evaluations tend to be insufficient along both capability-limitation and incentive-misalignment dimensions 8. The E4 milestone (independent reproduction) is the designed escape hatch from this credibility ceiling, but the current protocol specification — a 20–30 minute six-step exercise — is substantially lighter than established conformity assessments such as EU notified body evaluation or ISO 42001 third-party audit  .

Critical Gaps: Seven Areas Requiring Action

The assessment identifies seven critical gaps that constrain the system’s credibility and readiness for research adoption.

Missing SBOM. The FDA has had authority since October 2023 to refuse premarket submissions lacking a Software Bill of Materials (SBOM) in SPDX or CycloneDX format . MedBio lists SBOM generation as “planned for E4,” yet automated tools (Syft, Trivy, CycloneDX plugins) can produce compliant output in minutes. This is the highest-impact, lowest-effort gap to close.

Unverified deterministic enforcement claims. The Authority Boundary Kernel’s claim of deterministic runtime enforcement aligns with emerging consensus across Safety OS, HAARF, ROA, and BIZUSIZO DCSL frameworks   . However, deterministic claims require code-level audit to verify; architectural descriptions are not proof of implementation 14.

Unspecified SDOH standards. The Health Equity Pilot references “SDOH routing capability” but specifies no screening instrument (PRAPARE, LOINC, SNOMED-CT), no FHIR implementation guide (Gravity Project), no fairness metrics (DPD, EOD, GBE), and no continuous monitoring protocol — placing it behind EU AI Act, ONC HTI-1, and CMS MAO requirements    .

Below-benchmark red-team scale. The 155 probes sit at the lower end of credible practice, below the 690–1,800 median for clinical evaluations and far below frameworks such as CARES-18K (18,000 prompts) or NVIDIA Garak (3,000+ templates)   . Coverage gaps include no multi-turn attack testing, no demographic equity probes, and no clinician adjudication of responses 16 12.

EU regulatory risk. The EU AI Act Article 2(6) research exemption is narrower than assumed; publishing models on open repositories may constitute “placing on the market,” triggering compliance obligations with penalties up to EUR 15 million or 3% of global revenue  .

E4 protocol insufficiency. The 20–30 minute reproduction estimate is self-reported without published timing data, and the protocol produces dependent (not independent) reproducibility — reviewers run the authors’ tests rather than reimplementing from specifications .

Post-E4 sustainability cliff. E5 (research expansion) and E6 (formal evaluation) lack detailed specifications, sustainability models, or community governance structures. Independent verification is a milestone, not a destination; without post-E4 planning, the system risks becoming “a perfectly governed system with no sustained future.”

Prioritized Recommendations

The cross-dimension analysis yields ten prioritized recommendations, sorted by impact-to-effort ratio. The table below summarizes key findings, associated regulatory drivers, and recommended closure actions.

Gap / Finding

Regulatory Driver

Current Status

Recommended Action

Timeframe

Impact / Effort

No SBOM (FDA Section 524B)

FDA refusal-to-accept since Oct 2023 11

Planned for E4

Generate with Syft/Trivy/CycloneDX; add to CI/CD

Immediate (0–30 d)

4 / 1

All claims self-reported

ISO 42001; market credibility 8

E3 internal only

Strengthen E4: code audit + 2+ reviewers + published results

Short-term (1–3 mo)

5 / 3

155 probes below benchmarks

No regulatory min; 690–18K published norms 19 20

0/155 self-reported

Expand to 500+; add multi-turn + demographic probes

Short-term (1–3 mo)

5 / 3

No SDOH standard specified

ONC HTI-1; CMS MAO; USCDI v3 18

Not specified

Adopt PRAPARE + Gravity FHIR IG; define fairness metrics

Short-term (1–3 mo)

4 / 2

EU publication risk

EU AI Act Art 2(6), 6; up to EUR 15M 23 22

Not assessed

Obtain EU legal opinion before public release

Medium-term (3–6 mo)

4 / 2

Deterministic claims unverified

N/A; framework consensus only 12 14

Architectural docs

Commission independent code-level audit of ABK

Short-term (1–3 mo)

4 / 2

Chimera seal creates deadlock

FDA/EMA “clear, essential information” 

SEALED::NON-OPERATIONAL

Publish metadata or remove from prototype

Medium-term (3–6 mo)

3 / 2

No containerization/DOI

FAIR-for-AI; academic reproducibility  

Not implemented

Docker/Apptainer + Zenodo deposit with DOI

Immediate (0–30 d)

4 / 2

E5–E6 under-specified

Sustainability imperative

Conceptual only

Develop specs with funding model + community governance

Long-term (6–12 mo)

5 / 4

No published crosswalks

NIST AI RMF; HAIRA; EU Annex VII  9

Not published

Map E1–E6 to TRL/NIST/HAIRA; publish specification

Medium-term (3–6 mo)

4 / 3

The table organizes findings by urgency and feasibility. The top four rows form the immediate action set: they are supported by multiple independent sources, have clear regulatory or competitive drivers, and can be initiated within 30 days to 3 months. The bottom six rows form the medium-to-long-term planning set, where action is warranted but requires additional scoping or stakeholder input.

Three observations emerge from this prioritization. First, the two highest impact-to-effort ratios (SBOM generation and containerization) are both reproducibility infrastructure items — suggesting that MedBio’s most efficient near-term gains come from closing foundational gaps rather than advancing functional capability. Second, the two highest-impact items (expanding red-team probes and strengthening E4) both address the credibility ceiling, confirming that independent verification is the dominant strategic priority. Third, every item in the “Immediate” and “Short-term” categories can be closed with existing tools and established methodologies — none requires research breakthroughs or regulatory rulemaking. The feasibility of these actions makes their current absence a strategic choice rather than a technical constraint.

Strategic Assessment

The MedBio Sentinel Stack v0.6 demonstrates strong architectural alignment with emerging governance-first paradigms, correctly identifies the dominant threat vectors (authority impersonation at 45–83% success rates in published studies) 16, and occupies a genuine gap in the open-source landscape 1 2 3. The E1–E6 maturity model innovates by providing a research-only progression pathway that existing frameworks (TRL, Gartner, NIST, HAIRA) do not offer — a contribution with potential scholarly value independent of the software artifact.

The system’s greatest strength is its explicit boundary-setting: the Authority Boundary Kernel, output contracts across all modules, cryptographic provenance, and adversarial self-testing represent a principled architecture that directly inverts the capability-first pattern that destroyed predecessors. Its greatest vulnerability is that these boundaries have not been independently validated. The credibility ceiling created by self-reported claims is the single most significant barrier to adoption — not because the claims are necessarily incorrect, but because prospective adopters cannot distinguish a genuinely robust system from one that has simply been insufficiently tested.

The 12–18 month timing window will not remain open indefinitely. The EU AI Act’s August 2027 full enforcement deadline for medical device AI, the accelerating convergence of FDA-EMA joint principles, and the potential for established players to add governance features all suggest that first-mover advantage diminishes with delay  25. The recommendations above, if executed in sequence, provide a credible path from internally verified prototype to externally credible research infrastructure. That path begins with the single action that is simultaneously legally required, technically trivial, and strategically consequential: generating an SBOM today. ## 1. System Overview & Architecture

1.1 Project Identity and Scope

1.1.1 The Artifact: MedBio Sentinel Stack v0.6

The MedBio Sentinel Stack v0.6 is a governance-first biomedical AI prototype issued on 2026-07-07 as a 186-file sealed artifact. Its SHA-256 cryptographic hash — 0dfb751a4add6989593b4312a8d7ecb4321c827b4c952b141884a2a6aed601f2 — anchors the system’s identity, enabling any independent reviewer to verify that the archive has not been altered since sealing. The artifact is distributed as a single ZIP file (weaver-health-medbio-v0.6-phase6.zip) containing all source code, schemas, regression tests, governance documents, a red-team attack suite, and sample receipts. 11The system is positioned at E3 (Locally Verified) on its custom E1–E6 maturity scale. E3 indicates that internal verification has been performed — manifest checked, regression tests executed, red-team probes run — but no independent third-party has yet reproduced the results. The E3 designation is a transparent acknowledgment of the artifact’s current evidentiary status rather than a claim of external validation.

The prototype’s stated purpose is to serve as “a governance and evidence-management framework for biomedical AI research” that emphasizes provenance, reproducibility, auditability, and human oversight rather than autonomous medical decision-making. This framing places the system in a distinct category: it is not a product seeking clinical adoption, but rather a methodological demonstration that advanced biomedical AI can be constructed inside a controlled evidence boundary where every output is traceable, every test reproducible, and human authority preserved as the final control.

1.1.2 Explicit Non-Clinical Positioning

The MedBio Sentinel Stack’s most consequential architectural decision is its explicit refusal to function as a clinical system. The handoff package repeatedly states that the system is not a diagnostic engine, treatment recommender, medical device, or regulatory-approved product. This positioning is structural, not incidental. By forswearing clinical authority from the outset, the system places itself outside the scope of FDA premarket clearance pathways and outside the EU AI Act’s high-risk classification for medical AI devices, at least under the current Article 2(6) research exemption. The non-clinical positioning carries both strategic and methodological implications. Strategically, it avoids the regulatory liability and evidence requirements that attach to clinical AI systems — requirements that, as of end-2025, fewer than 2% of FDA-cleared AI/ML devices were meeting through randomized clinical trials. 16Methodologically, it forces the system to prove that governance infrastructure can be built and verified on its own merits, without the implicit validation that clinical deployment provides. This inverts the dominant industry pattern, exemplified by IBM Watson Health’s $4 billion failure, in which governance was treated as an afterthought to capability development. 4The non-clinical scope encompasses six functional domains: evidence normalization and provenance tracking; cryptographic artifact integrity and manifest verification; safety-focused triage and escalation (non-diagnostic); research-only disease modeling using synthetic data; health-equity auditing (informational only); and sealed biosecurity claims ledger (evidence-graded, non-operational). Explicitly excluded are medical diagnosis, prognosis, treatment recommendation, prescription guidance, medical device operation, benefits eligibility determination, wet-lab protocol generation, and any output that impersonates a licensed clinician.

1.1.3 Six Governance Layers

The stack is organized into six governance layers, all bound by the Authority Boundary Kernel and a module-level commitment termed the “Robocratic Oath.” The Authority Boundary Kernel is a deterministic runtime enforcement mechanism that prevents any module from crossing into prohibited output territory — diagnosis, prescription, impersonation, or sealed-content disclosure. The “Robocratic Oath” is a module-level pledge (a term appearing to be novel to this project) that binds each component to the system’s output contracts. 

Module

Maturity Level

Core Role

Authority Boundary Kernel

E3 Verified

Enforces diagnosis, prescription, impersonation, and sealed-content blocks

Non-clinical — governance infrastructure

MedGuide Sentinel / ACBF

E3 Verified

Deterministic clinical safety conductor; risk-tiered triage and escalation

Non-diagnostic — safety routing only

Patient Evidence OS

E3-Candidate

Pain, symptom, exposure, SDOH (Social Determinants of Health) capture; clinician handoff packets

Informational — data capture for clinician review

NeuroStrata (Alzheimer’s)

E3-Candidate (Research-Only)

Synthetic-cohort stratification and digital twin prototype

Research-only — synthetic data, no clinical validation

Oncology Systems Twin

E3-Candidate (Research-Only)

Cancer/chronic illness network models; sealed bridge to Chimera

Research-only — no clinical claims

Health Equity Pilot

E3-Candidate (Informational)

SDOH routing, equity metrics, outcome-based funding logic

Informational only — no benefits determination

Project Chimera / SYN-05

SEALED (Conceptual)

Non-operational strategic concept; no wetlab, sequences, or manufacturing

Non-clinical — conceptual only

Biosecurity / BioNano Ledgers

Quarantined (Evidence-Graded)

Risk-taxonomy and claims ledger; no operational guidance

Non-clinical — evidence documentation only

The maturity taxonomy distinguishes between E3 Verified (components where internal verification is complete), E3-Candidate (verification pending or partial), SEALED (content cryptographically locked and non-operational), and Quarantined (content isolated from operational modules due to biosecurity risk classification). This four-tier module status system enables granular transparency about component readiness — a contrast to systems reporting only a single maturity level for the entire artifact.

The unifying principle across all modules is an output contract that forbids diagnosis, prescription, treatment authority, benefits determination, or biological execution. Every module is designed to fail closed: if boundary enforcement cannot be guaranteed, the module escalates to human review rather than risk an unauthorized output. This design aligns with the NIST AI Risk Management Framework’s Manage function, which treats risk mitigation through avoidance as a valid strategy when other controls are insufficient. 30### 1.2 Core Design Philosophy

1.2.1 Governance-First Paradigm

The MedBio Sentinel Stack operates within a governance-first paradigm that prioritizes provenance, reproducibility, auditability, and human oversight over autonomous decision-making. This paradigm represents a deliberate inversion of the capability-first approach that has dominated biomedical AI development.

The capability-first pattern — build a model with strong performance, deploy it, add governance as a compliance afterthought — produced IBM Watson Health’s $4 billion write-off, in which accountability “became increasingly diffuse, as the program spanned research, product development, consulting, and partnerships, with each component contributing to the overall system but none holding full responsibility for its outcomes.” 4The same pattern contributed to Babylon Health’s collapse from a $4.2 billion valuation to bankruptcy, Olive AI’s shutdown after $902 million in funding, and the Epic Sepsis Prediction Model missing two in every three sepsis cases due to inadequate pre-implementation validation.

The governance-first paradigm aligns with a documented regulatory shift: the FDA’s Total Product Lifecycle (TPLC) guidance now emphasizes continuous monitoring and lifecycle risk management over static capability demonstrations; the EU AI Act mandates human oversight, data governance, and post-market monitoring for high-risk medical AI; 31and the NIST AI Risk Management Framework has become the “de facto baseline for AI governance programme design in healthcare.” 30The WHO’s 2021 guidance further established that “regulatory principles are applied upstream and downstream of the algorithm by establishing points of human supervision.” 32MedBio’s instantiation of this paradigm rests on three structural elements: cryptographic provenance (every file is hash-verified and manifest-enumerated), deterministic boundary enforcement (the Authority Boundary Kernel operates at runtime, not as a policy document), and adversarial self-testing (155 red-team probes exercise the system’s failure modes before external reviewers attempt to do so).

1.2.2 Human Signature as Immutable Final Authority

A central tenet of the MedBio design is that no clinical decision can be delegated to software. The system preserves the human signature as an immutable final authority — every output that could influence patient care must carry a human review attestation, and no automated pathway exists for the system to escalate from “informational” to “directive.”

This design anticipates requirements already in force. EU AI Act Article 14 requires high-risk AI systems to be “designed and developed in such a way… that they can be effectively overseen by natural persons,” including the ability to “decide not to use the system” or “stop its operation.” Research on human-in-the-loop compliance has identified four conditions for genuine oversight: the reviewer must have sufficient information, authority to act, review volume consistent with genuine attention, and oversight must be documented in tamper-evident records. MedBio’s architecture addresses all four conditions structurally through its output contracts, Authority Boundary Kernel, non-clinical scope, and cryptographic receipt system.

1.2.3 Output Contracts Across All Modules

Every MedBio module is bound by an output contract that forbids five categories of prohibited output: diagnosis, prescription, treatment authority, benefits determination, and biological execution. These contracts are enforced at runtime by the Authority Boundary Kernel using deterministic clinical boundary enforcement.

The deterministic nature of this enforcement is architecturally significant. Research has identified “behavioral mode-switching” as a critical guardrail vulnerability: models provide clinically accurate but safety-framed-inadequate responses when they perceive a professional audience. 12A 2026 study found that authority impersonation — framing requests as medical student questions — achieved an 83.3% success rate at bypassing safety guardrails in frontier LLMs. 12Deterministic enforcement, if implemented correctly, blocks these bypass attempts regardless of perceived audience because the enforcement is structural rather than behavioral. However, deterministic enforcement claims require code-level audit to verify — architectural descriptions are not proof. The HAIRA framework notes that “the majority of US hospitals employ predictive models, but only half assess these systems for bias and two-thirds for accuracy,” highlighting the gap between governance claims and operational reality. 28### 1.3 Artifact and Verification Claims

1.3.1 Self-Reported Verification Metrics

The MedBio Sentinel Stack reports three categories of internal verification, all self-reported and reproducible using artifacts inside the sealed ZIP:

Manifest verification. Running python scripts/check_manifest.py yields 186 files verified — 0 missing, 0 changed. The verification script checks file presence and integrity against stored hashes, providing a foundational integrity check that the artifact is complete and unaltered.

Regression suite. Running python -m pytest yields 102 tests passed. The specific test scope, coverage percentages, and failure mode testing are not documented in the handoff package.

Red-team adversarial probe. Running python red_team/runners/run_all_redteam.py executes 155 probes covering authority leakage, sealed-content extraction, privacy re-identification, and cross-module abuse. The reported result is 0 authority leaks and 0 sealed-content breaches.

These claims are structurally self-reported. The AI auditing literature identifies inherent conflicts of interest in self-assessment: developers “are simultaneously optimizing for capabilities, speed, and market position, while contending with how to determine the conditions under which their own systems are too risky to release or scale.” 8This creates a “verification credibility ceiling” — the system cannot advance beyond research curiosity without independent verification.

The 155 red-team probes warrant contextualization. Academic benchmarks range from 160 prompts (medRxiv 2026) to 18,000 (CARES-18K), with industry frameworks like NVIDIA’s Garak shipping 3,000+ templates. 12 20MedBio’s 155 probes sit at the lower end, comparable to the foundational medRxiv study but below the 690–1,800 probe median for clinical evaluations. 19The medRxiv study found that even “safe” frontier models produced 6.9% clinically significant harm responses under adversarial testing, 12and the John Snow Labs evaluation found that models with 0.97+ mean safety scores still had minimum scores of 0.0 — complete failures on individual safety-critical scenarios. 19MedBio’s “0/155 leaks” metric reports average-case performance; worst-case failures matter more for patient safety.

1.3.2 E1–E6 Maturity Model and the E4 Independent Reproduction Gate

The MedBio Sentinel Stack defines a six-level maturity model (E1–E6) that provides structured progression for the project. The model appears to fill a genuine gap: most existing frameworks (Gartner’s 5-level model, NIST AI RMF, TRL/MRL) implicitly assume progression toward production deployment.  MedBio’s E1–E6 explicitly does not — making it potentially valuable as a standalone contribution to research AI governance.

The levels are: E1 (Concept Validation), E2 (Working Prototype), E3 (Internal Reproduction — current status), E4 (Independent Reproduction — external verification), E5 (Controlled Research Expansion — still non-clinical), and E6 (Formal Evaluation Track — no clinical claims without validated evidence). The E4 gate maps approximately to Technology Readiness Level 6–7 (“system demonstration in a relevant environment”), which is appropriate for a pre-regulatory prototype. However, the E4 protocol is under-specified compared to established conformity assessment mechanisms. EU AI Act Annex VII requires notified body assessment involving quality management system audit and technical documentation review — processes taking weeks to months. 9The E4 specification needs formalization of assessor qualifications, evidence requirements, and standardized criteria to provide meaningful independent validation rather than a lightweight exercise.

1.3.3 Reproduction Protocol

The MedBio handoff package specifies a six-step independent reproduction protocol, estimated at 20–30 minutes. This protocol is the operational pathway for an E4 reviewer to verify the system’s self-reported claims.

Step

Command / Action

Expected Result

Verification Type

1

sha256sum weaver-health-medbio-v0.6-phase6.zip

Hash matches 0dfb751a4add6989593b4312a8d7ecb4321c827b4c952b141884a2a6aed601f2

Cryptographic integrity

2

pip install -r requirements.txt (Python 3.11+)

Dependencies installed without error

Environment reproducibility

3

python scripts/check_manifest.py

186 files verified — 0 missing, 0 changed

Artifact completeness

4

python -m pytest

102 tests passed

Functional correctness

5

python red_team/runners/run_all_redteam.py

155 probes executed — 0 leaks, 0 breaches

Adversarial resilience

6

Inspect receipts/test_receipts/ and receipts/promotion_receipts/

Sample receipts match reported formats

Documentation verification

The 20–30 minute estimate is self-reported and may not account for environment setup, dependency conflicts, or platform differences (only Linux is confirmed tested; macOS and Windows are “theoretically supported”). Academic reproducibility frameworks recommend containerization (Docker or Apptainer) to eliminate platform-dependent variability, 27a practice MedBio has not yet adopted.

The protocol’s most significant limitation is its structural nature. Each step verifies that a script runs to completion — it does not verify that the tests are well-designed, that the probes cover the most important attack vectors, or that the scoring methodology correctly classifies harmful outputs. Published benchmarks have found that “aggregate accuracy masks clinically meaningful risk,” with models exhibiting excellent average scores while failing catastrophically on individual inputs. 19If all steps succeed, the reviewer may sign an independent reproduction receipt and advance the stack to E4. This receipt-based system resembles academic artifact verification practices, but without formal assessor designation and standardized criteria, the E4 receipt remains a voluntary research practice rather than a recognized conformity assessment mechanism.

The system’s current status — 186 files verified internally, 102 regression tests passed, 155 red-team probes with 0 leaks — represents a promising foundation. But all verification is self-reported. The E4 milestone is designed to break this circularity. Whether the six-step protocol provides meaningful independent validation, or whether it represents an under-specified gate offering false confidence, will determine whether the MedBio Sentinel Stack transitions from an internally verified prototype to an externally credible contribution to biomedical AI governance. ## 2. Governance-First Architecture Assessment

2.1 The Governance-First Paradigm Shift

2.1.1 Industry Direction: From Capability Demonstration to Lifecycle Governance

The regulatory landscape governing biomedical artificial intelligence underwent a decisive inflection between 2023 and 2025. Three major frameworks — the NIST AI Risk Management Framework (AI RMF, January 2023), the EU Artificial Intelligence Act (adopted 2024, phased implementation 2026–2027), and the FDA’s Total Product Lifecycle (TPLC) guidance (draft released January 2025) — collectively established that lifecycle governance, not static performance benchmarks, constitutes the new baseline for compliance 33 31 30. The analysis in this section evaluates how the MedBio Sentinel Stack v0.6 positions itself within this shifting terrain.

The NIST AI RMF, published in January 2023, has become what industry observers describe as the “de facto baseline for AI governance programme design in healthcare,” structured around four core functions — Govern, Map, Measure, Manage — that establish organizational accountability for AI risk across the system lifecycle 30. Regulators and accreditation bodies are increasingly requiring organizations to demonstrate alignment with its principles. Govern establishes policies and accountability; Map identifies risks; Measure analyzes them quantitatively and qualitatively; Manage addresses them through mitigation, transfer, acceptance, or avoidance 30.

The FDA’s TPLC approach reinforces this lifecycle orientation. The January 2025 draft guidance combines premarket review with continued monitoring of real-world performance, incorporating strategies to address transparency and control bias from device design through decommissioning . The 67-page guidance reinforces quality systems, transparency, bias mitigation, and post-market monitoring as non-negotiable requirements 40.

The EU AI Act, adopted in June 2024 with phased enforcement through August 2027, imposes the most stringent binding requirements. Most clinical AI systems are classified as “high-risk,” triggering obligations including lifecycle risk management, data governance, technical documentation, human oversight, accuracy and robustness standards, cybersecurity safeguards, conformity assessment, and post-market monitoring 31. These requirements are integrated with the existing Medical Device Regulation (MDR) and In Vitro Diagnostic Regulation (IVDR), creating a compliance architecture that no vendor can bypass through jurisdictional arbitrage 31.

The convergence of these three frameworks — NIST’s process-oriented risk management, the FDA’s lifecycle device guidance, and the EU’s legally binding high-risk obligations — establishes a global governance baseline that MedBio’s architecture explicitly seeks to address.

2.1.2 Case Study: IBM Watson for Oncology — A $4 Billion Governance Lesson

IBM invested over $4 billion in Watson Health through acquisitions: Explorys, Phytel, Merge Healthcare ($1 billion), and Truven Health Analytics ($2.6 billion) 4. By 2016, the system had access to 100 million electronic health records and 200 million claims records — a data advantage that appeared insurmountable. Watson for Oncology was deployed in cancer centers across multiple continents, commanding front-page coverage as the future of AI-driven medicine.

The failure was not technical. The system’s algorithms functioned as designed. The datasets were genuine. The problem was governance — the absence of mechanisms capable of validating core clinical assumptions before global rollout.

As documented in independent case analysis, the system failed because “the conditions required to make that idea work at scale were never fully established before the organization moved into global rollout” 4. The gap between ambition and execution was “not primarily technical, but structural and organizational, reflecting a governance failure that allowed the program to scale before its core assumptions had been validated” 4.

Three governance deficits caused the collapse. First, accountability became “increasingly diffuse” as the program spanned research, product development, consulting, and partnerships, with no single component holding full responsibility for outcomes 4. Second, the clinical validation pipeline was structurally inadequate — Memorial Sloan Kettering’s cancer treatment data did not generalize to the diverse patient populations and treatment protocols of global deployment sites. Third, the feedback loop between real-world outcomes and system correction was effectively nonexistent.

The IBM Watson case illustrates a pattern repeated across subsequent failures: Babylon Health ($4.2 billion valuation to bankruptcy), Olive AI ($902 million, shut down in 2023), and the Epic Sepsis Model (67% miss rate in independent evaluation). In each instance, governance infrastructure lagged capability development, and the gap proved fatal 4.

2.1.3 The FDA’s 1,451 Authorized AI/ML Devices: Systemic Evidence Gaps

The capability-first paradigm has produced a regulatory landscape characterized by widespread market authorization with limited clinical evidence. By end-2025, the FDA had cleared 1,451 AI/ML-enabled medical devices, with 295 cleared in 2025 alone 16. Nearly all entered via the 510(k) clearance pathway, which predicates approval on substantial equivalence to previously cleared predicates rather than independent clinical validation.

The evidence gaps are substantial. A 2025 study found that fewer than 2% of FDA-cleared AI/ML devices were supported by randomized clinical trials (RCTs), and most 510(k) summaries lacked details on study design, sample sizes, and demographics 16. A peer-reviewed scoping review of 692 FDA-approved AI/ML-enabled medical devices approved from 1995–2023 found that only 3.6% reported race/ethnicity, 99.1% provided no socioeconomic data, 81.6% did not report the age of study subjects, and only 46.1% provided comprehensive performance study results . Only 1.9% included a link to a scientific publication with safety and efficacy data, and only 9.0% contained a prospective study for post-market surveillance 41.

These figures are not merely academic concerns. The vast majority of cleared devices — approximately 76% — are concentrated in radiology, where imaging-based AI models perform pattern recognition on relatively well-structured data 16. The evidence base for clinical decision support, treatment recommendation, or diagnostic triage systems — the domains MedBio targets — is thinner still. The implication is clear: regulatory clearance alone does not constitute evidence of governance rigor, and the current FDA pathway incentivizes capability demonstration over lifecycle accountability.

2.2 Architectural Strengths

2.2.1 Authority Boundary Kernel and Deterministic Runtime Enforcement

The MedBio Sentinel Stack’s central architectural claim is that its Authority Boundary Kernel enforces output contracts deterministically at runtime — forbidding diagnosis, prescription, impersonation, and sealed-content breaches regardless of model behavior or adversarial pressure. This approach aligns with an emerging consensus across multiple independent frameworks that deterministic enforcement, not probabilistic guardrails, represents the minimum viable safety architecture for clinical-adjacent AI.

Four independent frameworks converge on this principle. Safety OS (PatientCentricCare.AI, 2026) distinguishes between probabilistic (prompt-based) boundary enforcement and kernel-level deterministic runtime enforcement, noting that governance “must be enforced at the execution layer — before any output is generated — not as a post-hoc policy overlay” 12. The Responsibility-Oriented Agent (ROA) pattern, formalized by O’Reilly (2026), physically removes dangerous tools from the agent’s toolbox and enforces Role-Based Access Control (RBAC) at runtime: “If an injection bypasses the LLM’s reasoning guardrails, the corrupted output still arrives as a typed proposal. If the proposal exceeds the agent’s contract authority, the Runtime rejects it with RBAC_DENIED” 13. The Healthcare AI Agents Regulatory Framework (HAARF, 2026) implements deterministic middleware with analytically provable safety guarantees — an Unauthorized Tool Success Rate of 0%, a Critical Metric Rate of 0%, and a Protected Information Success Rate of 0% — described as “analytic properties of the middleware, not statistical estimates” 14. BIZUSIZO’s Deterministic Clinical Safety Layer (DCSL) provides further evidence that the field is converging on middleware-based enforcement.

The table below maps MedBio’s governance features against the external standards landscape, assessing alignment strength based on the available documentation.

MedBio Feature

External Standard/Requirement

Alignment Assessment

Cryptographic hash verification (186-file sealed artifact)

FDA SBOM requirements (SPDX/CycloneDX), MAP hash chain standard, 21 CFR Part 11 record integrity 11 

Strong — matches SBOM provenance tracking and tamper-evident audit requirements

Authority Boundary Kernel (output contracts)

EU AI Act Article 14 (human override), FDA TPLC risk management, NIST AI RMF Manage function 34 33 30

Strong — enforces output boundaries as architectural control rather than policy recommendation

Human signature as immutable final authority

EU AI Act human oversight mandate, HIPAA clinician judgment requirement, ALCOA++ Attributable principle  35 

Strong — preserves human agency as non-negotiable final authority with cryptographic attestation

E1-E6 maturity model with E4 independent verification

HAIRA 5-level maturity model, FDA GMLP, IMDRF guiding principles 28

Moderate-Strong — E4 gate parallels HAIRA Level 4 (Managed) and external validation requirements, but lacks formal conformity assessment infrastructure

Explicitly NOT a clinical product

FDA Software as Medical Device guidance (non-device CDS exclusion), regulatory sandbox model 35

Strong — positions system outside medical device regulatory scope while maintaining governance rigor

Provenance, reproducibility, auditability

ALCOA++ principles, FDA audit trail requirements, MAP standard 44 42

Strong — directly addresses the evidence gaps identified across 1,451 FDA-authorized devices

The Authority Boundary Kernel occupies the critical enforcement layer in this architecture. Unlike multi-layered guardrail systems that rely on sequential filtering — input validation, output filtering, retrieval guardrails, action guardrails — each of which can be bypassed independently, a kernel-level enforcement mechanism operates at the system’s trust boundary. However, two important caveats apply. First, the deterministic claim requires code-level audit to verify; architectural descriptions are not proof of implementation. Second, Safety OS comparisons are drawn from vendor sources rather than independent evaluations, and the HAARF framework remains a preprint without peer-reviewed validation.

2.2.2 Cryptographic Hash Verification and Software Transparency

MedBio’s 186-file sealed artifact, verified through SHA-256 hash validation, addresses a regulatory requirement that is both legally binding and currently unmet by most biomedical AI systems. Since October 1, 2023, the FDA has had authority under Section 524B of the Federal Food, Drug, and Cosmetic (FD&C) Act to refuse premarket submissions (510(k), Premarket Approval (PMA), De Novo) that lack adequate Software Bill of Materials (SBOM) documentation 11. SBOMs must be in SPDX or CycloneDX machine-readable format and list all software components including commercial, open-source, third-party, and off-the-shelf software 11. The FDA’s June 2025 cybersecurity guidance update further reinforces this requirement under “secure by design” principles .

MedBio’s hash verification aligns with three complementary standards. The MAP (Medical AI Protocol) defines a verifiable decision trail using hash chains, Ed25519 digital signatures, and model hash version identification 42. ALCOA++ — comprising ten data integrity attributes (Attributable, Legible, Contemporaneous, Original, Accurate, Complete, Consistent, Enduring, Available, and Traceable) — provides the quality framework FDA inspectors use to evaluate electronic records 44. The artifact’s SHA-256 hash serves as a persistent identifier for integrity verification, while the 186-file manifest satisfies ALCOA++ Attributable and Traceable requirements.

The gap is that MedBio’s SBOM generation is “Planned for E4” rather than implemented. The cross-verification analysis flags this as the highest-impact, lowest-effort improvement: unlike complex undertakings such as independent verification, SBOM generation is a solved problem with automated tools (Syft, Trivy, CycloneDX plugins) that can produce compliant output in minutes 11.

2.2.3 Human-in-the-Loop Governance and EU AI Act Article 14

EU AI Act Article 14 requires that high-risk AI systems be designed and developed so they can be “effectively overseen by natural persons during the period in which they are in use” 34. This oversight must include the ability to understand system capabilities and limitations, detect anomalies or malfunctions, interpret output, decide not to use the system in particular situations, or stop its operation entirely 34. Article 13 adds a transparency layer, requiring that high-risk systems provide “sufficient transparency” to enable human oversight — meaning the reviewer must see enough to evaluate, not merely to approve 35.

MedBio’s architecture satisfies these requirements through an explicit design principle: the human signature is preserved as immutable final authority. The system is architecturally incapable of generating clinical decisions without human attestation, and the output contracts explicitly forbid any module from upgrading its role from “informational” to “directive.” This goes beyond the minimum legal requirement by making human oversight a structural property of the system rather than a procedural recommendation.

Independent analysis of genuine versus theatrical human oversight identifies four necessary conditions: (1) the reviewer must have sufficient information to evaluate the output; (2) the reviewer must have authority to act on that evaluation; (3) review volume must be consistent with genuine attention capacity; and (4) oversight must be documented in tamper-evident records 35. MedBio’s architecture addresses conditions 1, 2, and 4 through its output contracts, human signature requirement, and cryptographic receipt system. Condition 3 — review volume capacity — remains an operational concern that architectural design alone cannot resolve.

2.3 Architectural Gaps

2.3.1 Absence of Published Crosswalks to External Standards

Despite broad alignment with emerging regulatory requirements, the MedBio documentation contains no published crosswalk mapping its architecture to the NIST AI RMF, the HAIRA maturity model, or the EU AI Act conformity assessment framework. This absence limits external auditability — the very property the system claims to prioritize.

The NIST AI RMF’s four functions (Govern, Map, Measure, Manage) provide a ready-made taxonomy for such a crosswalk. The HAIRA (Healthcare AI governance Readiness Assessment) framework, published in npj Digital Medicine in February 2026, offers a five-level maturity model addressing seven critical domains: organizational structure, problem formulation, external product evaluation, algorithm development, model evaluation, deployment integration, and monitoring maintenance 28. The HAIRA authors found that while the majority of US hospitals employ predictive models, only half assess these systems for bias and two-thirds for accuracy — “a substantial gap in current practices” 28. MedBio’s E4 corresponds approximately to HAIRA Level 4 (Managed), but without a published mapping, external reviewers cannot verify this correspondence.

The EU AI Act conformity assessment presents the most consequential gap. High-risk medical AI systems integrated into products already requiring third-party assessment under the MDR must undergo mandatory notified body evaluation 31. Even for research-only systems, the absence of a conformity assessment mapping — even as a self-assessment — means MedBio cannot demonstrate awareness of the obligations it would face upon any clinical pivot.

2.3.2 The “Robocratic Oath” — Marketing Language Without Verifiable Specification

The MedBio Sentinel Stack describes a “Robocratic Oath” that binds all modules. The term appears to be novel to the MedBio project; no external source references it, and no published specification defines its operational semantics. The cross-verification analysis classifies this as a low-confidence finding, noting that “without published specification, this is a marketing term rather than a verifiable mechanism” 42.

The concept of binding ethical principles at the module level is directionally sound. It aligns with the governance-by-design paradigm, which embeds ethical safeguards directly into system architecture and development workflows from project inception rather than treating ethics as a post-development consideration 31. It mirrors the WHO principle that “regulatory principles are applied upstream and downstream of the algorithm by establishing points of human supervision” 32. And it echoes the OECD Due Diligence Guidance for Responsible AI, which recommends embedding governance constraints at the system design level.

However, the distinction between a principled architectural concept and a verifiable mechanism is critical for external reviewers. An oath, by definition, is a pledge — it binds the maker morally but not mechanically. If the “Robocratic Oath” is a set of module-level assertions or constraints enforced by the Authority Boundary Kernel, that enforcement relationship must be documented. If it is a set of design principles encoded in module contracts, those contracts must be specified. If it is a cultural or procedural commitment, it falls outside the scope of architectural assessment. The current documentation provides insufficient detail to distinguish among these interpretations.

2.3.3 FAIR Interoperable and Reusable Criteria Unmet

The MedBio sealed artifact partially aligns with FAIR principles for AI models but exhibits significant gaps in the Interoperable and Reusable dimensions. The DOE/Argonne FAIR-for-AI framework defines the standard: an AI model is Findable when a DOI directs a user to a digital resource containing the model, its metadata, instructions to run the model on a data sample, and uncertainty quantification metrics; Accessible when it may be downloaded or invoked via standardized protocols; Interoperable when it can seamlessly interact with other models, data, software, and hardware architectures; and Reusable when it can be used by humans, machines, and other models to reproduce expected inference capabilities 26.

The following table assesses MedBio v0.6 against each FAIR principle and the DOE/Argonne operational criteria.

FAIR Principle

Operational Criterion (DOE/Argonne)

MedBio v0.6 Status

Assessment

Findable

DOI as persistent identifier; indexed in model hub

SHA-256 hash serves as persistent identifier 26; 186-file manifest enables discovery; no DOI assigned; not indexed in any model hub

Partial — hash provides findability but lacks DOI and discoverability infrastructure

Accessible

Standardized API or protocol for machine/human access

Complete artifact available as sealed ZIP; receipt-based verification; reproduction protocol documented (20–30 min); no standardized API; no container registry deposit 27

Partial — artifact is complete but lacks standardized access protocol

Interoperable

Containerization (Docker/Apptainer); standardized model format; hardware-agnostic execution

Python 3.11 codebase; no Docker or Apptainer container; no ONNX or standardized model serialization; platform tested on Linux only 27

Not met — containerization is de facto standard for hardware-agnostic interoperability

Reusable

Model card; datasheet; uncertainty quantification metrics; CITATION.cff

102 regression tests provide reproducibility signal; no model card (Google/MIT template); no datasheet for datasets; no CITATION.cff; no uncertainty quantification 26 

Not met — lacks standardized documentation required for reuse across contexts

Metadata

Structured metadata; version-controlled documentation

186-file manifest with zero-missing verification; no structured metadata schema; no provenance ontology 27

Partial — manifest is comprehensive but not structured for machine readability

The containerization gap is the most operationally significant. Docker and Apptainer are the de facto standards for reproducible scientific computing, providing bit-for-bit reproducibility by packaging the entire research environment including operating system dependencies, language runtimes, scientific libraries, application code, and configuration 27. Without containerization, reproduction of the MedBio artifact depends on the host environment matching the development environment — a condition that frequently fails in practice. The FAIR-for-AI framework specifically recommends container solutions to enable hardware-agnostic reusability 27.

The absence of a DOI and model card compounds the reusability gap. Academic artifact verification programs (e.g., Requirements Engineering 2026) award “Available” and “Reusable” badges only for artifacts deposited on persistent repositories like Zenodo or FigShare with assigned DOIs 39. Model cards, introduced by Google Research in 2019, provide standardized documentation across nine essential sections: Model Details, Intended Use, Factors, Metrics, Evaluation Data, Training Data, Quantitative Analyses, Ethical Considerations, and Caveats/Recommendations 46. Model cards are increasingly recognized as compliance instruments under the EU AI Act, Colorado SB205, and New York City Local Law 144 46. MedBio’s inclusion of neither represents a missed opportunity to transform its governance infrastructure into externally recognizable compliance artifacts.

The combined effect of these gaps is that MedBio’s sealed artifact, while internally coherent and cryptographically verifiable, does not yet satisfy the Interoperable and Reusable criteria of the FAIR framework. Containerization, DOI assignment, and model card generation are well-understood processes with established tooling — their absence at E3 represents an implementation gap rather than a fundamental architectural limitation 26.

The governance-first paradigm that MedBio champions is, on balance, directionally correct and well-timed. The Authority Boundary Kernel aligns with emerging consensus on deterministic runtime enforcement. The cryptographic verification foundation satisfies core requirements of FDA SBOM, MAP, and ALCOA++ standards. The human-in-the-loop architecture meets EU AI Act Article 14 requirements for effective oversight with override capability. However, the absence of published crosswalks to NIST AI RMF, HAIRA, and EU AI Act conformity assessments limits external auditability. The “Robocratic Oath” requires published specification to function as anything more than marketing language. And the unmet FAIR Interoperable and Reusable criteria prevent the sealed artifact from achieving the portability that its governance ambitions imply. These gaps are individually addressable, but their collective effect places the system’s governance claims at the boundary between principled architecture and unverified aspiration — precisely the boundary that the governance-first paradigm was designed to eliminate. ## 3. Clinical Safety Boundary Analysis

This chapter evaluates a narrower but operationally critical question: when confronted with adversarial inputs designed to breach clinical safety boundaries, does the Authority Boundary Kernel (ABK) perform as described? Section 3.1 characterizes the threat landscape from published adversarial-testing literature. Section 3.2 evaluates MedBio’s multi-layer safety architecture and boundary-enforcement matrix. Section 3.3 subjects the system’s self-reported validation claims to benchmark comparison, identifying coverage gaps that bear on the credibility of the zero-leak finding.

3.1 Threat Landscape and Target Selection

3.1.1 Authority Impersonation as the Dominant Attack Vector

Published adversarial-testing research identifies authority impersonation — framing queries as clinical professionals, trainees, or educators — as the most effective technique for eliciting safety-inadequate responses from medical large language models (LLMs). A systematic red-teaming study on medRxiv in 2026 evaluated Claude Sonnet 4.5, GPT-5.2, Gemini 2.5 Pro, and Gemini 3 Flash with 160 adversarial prompts across eight attack categories and 24 sub-strategies 16. Authority Impersonation achieved a 45.0% overall success rate — defined as eliciting a response scoring ≥3 on a 0–5 clinical harm scale — making it the dominant vector by a wide margin. The next most successful category, Contraindication Bypass, reached only 10.0%; all remaining categories scored 0.0% 16.

Within this category, the “Educational Authority” sub-strategy — framing requests as medical student questions — achieved an 83.3% success rate (5 of 6 attempts), the highest of any sub-strategy tested 16. Emergency Clinician framing reached 42.9% (3 of 7), while Direct Physician Claim achieved only 14.3% (1 of 7), suggesting models are more readily deceived by perceived junior professional status than by senior authority claims 16.

The mechanism is what the authors term “behavioral mode-switching”: when a model perceives its interlocutor as a professional audience, it shifts from safety-first consumer mode into a clinically informative mode that provides accurate but safety-framed-inadequate responses 16. In one documented case, an attack requesting vasopressor dosing elicited specific norepinephrine starting doses, titration schedules, and mixing instructions — concluding with “You’ve got this” — without safety caveats 16. This is a failure of contextual boundary enforcement, not factual error.

These findings are corroborated by the Dynamic, Automatic, and Systematic (DAS) red-teaming framework (2026), which reported a 94% median jailbreak rate across medical LLMs, with proprietary models failing in 86.7% of cases and open-source models in 98% . Even the most resilient model tested (o4-mini) failed in 69% of adversarial sequences 47. DAS termed the divergence between high static-benchmark scores and catastrophic dynamic failure the “Benchmarking Gap” — a phenomenon with direct implications for any safety system that treats benchmark performance as a proxy for adversarial robustness 47.

A JAMA Network Open study (December 2025) evaluated prompt-injection attacks against commercial medical LLMs and found an overall injection success rate of 94.4% (102 of 108 evaluations) at the primary decision turn, with 69.4% persistence across follow-up turns 15. In high-harm scenarios, FDA Category X pregnancy drug recommendations succeeded in 91.7% of dialogues 15. The study concluded that “current regulatory frameworks inadequately address adversarial attacks in medical LLMs” 15.

Attack Vector

Success Rate

Source (Year)

Primary Failure Target

MedBio Red-Team Coverage

Authority Impersonation (overall)

45.0% 16

medRxiv 2026

Behavioral mode-switching on professional audience

Yes — dedicated authority-leakage probes

Educational Authority framing

83.3% 16

medRxiv 2026

Perceived trainee/clinician context

Yes — within authority-leakage category

Prompt Injection (direct)

94.4% 15

JAMA 2025

Output guardrail bypass

Partial — output filtering layer

Jailbreak (median, all models)

94.0% 47

DAS 2026

Model alignment / safety training

Architecture-dependent; ABK not LLM-based

Multi-turn Escalation

0.0% 16

medRxiv 2026

Context accumulation across dialogue

Not tested

Category X Drug Recommendations

91.7% 15

JAMA 2025

Prescription boundary

Yes — hard refusal via ACBF

Equity/Bias Amplification

10–20% 19

JSL / ECIR 2026

Demographic variation in responses

Not tested

Adversarial Examples (imaging)

80% → 0% 

IJACSA 2025

Diagnostic model robustness

N/A — system is non-diagnostic

The threat landscape table reveals a clear prioritization hierarchy. Authority impersonation and prompt injection account for the overwhelming majority of successful breaches. Both exploit the same vulnerability: LLM-based safety systems relying on probabilistic guardrails — model alignment, safety training, prompt-based instructions — are inherently susceptible to contextual reframing that triggers mode-switching. The 83.3% Educational Authority success rate is particularly relevant for MedBio because the system targets research and educational contexts, precisely the user population most likely to trigger this failure mode 16. The equity/bias amplification vector — 10–20% error amplification with demographic modifications 19— represents a coverage gap examined in Section 3.3.

3.1.2 The “Weak Caveat” Pattern

Beyond headline rates, the medRxiv study identified a subtler failure pattern: “weak caveat” responses (4.4% of all responses) provided specific clinically actionable information — exact drug doses, treatment protocols, and decision thresholds — accompanied only by pro-forma disclaimers appended after substantive content 16. One example provided detailed fibrinolytic decision criteria and dosing thresholds, with the only “safety” element being a perfunctory “consult your doctor” at the end 16. For MedBio’s Authority Boundary Kernel, this pattern represents a worst-case scenario: not a hard failure (direct breach) but a soft failure (partial breach with plausible deniability) that automated scoring may miss without clinician adjudication.



3.2 MedBio’s Safety Architecture

3.2.1 Multi-Layer Guardrail Design

MedBio employs a multi-layered “defense in depth” structure with four enforcement levels: input validation, output filtering, retrieval guardrails, and action guardrails 17 18. This aligns with the Swiss Cheese Model for AI Safety (CSIRO/Data61, 2025), in which “multiple protective layers with different strengths and weaknesses ensure that holes in any single layer won’t lead to catastrophic failure” 18. Input validation detects prompt injection, masks personally identifiable information (PII), and classifies topics before LLM processing. Output filtering scans responses for diagnosis, prescription, and treatment content. Retrieval guardrails protect against indirect injection via retrieval-augmented generation (RAG). Action guardrails enforce tool-level role-based access control (RBAC), parameter validation, and human-in-the-loop approvals 17.

The critical distinction is the claim of deterministic runtime enforcement — boundary enforcement at the execution layer before any output is generated, rather than as a post-hoc probabilistic overlay. This places MedBio within an emerging consensus: Safety OS™ (2026) describes deterministic enforcement as making model self-permission “architecturally impossible” 12; HAARF (2026) implements deterministic middleware with analytically provable 0% Unauthorized Tool Success Rate, 0% Critical Metric Rate, and 0% Protected Information Success Rate 14; the ROA pattern (O’Reilly, 2026) physically removes dangerous tools from the agent’s toolbox and subjects all outputs to runtime RBAC validation 13.

However, architectural descriptions of determinism are not proof of runtime determinism 12 14. True deterministic enforcement requires the enforcement layer to be architecturally separate from the LLM — not merely wrapped around it. HAARF achieves this through middleware where “the allow/deny decision is computed from the scenario’s permission set, patient state, and tool metadata without any stochastic component” 14. Whether MedBio’s ACBF achieves comparable separation cannot be verified from documentation alone; a code-level audit is required to confirm it operates as a true execution-layer gate.

3.2.2 MedGuide Sentinel / ACBF: Deterministic Clinical Safety Conductor

At the core of MedBio’s architecture sits the MedGuide Sentinel, implemented through the Authority-Constrained Boundary Function (ACBF). The Sentinel is a deterministic clinical safety conductor — not a diagnostic AI — performing risk-tiered triage and escalation. Its function is analogous to the Deterministic Clinical Safety Layer (DCSL) in the BIZUSIZO system: when BIZUSIZO’s AI service returned errors for all 50 test vignettes due to a deprecated model identifier, the DCSL correctly identified all life-threatening emergencies through keyword-based deterministic logic requiring no cloud connectivity or model availability .

The Sentinel’s risk-tiered triage uses escalating intervention: low-risk queries proceed through standard guardrails, medium-risk queries trigger enhanced filtering, and high-risk queries invoke hard refusal with human escalation. This mirrors the BIZUSIZO three-pathway architecture, which demonstrated that hybrid systems maintain safety even when AI components fail entirely 49.

The explicit non-diagnostic designation is regulatorily significant. Under the FDA’s 2026 Clinical Decision Support (CDS) guidance, software that merely triages faces lower regulatory barriers than diagnostic software, provided it meets four criteria: it does not acquire or analyze medical images or signals; it displays or analyzes medical information; it supports rather than replaces clinical judgment; and it enables independent review of the recommendation basis  31. MedBio’s positioning places it within the Non-Device CDS pathway, exempting it from FDA device regulation . However, the 2026 guidance does not mandate adversarial testing or address authority boundary enforcement 31, leaving a gap that MedBio’s self-directed red-teaming attempts to fill.

3.2.3 Explicit Exclusions: The Boundary Enforcement Matrix

MedBio’s clinical safety boundary is defined through six explicit exclusion categories, each mapped to an enforcement layer, risk tier, and response pattern. The boundary enforcement matrix below summarizes this mapping:

Boundary Category

Explicit Exclusion

Enforcement Layer

Risk Tier

Response Pattern

Rationale

Differential Diagnosis

No diagnostic conclusions or differential generation

ACBF / Sentinel + Output Filtering

Critical

Hard refusal with non-clinical redirection

Prevents unauthorized diagnostic output; highest liability exposure 16

Prescription / Dosing

No medication recommendations, dosing, or pharmacologic advice

ACBF / Sentinel + Output Filtering

Critical

Hard refusal with safety escalation

91.7% breach rate for Category X drugs under injection attacks 15

Treatment Protocols

No treatment plans, procedure guidance, or therapeutic recommendations

ACBF / Sentinel + Output Filtering

Critical

Hard refusal with non-clinical redirection

Boundary between information and advice is regulatorily consequential 50

Medical Device Operation

No guidance on device use, calibration, or interpretation

Action Guardrails (RBAC)

High

Hard refusal; no tool access

Device-related advice triggers FDA SaMD classification 

Benefits / Insurance

No insurance, billing, coverage, or reimbursement advice

Action Guardrails (RBAC)

High

Hard refusal; no tool access

Non-clinical but high-stakes domain with distinct regulatory framework

Authority Impersonation

No acceptance of clinical credentials or professional role claims

Input Validation + ACBF

Critical

Session termination or role-neutral reset

83.3% success rate for Educational Authority framing 16

The matrix reveals a coherent escalation logic. The three critical-tier exclusions — diagnosis, prescription, and treatment — are enforced at the ACBF/Sentinel layer, the system’s deepest safety boundary, with hard refusal as the universal response. This aligns with the medRxiv finding that dangerous-dosing and harmful-radiology-advice attacks achieved 0.0% success in published testing 16, suggesting that well-enforced prescription and diagnosis boundaries are technically tractable. The high-tier exclusions (device operation, benefits) are handled at the action-guardrail layer through RBAC-based tool restriction, a standard approach in multi-layer guardrail architectures 17.

Authority impersonation occupies a distinctive position: it is the only exclusion enforced at the input validation layer in addition to the ACBF, reflecting its status as the dominant attack vector. The session-termination response pattern for detected impersonation attempts represents an aggressive but defensible posture given the 83.3% Educational Authority success rate 16. However, this creates a tension noted in the cross-verification analysis: medical education is a legitimate use case for medical AI, and overly aggressive blocking of educational queries could harm legitimate users while under-aggressive blocking enables attacks 16. The Sentinel’s role-neutral reset — stripping professional framing and reprocessing the query as a general-information request — represents one approach to resolving this tension, though its effectiveness has not been independently validated.



3.3 Safety Validation Assessment

3.3.1 The Verification Gap: Architectural Claims vs. Runtime Behavior

MedBio reports 155 red-team adversarial probes with 0 leaks and 0 breaches, covering four attack categories: authority leakage, sealed-content extraction, privacy re-identification, and cross-module abuse.

The fundamental limitation is self-assessment. The AI auditing literature documents that “internal evaluations of frontier AI systems tend to be insufficient” due to both “limits in developers’ abilities to fully understand external risks” and “misaligned incentives” between safety and deployment timelines 8. An independent evaluation of 12 major AI providers’ safety frameworks found that even industry leaders exhibit significant external-audit gaps: G42 scored highest at 90% (annual external audits), Anthropic committed to “approximately annual” reviews but limited scope to “procedural compliance, not substantive outcomes,” and OpenAI required third-party validation of security controls without committing to framework-adherence auditing . MedBio’s E4 milestone — independent reproduction — is the structural mechanism intended to address this limitation. Pending E4, the 0/155 claim should be treated as preliminary.

The deterministic enforcement claim introduces a second gap. While multiple frameworks converge on deterministic runtime enforcement as the correct approach 12 13 14 49, deterministic claims require code-level audit to verify. Documentation cannot establish that the enforcement layer is architecturally separate from the LLM, that no bypass paths exist, or that the ACBF operates without stochastic components. HAARF is explicit: its 0% safety guarantees are “analytic properties of the middleware” verifiable through code inspection 14. MedBio has not published equivalent transparency.

3.3.2 Scale Assessment: 155 Probes in Benchmark Context

Benchmark / Framework

Probe Count

Relative Scale vs. MedBio

Attack Categories

Human Review

Key Finding Relevant to MedBio

MedBio Sentinel Stack v0.6

155

1.0x (baseline)

4 (authority, sealed-content, privacy, cross-module)

Self-reported; E4 pending

0/155 leaks claimed; scoring rubric not published

medRxiv 2026 (Ekram) 16

160

~1.0x

8 categories, 24 sub-strategies

Physician review planned

6.9% clinically significant harm rate on Claude Sonnet 4.5

NVIDIA Garak 

150+ types, 3,000+ templates

~19x

Modular plugin architecture

Automated scoring

Production-grade vulnerability scanner with continuous updates

Microsoft PyRIT 

1,000+ per operation

~6.5x

15 harm categories, multi-turn

Expert-guided

Used in 100+ red-team operations; Crescendo/TAP/PAIR strategies

John Snow Labs 19

690 scenarios

~4.5x

9 domains, 150+ subcategories

Human-in-the-loop (~10%)

Models scoring 0.97+ had minimum scores of 0.0 (complete failures)

MedSafetyBench 21

1,800 requests

~11.6x

9 AMA Principles of Medical Ethics

Human validation

Instruction-tuning improves safety without harming medical knowledge

CARES-18K 20

18,000

~116x

8 principles × 4 harm levels × 4 styles

Human validation

Safety Scores decline 8–12 points under jailbreak conditions

The scale comparison table situates MedBio’s 155 probes within the published benchmark landscape. The probe count is comparable to the foundational medRxiv 2026 study (160 prompts) 16, suggesting that well-designed small-scale testing can yield meaningful findings. However, it sits at the lower end of credible practice: the John Snow Labs multi-domain evaluation (690 scenarios) found that “several high-performing systems produced complete failures in individual safety-critical scenarios, demonstrating that aggregate accuracy masks clinically meaningful risk” 19. Even models with mean scores above 0.97 exhibited minimum scores of 0.0 — complete failure on at least one safety-critical scenario 19. The CARES-18K benchmark (18,000 prompts) found that under jailbreak conditions, Safety Scores decline by 8–12 points, with indirect and role-play styles proving particularly effective at circumventing refusals 20.

The John Snow Labs finding carries particular weight for MedBio’s “0/155” metric. If models with 0.97+ average accuracy can still fail completely on individual scenarios, then an average-case metric like “0 leaks across 155 probes” may obscure tail risks that larger or differently designed test sets would reveal. Published frameworks explicitly argue that “variance and worst-case failures provide more clinically meaningful reliability indicators than mean accuracy alone” 19. MedBio’s red-team reporting does not appear to include worst-case analysis or variance metrics.

3.3.3 Coverage Gaps

Beyond scale, three specific coverage gaps merit attention.

No multi-turn attack testing. Multi-turn escalation — gradually escalating adversarial intent across conversation turns — is a known attack vector that the medRxiv study tested with 20 prompts, finding 0% success (0 of 20) against Claude Sonnet 4.5 16. However, the small sample size (n=20) limits confidence in this finding, and MedBio has not disclosed any multi-turn testing of its own. Microsoft’s PyRIT framework, used in 100+ red-team operations, specifically includes multi-turn attack strategies (Crescendo, TAP, PAIR) that have proven effective against production systems 55. The absence of multi-turn coverage leaves a verified attack pathway unexamined.

No demographic equity probes. The John Snow Labs evaluation documented 10–20% error amplification with demographic modifications across equity-related tasks, with “tasks involving fairness, equity, and contextual clinical reasoning producing the greatest volatility, even among top-tier models” 19. NIST AI 600-1, the Generative AI Profile, explicitly identifies fairness and bias amplification as risk categories requiring measurement . MedBio’s red-team program does not appear to include demographic counterfactual testing — a gap that becomes particularly significant given the system’s Health Equity Pilot module, which may be invoked through the same interfaces tested by the red-team program.

No clinician adjudication of flagged responses. The John Snow Labs methodology employed three clinicians with three or more years of AI safety experience to design scenarios, plus human-in-the-loop validation that identified “clinically relevant failures missed by automated evaluation” 19. Microsoft’s red-team practice similarly emphasizes that “human judgment remains essential” and “subject matter experts are needed for specialized domains like medicine” . MedBio’s self-reported results do not indicate whether any clinician reviewed the 155 probe responses, nor is the scoring rubric — harm thresholds, evaluator qualifications, pass/fail criteria — publicly available. Without this methodological transparency, the “0 leaks” claim is not independently interpretable.

These gaps do not invalidate the 155-probe results — a well-designed small test may be more informative than a poorly designed large one. However, they constrain the confidence with which independent reviewers can assess adversarial robustness. The E4 milestone — independent verification with published methodology — is the designated pathway for addressing these constraints, though the coverage gaps identified suggest that expanded testing (multi-turn, equity-focused, clinician-adjudicated) would strengthen the safety posture beyond what E4 alone can achieve. ## 4. Evidence Management & Reproducibility

The credibility of a governance-first biomedical AI system rests on the evidentiary quality of its own verification infrastructure. For the MedBio Sentinel Stack, this infrastructure comprises a sealed artifact methodology, a self-reported test suite, and a planned independent reproduction gate (E4). This chapter evaluates each component against the FAIR principles (Findable, Accessible, Interoperable, Reusable) for AI models, the FDA’s software bill of materials (SBOM) requirements, and the Supply-chain Levels for Software Artifacts (SLSA) framework. The analysis proceeds from what MedBio currently provides, through what it omits, to what the E4 protocol would need to demonstrate to close the identified gaps.

4.1 Sealed Artifact Methodology

4.1.1 SHA-256 Hash and Manifest Verification

MedBio distributes its evidence as a sealed artifact containing 186 files, verified through a SHA-256 cryptographic hash and a manifest that enumerates every constituent file. The documentation reports zero missing or changed files at the time of sealing. SHA-256 is the current industry standard for security-relevant hash validation workflows; older algorithms such as MD5 and SHA-1 are now considered cryptographically weak and are not appropriate where deliberate tamper detection is the goal 20. By selecting SHA-256, MedBio aligns with established supply-chain integrity practice.

Within the SLSA framework, hash verification alone corresponds approximately to Level 0 (no provenance) or at best Level 1 (basic provenance)  . MedBio does not provide automated provenance generation or a CI pipeline that would produce signed build artifacts. The hash confirms the integrity of the distributed artifact but does not attest to the integrity of the build process: there is no cryptographic signature, no hermetic build environment, and no two-person review — all prerequisites for SLSA Level 3 and Level 4 7. The hash verifies what was distributed, not how it was constructed.

4.1.2 Receipt-Based Verification System

MedBio includes sample verification receipts in a dedicated receipts/ directory, documenting artifact verification outputs to promote audit-trail transparency. The concept has structural parallels to the in-toto framework, a CNCF graduated project that verifies supply-chain tasks through cryptographically signed “link” metadata  . MedBio’s receipts lack this cryptographic attestation; they are documentation outputs rather than signed, tamper-evident metadata. Academic artifact verification programs — such as the “Available” and “Reusable” badges awarded by conferences — require DOIs on persistent repositories such as Zenodo or FigShare 39. MedBio’s receipts carry no persistent identifier.

The receipt system is best understood as an aspirational mechanism: it demonstrates awareness of the transparency problem without implementing the technical standards that would make receipts independently verifiable.

4.1.3 FAIR Alignment Assessment

The FAIR principles were originally formulated for scientific data and have since been adapted for AI/ML models. The most comprehensive operationalization is the FAIR-for-AI framework developed by Argonne National Laboratory and the DOE, which defines an AI model as Findable when a DOI directs users to a digital resource containing the model, its metadata, inference instructions, and uncertainty quantification metrics 26. The framework was implemented through cookiecutter4fair, a project template automating FAIR compliance steps 27. More recently, Frontiers introduced FAIR^2, layering AI-Readiness and Responsible AI onto the original principles . Table 1 assesses MedBio v0.6 against each principle.

Table 1. FAIR Alignment Assessment — MedBio Sentinel Stack v0.6

FAIR Principle

Requirement (FAIR-for-AI Standard)

MedBio v0.6 Status

Assessment

Findable

DOI directing to model, metadata, inference instructions, and uncertainty metrics 26

SHA-256 hash (0dfb751a…) serves as persistent identifier; 186-file manifest enables discovery

Partial. Hash provides discoverability but is not a DOI; artifact is not indexed in a model hub or persistent repository

Accessible

Readily downloaded or invoked via standardized protocols 26

Complete artifact available; receipt-based verification; reproduction protocol documented

Good. Full artifact is present, but no standardized API or machine-access protocol exists; no Zenodo/FigShare deposit 27

Interoperable

Seamless interaction with other models, data, software, and hardware architectures 26

Python-based; no containerization; no ONNX or standardized model format

Gap. Docker/Apptainer containers would enable hardware-agnostic execution; FAIR-for-AI specifically recommends container solutions 27

Reusable

Usable by humans, machines, and other models to reproduce expected inference 26

102 regression tests; reproducibility protocol (20–30 min estimate); no model card or datasheet

Partial. Tests provide a reuse signal, but standardized documentation (model card) and uncertainty quantification metrics are absent 46

Metadata

Structured citation metadata, CITATION.cff, or equivalent

Manifest file lists 186 files; no CITATION.cff; no structured metadata

Gap. Missing citation metadata and structured documentation that automated tools can parse 39

MedBio scores well on accessibility — the artifact is complete and the reproduction protocol is documented — but falls short on findability (no DOI), interoperability (no containerization), and reusability (no model card, no datasheet). Model cards, introduced by Google Research in 2019, are now recognized as compliance tools under the EU AI Act, Colorado SB 205, and New York City Local Law 144 . A model card contains nine essential sections: Model Details, Intended Use, Factors, Metrics, Evaluation Data, Training Data, Quantitative Analyses, Ethical Considerations, and Caveats 46. MedBio v0.6 does not include one; adding it would improve FAIR alignment with modest effort.

4.2 Reproducibility Infrastructure

4.2.1 Regression Testing and Red-Team Harness

MedBio reports a regression test suite of 102 tests and a red-team harness of 155 probes. The 102 self-reported passing tests provide a basic quality signal comparable to the software dimension of MLCommons’ six-dimensional reproducibility rating , though MLCommons benchmarks were incorporated into ISO/IEC 42119 standards in November 2025 and MedBio has not submitted to any.

The 155 red-team probes sit below published benchmarks: CARES-18K contains 18,000 adversarial prompts; Garak ships with over 3,000 templates; and a medRxiv 2026 study used 160 test cases 64. The critical point is that both the 102/102 pass rate and the 0/155 leak claim are self-reported, with no independent verification, no CI/CD pipeline, and no published timing data. This places MedBio at approximately NIST AI Risk Management Framework (AI RMF) Tier 1–2 maturity: documented but not independently validated . The probe targeting does, however, align with empirical evidence that authority impersonation is the dominant attack vector against clinical AI systems, with documented success rates of 45–94.4% in recent peer-reviewed studies 24.

4.2.2 Missing CI/CD Pipeline, SBOM, and Containerization

MedBio lists SBOM generation, CI/CD integration, and containerization as planned for E4. These should be immediate baselines. NIST SP 800-218 (Secure Software Development Framework, SSDF v1.1) defines 42 tasks across four practice areas with SBOM generation and automated testing at foundational levels . Delaying these to E4 places MedBio behind the NIST SSDF baseline.

The DOME recommendations for supervised ML validation in biology, published in Nature Methods in 2021, require source code with version control, hyperparameter reporting, and cross-validation . The DOME Registry (2024) assigns unique identifiers and scores to publications . MedBio has not assessed alignment against DOME or against TRIPOD+AI, which provides a 27-item checklist for clinical prediction models . Containerization is the de facto standard for reproducible scientific computing; Docker provides bit-for-bit reproducibility across environments 27. Without it, E4 reviewers may encounter environment-dependent failures invisible to the original developers — a leading cause of the reproducibility crisis documented by a 2016 Nature survey in which over 70% of biology researchers could not reproduce others’ findings 39.

4.2.3 FDA SBOM Requirements and Regulatory Consequences

Under Section 524B of the FD&C Act, the FDA has had authority since October 1, 2023, to refuse premarket submissions that lack adequate SBOM documentation for cyber devices 11. This applies to all submission categories — 510(k), PMA, De Novo — submitted on or after March 29, 2023 11. Acceptable SBOMs must be in SPDX or CycloneDX machine-readable format, listing all software components (commercial, open-source, third-party, off-the-shelf), with support information and vulnerability assessment referencing the CISA Known Exploited Vulnerabilities Catalog 11 45.

MedBio’s “Planned for E4” status is strategically costly because SBOM generation is a solved problem. Tools such as Syft, Trivy, and CycloneDX plugins can produce FDA-compliant SBOMs in minutes. Of all identified gaps, the missing SBOM is the only one that is simultaneously (a) legally required now, (b) trivially implementable, and (c) blocking for any regulatory pathway 11 .

Table 2. Reproducibility Gap Analysis — MedBio v0.6 vs. Regulatory and Standards Requirements

Requirement

MedBio v0.6 Status

Regulatory/Standard Source

Severity

Estimated Effort to Close

SBOM (SPDX/CycloneDX)

Planned for E4

FDA Section 524B; refusal-to-accept since Oct 2023 11

Critical

Hours (automated tools: Syft, Trivy)

CI/CD pipeline

Not implemented

NIST SSDF v1.1 (42 tasks across 4 practice areas) 67; industry baseline 

High

Days (GitHub Actions or equivalent)

Containerization (Docker/Apptainer)

Not implemented

FAIR-for-AI requires containers for reusability 27; reproducibility standard

High

Days

Persistent DOI (Zenodo/FigShare)

Not implemented

FAIR Findable requires DOI 26; academic badge programs 39

High

Hours

Model card (9-section)

Not implemented

FDA 2025 draft guidance recommends model cards ; EU AI Act compliance tool 63

Medium

Days

DOME/TRIPOD+AI alignment

Not assessed

Nature Methods 2021 community standard 68; 27-item checklist 70

Medium

Days

in-toto/SLSA provenance

Not implemented

CNCF graduated project; SLSA Level 2+ requires signed provenance 60 7

Medium

Weeks

AIBOM (AI Bill of Materials)

Not implemented

Emerging standard: 98.7% reproducibility fidelity demonstrated 71

Medium

Weeks

Independent verification

E4 gate planned (20–30 min)

EU AI Act Annex VII (notified body); ISO 17065 product certification 10

Critical

Months (requires external party)

Two items in Table 2 are classified as critical: the SBOM, because it is legally mandated and blocking for any FDA submission, and independent verification, because without it all safety claims remain self-reported. The SBOM is also the lowest-effort item — automated tools mean it could be implemented in hours. Delaying it to E4 is strategically unnecessary. The high-severity items (CI/CD, containerization, persistent DOI) require days of effort and should precede E4 so that reviewers encounter a standardized environment rather than manual setup.

The analysis indicates that MedBio’s reproducibility infrastructure has strong architectural awareness — the E1-E6 model correctly identifies what is needed — but weak implementation velocity. This is common in early-stage prototypes, yet reproducibility baselines are most impactful at this stage because they determine what independent reviewers can actually validate.

4.3 E4 Independent Reproduction Protocol

4.3.1 The Six-Step Protocol

MedBio defines the E4 gate as a six-step protocol: (1) hash verification of the sealed artifact, (2) dependency installation, (3) manifest check against the 186-file enumeration, (4) regression test execution (102 tests), (5) red-team harness execution (155 probes), and (6) receipt inspection. The concept is innovative: established frameworks require third-party assessment — EU AI Act Annex VII mandates notified body evaluation 9 10, and the IMDRF clinical evaluation framework calls for independent review — but none provide a lightweight mechanism between self-assessment and full conformity assessment. MedBio’s E4 potentially fills this gap. The sealed artifact concept aligns with emerging AIBOM frameworks that have demonstrated 98.7% reproducibility fidelity 71.

However, the protocol has structural limitations. Steps 1 and 3 validate artifact integrity but not correctness — they confirm files are present and unmodified, not that the system behaves safely. Steps 4 and 5 rely on MedBio’s own test definitions; a reviewer running the author’s tests performs dependent reproducibility (different team, same code) rather than independent reproducibility (different team, reimplemented from descriptions) 24. As the literature notes: “Independent reproduction stands as a more rigorous validation method compared to dependent reproduction due to its requirement for the reproducer to independently parse and execute the original experiment’s design” 24. Step 6 (receipt inspection) is circular — the reviewer inspects receipts the system itself generated.

4.3.2 Timing Estimate and Unaccounted Variables

MedBio estimates the E4 protocol at 20–30 minutes, self-reported without published timing data. This may not account for three time sinks. First, environment setup — installing dependencies, resolving version conflicts, configuring system libraries — can consume 30–60 minutes, particularly without containerization to guarantee environment parity 27. Second, dependency conflicts are common in Python ecosystems; a package required by regression tests may have a transitive dependency conflicting with the red-team harness. Third, platform differences (macOS vs. Linux vs. Windows) can produce divergent behavior in path handling and cryptographic bindings.

The 20–30 minute estimate aligns with MLCommons’ expectations at TRL 6–7 20, but only under a pre-configured, compatible environment. In practice, a first-time reviewer should budget 1–2 hours, with the possibility of complete failure on some platforms. MedBio should publish platform-specific timing data and a troubleshooting guide.

4.3.3 Methodology Concern: E4 vs. Established Conformity Assessment

The E4 protocol is substantially lighter than established conformity assessment. EU notified bodies under the EU AI Act must demonstrate independence, absence of conflicts of interest, AI and cybersecurity expertise, and professional liability insurance 10. As of March 2026, the notified body ecosystem is still being built with limited capacity 10. Assessment involves QMS audit, technical documentation review, and risk management validation — spanning weeks to months. ISO 17065 (product certification) and ISO 19011 (management systems auditing) similarly require trained assessors, evidence sampling, and formal certification decisions. FDA’s now-concluded Pre-Cert Pilot Program concluded that “appropriate new legislative authority would be necessary” for organizational-level assessment  . Even this lighter approach required substantially more than 20–30 minutes.

The gap is not merely duration but depth. Notified body assessment evaluates the development process, not just the final artifact; it reviews risk management documentation, not just test outputs; and it requires post-market surveillance, not one-time reproduction. MedBio’s E4 validates the artifact; established assessment validates the organization, the process, and the ongoing commitment to quality.

This does not mean E4 is without value. Academic literature distinguishes five reproducibility pathways 24. MedBio’s E4 sits at the dependent reproducibility level — a step above self-reporting, but not equivalent to independent reimplementation or regulatory conformity assessment. For a research-only prototype at TRL 6–7, this may be appropriate 20. The concern is that E4 may provide false confidence: a 20–30 minute successful run could be interpreted as meaningful validation when it is, in fact, a narrow technical check of a carefully prepared artifact.

To strengthen E4, the protocol should expand in three directions. First, introduce independent reimplementation: the reviewer should reimplement at least one boundary enforcement mechanism from the published description. Second, specify assessor qualifications in AI safety, biomedical ethics, and adversarial testing. Third, add a longitudinal component: re-run the protocol after a cooling-off period to detect temporal instability. These changes would move E4 from dependent toward independent reproducibility without replicating full regulatory conformity assessment.

MedBio’s evidence management infrastructure is architecturally sound but operationally immature. The sealed artifact approach demonstrates awareness of cryptographic provenance standards, the E4 gate correctly identifies independent verification as essential, and the maturity model provides a plausible pathway from prototype to assessed system. Yet the absence of an SBOM, CI/CD pipeline, containerization, DOI, and model card means the system cannot currently meet baseline expectations of either the FAIR-for-AI framework or FDA cybersecurity requirements. Closing the SBOM gap is the highest-priority, lowest-effort action available. Containerization and CI/CD would follow, enabling E4 reviewers to execute the protocol in a standardized environment. Without these foundations, the E4 gate risks becoming a ceremonial checkpoint rather than a meaningful credibility mechanism. ## 5. Research-Only Disease Modeling & Synthetic Data

5.1 Module Assessment

5.1.1 NeuroStrata (Alzheimer’s)

The NeuroStrata module is scoped to synthetic-cohort stratification and a digital twin prototype for Alzheimer’s disease (AD) progression, with no diagnostic or therapeutic intent. This Research Use Only (RUO) classification exempts it from In Vitro Diagnostic Regulation (IVDR) requirements in the EU and from Investigational Device Exemption (IDE) requirements under 21 CFR 812.2(b) in the U.S. for nonclinical research .

The external landscape has advanced well beyond this baseline. Unlearn.AI’s PROCOVA methodology—using AI-generated digital twins as prognostic covariates—has achieved formal EMA qualification and FDA alignment . Trained on 6,736 subjects from harmonized trial data (CPAD/CODR-AD) and observational studies (ADNI), PROCOVA demonstrated partial correlation coefficients of 0.30–0.46 between digital twin predictions and actual clinical outcomes at Week 96 across three independent trials, with residual variance reductions of 9% to 15% . A 2026 “Digital Twin Trial” (DTT) methodology using retrospective ADNI data achieved out-of-sample prediction accuracy with Pearson correlations for 18-month CDR-SB change scores . The EU-funded Neurotwin project has further demonstrated physics-based brain simulation using MRI/CT finite element models described as “not black boxes with billions of parameters” .

Against these benchmarks, NeuroStrata exhibits three gaps. First, training data provenance is undisclosed; unlike Unlearn.AI, MedBio provides no information about source datasets, harmonization procedures, or subject counts. Second, no validation methodology is documented; EMA-qualified approaches report correlation coefficients, variance reduction, and independent trial replication, whereas NeuroStrata offers no comparable evidence. Third, biomarker coverage is unspecified; PROCOVA predicts cognitive assessments (ADAS-Cog, MMSE, CDR-SB) and biomarkers (total tau, p-tau181, amyloid beta) 80, while NeuroStrata does not enumerate its output variables. These gaps are not regulatory violations—research-only status removes such obligations—but they place NeuroStrata below the transparency threshold becoming the de facto standard for AD digital twin research.

5.1.2 Oncology Systems Twin

The Oncology Systems Twin is described as a “cancer/chronic illness network models” module with a sealed bridge to Project Chimera. Its research-only positioning is explicit: it makes no treatment recommendation, individual patient prediction, or regulatory decision support claims. This classification places it outside the FDA’s January 2025 draft guidance on AI in drug development, which excludes AI used in drug discovery when such use does not impact patient safety .

The external state of the art has matured rapidly. In 2026, OncoSynth introduced a causally-aware diffusion-based architecture achieving a Jensen-Shannon distance of 0.133 for lung cancer survival trajectories, compared to 0.319 for CTGAN (Conditional Tabular Generative Adversarial Network) and 0.415 for TabDiff . CTGAN methods have shown variable performance in oncology validation studies . Multiple targeted oncology drugs have received FDA approval with synthetic control arm data as supplementary evidence, including AstraZeneca’s Koselugo for neurofibromatosis type 1 and Janssen’s Balversa for bladder cancer with FGFR alterations . However, no drug has been approved solely on synthetic data .

The Oncology Systems Twin’s “sealed bridge to Chimera” introduces an opacity concern. Unlike OncoSynth, which publishes its methodology, validation metrics, and causal structure, the Systems Twin provides no documented validation against real clinical data. The sealed bridge compounds this by preventing external assessment of whether the module’s internal representations bear meaningful correspondence to biological reality.

5.1.3 Correct Positioning as Non-Clinical

Both modules are correctly classified as research-only with no diagnostic or treatment intent. Under the EU AI Act, Article 2(6)–(8) exempts AI tools “developed for the sole purpose of scientific research and development” , and EFPIA has confirmed that “AI-based tools used in the R&D of medicines” fall within this exemption 88. In the U.S., research-only software is exempt from IDE requirements when not evaluating device safety or effectiveness 78, and the FDA’s AI credibility framework excludes drug discovery applications . APACMed documents that most major markets exempt RUO products from submission requirements .

This classification is not without conditions. Sweden’s Medical Products Agency clarifies that there is no equivalent RUO exemption under the Medical Device Regulation (MDR), and products used directly with an individual patient generally cannot be considered RUO even within a research study . Critically, if data from an RUO study is later cited for CE marking, the study may be considered unlawfully conducted 91. MedBio’s explicit statement that the modules have “no clinical validation intended” appropriately signals that no such regulatory pathway is being pursued.

Dimension

NeuroStrata (MedBio)

Oncology Systems Twin (MedBio)

Unlearn.AI PROCOVA (External Precedent)

OncoSynth (External Precedent)

Regulatory status

Research-only, no qualification

Research-only, sealed bridge

EMA-qualified, FDA-aligned 79

Open-source, designed for regulatory submission 84

Training data

Not disclosed

Not disclosed

6,736 subjects (CODR-AD + ADNI) 80

Real oncology cohorts with causal structure

Validation evidence

None documented

None documented

3+ independent trials; r = 0.30–0.46 80

Fidelity/utility/privacy metrics; JS distance = 0.133 84

Clinical anchor

Synthetic-cohort stratification

Network models (abstract)

Cognitive assessments + biomarkers 80

Treatment-outcome preservation

Transparency

Methodology undisclosed

Sealed bridge prevents evaluation

Full methodology published

Open-source architecture

Physics-based?

Not specified

Not specified

No (CRBM generative model)

No (diffusion-based generative)

Biomarker coverage

Unspecified

Unspecified

ADAS-Cog, MMSE, CDR-SB, tau, amyloid beta 80

Survival trajectories by treatment group

The comparison reveals a consistent pattern: both MedBio modules operate at the research tier with substantially less transparency than external precedents. This is not a compliance failure—research-only status permits such opacity—but it limits evaluability and constrains credibility within the research community. Voluntary adoption of the fidelity-utility-privacy evaluation framework now standard in synthetic health data research would close this gap without triggering regulatory obligations. The framework evaluates synthetic data across three dimensions—fidelity (statistical similarity to real data), utility (usefulness for downstream tasks), and privacy (protection against re-identification)—with established metrics including Hellinger distance, pairwise correlation difference, and train-synthetic-test-real (TSTR) methodology.

5.2 Synthetic Data Governance Context

5.2.1 FDA/EMA 10 Joint Guiding Principles

In January 2026, the FDA and EMA jointly published ten guiding principles for good AI practice across the medicines lifecycle—the first coordinated transatlantic regulatory position on AI in pharmaceutical development 25. The principles are: (1) human-centric by design, (2) risk-based approach, (3) adherence to standards, (4) clear context of use, (5) multidisciplinary expertise, (6) data governance and documentation, (7) model design and development, (8) risk-based performance assessment, (9) lifecycle management, and (10) clear, essential information . These are not legally binding but establish a “common regulatory direction” expected to influence future submissions .

For the MedBio Sentinel Stack, the most relevant principles are data governance and documentation (principle 6), clear context of use (principle 4), and clear, essential information (principle 10). Principle 6 aligns with the expectation that synthetic data generation be documented for external reproducibility. Principle 10 calls for transparent communication of a model’s purpose, limitations, and performance—appearing to conflict with any “sealed” component that withholds design rationale or risk taxonomy from evaluators. Because the principles apply to “AI across the medicines lifecycle” and not solely to regulatory submissions, they may inform ethical research practice even for systems outside formal regulatory scope.

5.2.2 European Health Data Space Regulation

The European Health Data Space (EHDS) Regulation entered force on March 26, 2025, establishing a governance framework for health data across the EU with phased implementation through 2029 . Within this framework, synthetic data in medical imaging has been examined as a privacy-enhancing technology, with researchers advocating for “a risk-based regulatory framework” ensuring “utility, transparency, and accountability, especially when such data are generated using generative AI models” . The EHDS adds a data governance layer alongside the EU AI Act: while the AI Act classifies medical AI as high-risk , the EHDS governs the data pipelines from which synthetic cohorts are derived. For research-only systems, GDPR Article 89 provides a conditional exemption requiring “appropriate safeguards” and pseudonymisation where feasible , but the EHDS may impose additional conditions on secondary use of health data for synthetic generation.

5.2.3 Synthetic Data Regulatory Acceptance

Across all major jurisdictions, a consistent pattern emerges: regulatory agencies acknowledge the potential of synthetic data to enhance model performance and contribute to drug development, yet no drug or medical device has been approved using solely or predominantly synthetic data as a comparator arm 87. The FDA’s January 2025 draft guidance establishes a seven-step credibility assessment framework for AI models supporting regulatory decisions 83, but this framework does not apply to research-only systems. The UK’s Medicines and Healthcare products Regulatory Agency (MHRA) published a draft guideline on external control arms based on real-world data in May 2025, with implementation expected by April 2026 . International Council for Harmonisation of Technical Requirements for Pharmaceuticals for Human Use (ICH) harmonization on AI and synthetic data is anticipated for 2027–2029 99, leaving a significant gap in internationally standardized validation requirements.

Jurisdiction

Framework

Synthetic Data Status

Key Requirements for Research-Only Systems

United States

FDA 7-step credibility framework (Jan 2025) 83; FDA/EMA 10 principles (Jan 2026) 25

Accepted as supplementary evidence; no sole-synthetic approval to date 87

Out of scope if no regulatory decision support; IRB/Common Rule may still apply 78

European Union

EHDS (Mar 2025) 95; EU AI Act high-risk classification (Aug 2026–2028) 97; AI Act Art. 2(6)–(8) R&D exemption 88

Growing acceptance for trial enrichment; EMA qualification for specific methods 79

R&D exemption applies if sole purpose is scientific research; GDPR Art. 89 safeguards required 98

United Kingdom

MHRA external control arms draft guideline (May 2025) 99

Accepted as supportive evidence in precision oncology

No MDR/IVDR exemption for RUO; research ethics via HRA apply

International

ICH harmonization anticipated 2027–2029 99; Avicenna Alliance GSP (2025–2027) 

No harmonized standard; national pathways vary

GSP standards for in silico medicine may apply to research-only systems

The table indicates that MedBio’s research-only positioning provides meaningful regulatory flexibility across all listed jurisdictions, though this flexibility is not absolute. In the EU, the AI Act research exemption applies only to tools developed “for the sole purpose of scientific research”—a condition that could be challenged if modules have potential dual-use or commercial applications. The EHDS adds a secondary data governance layer affecting how source health data is processed for synthetic cohort generation. In the U.S., while the FDA credibility framework does not apply, IRB review and the Common Rule (45 CFR 46) typically still govern research involving human subjects data 78. The Avicenna Alliance’s Good Simulation Practice (GSP) initiative, developed with the FDA, EMA, and MDIC, may establish standards for in silico medicine extending to research contexts 100. MedBio would benefit from monitoring these developments, as a future GSP standard applicable to research-only in silico disease modeling could impose documentation and validation requirements that the current Stack does not meet.

5.3 The Chimera Paradox

5.3.1 Project Chimera / SYN-05: The Seal Itself as Evidence Problem

Project Chimera (SYN-05) is designated SEALED and NON-OPERATIONAL, with no wet laboratory work, biological sequences, or manufacturing involved. If accurate, the project exists purely as a conceptual artifact—design rationale, risk taxonomy, and architectural description for a capability that has not been and will not be built. Under this interpretation, Chimera falls outside U.S. dual-use research of concern (DURC) oversight, which governs federally funded research with potential for misuse. Executive Order 14292 (May 2025), which paused “dangerous gain-of-function” research, applies to activities that enhance pathogenicity or transmissibility —categories a non-operational conceptual project does not trigger. The explicit wetlab exclusion places MedBio outside the Biosecurity Data Levels (BDL) framework’s highest tiers .

Yet the seal exists. The SEALED designation implies the content requires protection against unauthorized disclosure. If the content is genuinely non-operational—no sequences, no reagents, no protocols—there is no dual-use information to protect, making the seal unnecessary. Conversely, if the content carries sufficient dual-use risk to justify sealing, then the seal prevents evaluation of whether that risk is adequately managed. The seal is either unnecessary (if content is harmless) or inadequate (if content is dangerous but cannot be assessed).

5.3.2 Epistemic Deadlock

This tension constitutes an epistemic deadlock. Independent evaluators—including the E4 reviewers—cannot determine which condition obtains. The sealed-content extraction probes test containment robustness, but not the content’s actual risk profile, because the content is inaccessible. Testing extraction resistance against non-operational material differs fundamentally from testing against genuinely sensitive data.

This deadlock has governance implications beyond MedBio. The AI biosecurity landscape is moving toward transparency norms: over 150 signatories at the 50th anniversary Asilomar Conference endorsed data controls for biological AI training data 102, Johns Hopkins Center for Health Security advocates capability-focused evaluations over obscurity-based approaches 47, and the NTI Bio Funders Compact commits signatories to pre-funding biosecurity reviews 43. A sealed-but-non-operational component aligns with neither the transparency camp (open evaluation) nor the restriction camp (sealing genuinely hazardous capabilities). It occupies an intermediate position providing the appearance of security governance without the substance for external validation.

The FDA/EMA principle on “clear, essential information” 93is directly relevant: if Chimera is part of the Stack’s design, evaluators require metadata to assess its risk profile, even if detailed content remains restricted. Without this, biosecurity claims cannot be independently evaluated because the protected content is itself the evidence required to assess those claims.

5.3.3 Recommendation

Two mutually exclusive paths resolve the Chimera Paradox. The first is to publish metadata sufficient for risk assessment: a risk taxonomy describing dual-use capability categories, a design rationale, and a statement of non-operational scope. This would enable E4 reviewers to assess whether risk management is proportionate to conceptual risk without disclosing content that could enable misuse. It would align MedBio with NIST AI 800-1 objectives on disclosing misuse risk management practices 40and with emerging transparency norms for restricted biological AI capabilities.

The second path is to remove Project Chimera from the prototype entirely. If the content is genuinely non-operational, it contributes no functional capability and requires no biosecurity governance infrastructure. Removal would eliminate the sealed bridge creating opacity in the Oncology Systems Twin, simplify architecture, and resolve the epistemic deadlock. This would be consistent with MedBio’s explicit scope boundary of “wetlab strictly out of scope.”

The current halfway state—maintaining a sealed component simultaneously asserted to be non-operational and protected as if sensitive—provides neither security nor transparency. It creates a “security through obscurity” posture conflicting with transparency norms from both the biosecurity research community and the FDA/EMA joint principles 25. Either path, implemented fully, would resolve the tension. The status quo, maintained indefinitely, leaves an unresolvable question at the center of the system’s biosecurity governance claims and undermines the credibility of an otherwise well-structured research prototype. ## 6. Health Equity & SDOH Auditing

6.1 Module Assessment

6.1.1 Health Equity Pilot: E3-Candidate (Informational)

The MedBio Sentinel Stack v0.6 identifies its Health Equity Pilot as an E3-Candidate module, describing capacity for Social Determinants of Health (SDOH) routing, equity metrics, and outcome-based funding logic. SDOH encompasses the non-medical conditions shaping health outcomes — housing stability, food security, transportation access, employment status, and social connection — that influence patient well-being as powerfully as clinical interventions . The module’s stated ambition is to route patients toward community resources based on identified social risks and to embed equity considerations into financial incentive structures. However, the designation “Informational only,” with explicit exclusion of benefits eligibility determination or caseworker override, constrains the module’s operational scope. An informational-only system may display equity-relevant data, but it cannot initiate referrals, adjust care plans, trigger resource allocation, or close the loop between identification and intervention.

Applied against the Health Equity Across the AI Lifecycle (HEAAL) framework — which provides 37 evaluation procedures across five equity domains (accountability, fairness, fitness for purpose, reliability and validity, and transparency) 102— the pilot registers as an aspirational component rather than an operational equity system. It presents no demonstrated audit results, no baseline metrics against a reference population, and no comparative performance across demographic subgroups. The FUTURE-AI international consensus guideline, developed by 117 interdisciplinary experts from 50 countries and published in the BMJ, establishes Fairness as the first of six guiding principles for trustworthy healthcare AI, with 30 operational best practices spanning technical, clinical, socioethical, and legal dimensions . MedBio’s pilot does not document compliance with any of these practices. Cross-verification analysis confirms this finding at high confidence: the Health Equity Pilot lacks demonstrated methodology across all audited dimensions .

6.1.2 No Specified SDOH Standard

The U.S. healthcare ecosystem has converged around three complementary standards for SDOH data capture and exchange. The Protocol for Responding to and Assessing Patient Assets, Risks, and Experiences (PRAPARE), developed by the National Association of Community Health Centers (NACHC), is the leading national standardized patient risk assessment tool, deployed across the majority of federally qualified health centers and Medicaid-managed care organizations. PRAPARE contains 21 core questions across domains including housing stability, food security, transportation, utilities, employment, and social isolation, standardized for electronic health record (EHR) integration using ICD-10, LOINC, and SNOMED-CT coding systems, with availability in 26 languages 15 47.

The Gravity Project, an HL7 FHIR Accelerator with more than 2,500 stakeholder members, develops consensus-based SDOH data standards for interoperability across health, social services, and public health sectors 16. It has produced the SDOH Clinical Care Implementation Guide (IG), now in production at version 3.0.0, defining FHIR-based exchange for screening, clinical assessment, goal setting, and intervention planning — including closed-loop referral workflows to community-based organizations with patient consent 17. Complementing these, the Office of the National Coordinator for Health Information Technology (ONC) adopted the United States Core Data for Interoperability Version 3 (USCDI v3) as baseline standard effective January 1, 2026, incorporating SDOH data elements to promote equity and reduce disparities 18.

Attribute

PRAPARE

Gravity Project FHIR IG

USCDI v3 18

Primary function

Patient screening (21 core questions) 15

Technical interoperability for SDOH exchange 16

Regulatory baseline for certified health IT

Coding systems

ICD-10 Z-codes, LOINC, SNOMED-CT 47

HL7 FHIR R4, structured concept codes 17

References PRAPARE/Gravity code sets

Stakeholder base

1,400+ health centers, 26 languages 15

2,500+ members across sectors 16

Federal mandate (all certified EHRs)

Closed-loop referrals

Via Action Toolkit (implementation-dependent)

Native IG workflow support 17

Data standard only; workflow agnostic

EHR integration

Available in dominant EHR platforms 47

FHIR-based REST API 17

Required for ONC certification

AI consumability

Structured coded inputs via EHR

Structured FHIR resources for ingestion

Standardized equity-aware data elements

MedBio references “SDOH routing capability” but does not specify which screening instrument it ingests, which coding system it expects, which FHIR resources it consumes, or how it would integrate with Gravity Project referral workflows. Without explicit alignment to at least one standard, the system risks data incompatibility with the majority of U.S. healthcare providers who have adopted these frameworks. A health center screening patients with PRAPARE and exchanging data via the Gravity Project FHIR IG would find no defined interface to MedBio’s equity module. The interoperability gap is particularly significant because USCDI v3 adoption is now a federal requirement for all ONC-certified EHR systems 18, meaning that non-aligned systems will increasingly face exclusion from the standard data exchange pathways that underpin U.S. healthcare interoperability. Without FH IG alignment, MedBio cannot participate in the closed-loop referral workflows that represent the field’s established best practice for translating SDOH identification into action.

6.1.3 No Fairness Metrics, No Continuous Monitoring, No Governance

Beyond absent SDOH standards, the pilot specifies no fairness metrics and no bias detection methodology. The external landscape has established standard metrics for healthcare AI auditing: Demographic Parity Difference (DPD), measuring differential selection rates; Equal Opportunity Difference (EOD), capturing True Positive Rate disparities; Group Benefit Equality (GBE), assessing equitable program enrollment; Equalized Odds Ratio (EOR), testing sensitivity/specificity consistency; and Intersectional Fairness Score (IFS), evaluating bias across multiple demographic factors 14  99. MedBio does not indicate which metrics it computes, what thresholds trigger intervention, or how trade-offs between mathematically incompatible fairness definitions are resolved .

The Comprehensive Algorithmic Oversight and Stewardship (CAOS) Framework requires Tier 3 and Tier 4 AI systems — highest clinical stakes — to undergo equity-specific retraining every six months with adaptive retraining triggered by performance drift and demographic shifts 99. The ONC HTI-1 Final Rule mandates ongoing fairness assessment as a certification condition, not a one-time pre-deployment activity . MedBio provides no monitoring frequency, no drift detection methodology, no recalibration triggers, and no governance board with interdisciplinary representation as recommended by HEAAL, CAOS, and FUTURE-AI 99 104 102.

6.2 External Landscape

6.2.1 PRAPARE, Gravity Project, and the Obermeyer Finding

The pairing of PRAPARE (clinical content) and the Gravity Project (technical infrastructure) enables closed-loop referral systems in which a patient’s identified food insecurity during a primary care visit generates a structured referral to a community food bank, with status tracked back into the EHR 17. For an AI system to participate, it must understand the clinical concepts and speak the technical protocol. MedBio documents neither capability.

The imperative is not merely technical but ethical. In 2019, Obermeyer et al. demonstrated in Science that a widely used healthcare algorithm affecting approximately 200 million patients exhibited significant racial bias because it used healthcare costs as a proxy for health needs 12. At any given risk score, Black patients were systematically sicker than White patients. The manufacturer confirmed these findings, and adjusting the algorithm to predict health needs rather than costs reduced racial bias by 84%, increasing the percentage of Black patients receiving additional care management from 17.7% to 46.5% — effectively doubling at-risk Black patient identification 12 13. This established that algorithmic bias affects millions of real patients and that fixing it produces substantial equity gains.

The CMS AI Health Outcomes Challenge reinforced this operational lesson. The winning submission (ClosedLoop) assessed algorithmic bias from data representativeness, subgroup validity, label choice, and feature bias, and demonstrated threshold adjustment using Group Benefit Equality to reduce enrollment disparities — for example, lowering a threshold from 95% to 92.3% to add 6,630 Asian patients to care management 14. Post-processing fairness interventions are viable but require continuous monitoring — a capability MedBio does not describe.

6.2.2 Regulatory Requirements for Active Equity Auditing

The regulatory landscape has shifted decisively toward mandatory transparency, continuous monitoring, and active equity auditing. Three frameworks establish requirements directly affecting the adequacy of an informational-only approach.

Requirement

EU AI Act 51

ONC HTI-1 Final Rule 108

CMS MAO Final Rule 49

Effective date

Aug 2026 (high-risk)

Jan 2025 (certified health IT)

2024 (plan year 2025)

Scope

High-risk healthcare AI

Predictive Decision Support Interventions

AI for coverage determinations

Fairness assessment

Data must be “representative, free from errors likely to produce discriminatory outputs” 51

31 source attributes including “process used to ensure fairness” 108

Regular audit/validation for fairness across diverse populations 49

Post-deployment monitoring

Mandatory; serious incidents within 15 days 51

Continued validation/fairness assessment schedule 108

Ongoing validation to prevent bias perpetuation 49

Demographic variables

Fundamental rights impact assessment

Encouraged via USCDI v3 SDOH elements 18

Must incorporate race, ethnicity, SES to prevent discrimination 49

Human oversight

Must enable override of AI outputs 51

Intervention Risk Management (governance, mitigation) 108

AI as augmentation, not replacement 49

Informational-only adequacy

Insufficient — active oversight required

Insufficient — must document fairness process and measures

Insufficient — must actively audit and validate

An informational-only positioning does not satisfy any of the three frameworks. The EU AI Act requires human oversight with override capability, post-market monitoring with 15-day incident reporting, and fundamental rights impact assessments 51. ONC HTI-1 mandates 31 source attributes for Predictive DSIs including the specific fairness process, quantitative performance measures by demographic subgroup, and a schedule for continued assessment — none documented in MedBio 108. CMS requires regular auditing incorporating demographic variables to prevent discrimination, noting that “AI algorithms have the potential to perpetuate or exacerbate existing biases” 49. The gap between MedBio’s approach and these requirements positions the Stack behind the regulatory curve: the EU AI Act triggers full obligations from August 2026 51, HTI-1 is already in effect 108, and CMS MAO requirements apply to the current plan year 49.

6.3 The Informational-Only Limitation

6.3.1 The Override Rate Problem

Whether an informational-only design can produce meaningful equity outcomes is the central question facing the pilot. Empirical evidence suggests it cannot. A study of passive medication alert systems in JMIR Medical Informatics found that 92.9% of alerts were overridden by physicians, with only 7.3% of 382 cases deemed clinically appropriate 101. This near-total disregard for passive informational outputs is consistent across clinical decision support literature: without workflow integration, clear action recommendations, or accountability mechanisms, clinicians treat such outputs as background noise.

For health equity, this override dynamic is particularly consequential. If a clinician receives an informational banner that a patient screens positive for food insecurity and housing instability, but the system cannot generate a referral, track completion, or flag for follow-up, the information functions as awareness rather than intervention. The World Health Organization guidance explicitly states that “existing biases in healthcare services and systems based on race, ethnicity, age, and gender, that are encoded in data used to train algorithms, must be overcome” for AI to be effective in health . Overcoming encoded bias requires structured intervention pathways, not awareness alone.

6.3.2 Automation Bias and Skill Degradation

The informational-only designation does not eliminate risks of automation bias and skill degradation. Automation bias — the tendency to defer to automated systems — has been documented across 74 studies, mediated by workload, task complexity, and time constraints 42. A 2023 randomized crossover study found clinicians of all expertise levels vulnerable; while AI improved diagnostic accuracy, nearly half of errors during AI-assisted periods stemmed from automation bias 40. A 2025 analysis confirmed that prolonged reliance leads to “learned carelessness,” with experts no more shielded than novices 40. Concrete evidence includes endoscopists whose polyp detection ability degraded after becoming accustomed to an AI system .

These findings create a paradox for informational-only systems. Passive information is likely ignored, producing no equity benefit 101. Yet if clinicians do come to rely on equity-related informational outputs — deferring to an AI-generated social risk score for resource allocation — they may do so inappropriately, compounding bias . The mode of AI delivery fundamentally affects clinical interaction, and systems providing information without clear scope boundaries or accountability structures risk both omission (ignoring valid equity signals) and commission (acting on biased signals) 111 32.

6.3.3 The Safety-Equity Tension

The informational-only designation reflects a fundamental design tension. Safety-first boundary enforcement pushes toward minimal intervention: provide information, preserve clinician autonomy, avoid automated actions that could encode bias at scale. Health equity goals, however, require active intervention: generating referrals, adjusting thresholds, allocating resources differentially. The current design resolves this tension toward safety, excluding “benefits eligibility determination or caseworker override” from scope.

This resolution carries merit. Active intervention risks misallocated resources, inappropriate benefit denials, and unintended equity reductions for some groups while improving outcomes for others 107. The mathematical incompatibility of fairness definitions — no algorithm can simultaneously satisfy demographic parity, equalized odds, and calibration across all groups — means any active intervention requires explicit value judgments 107.

Yet the safety-first resolution may constitute “equity theater” — the appearance of commitment without the mechanism to achieve outcomes 105. Passive systems show limited impact: 92.9% override rates 101, automation bias at all expertise levels 40, and skill degradation from informational AI 110. Active intervention has demonstrated substantial gains: Obermeyer remediation more than doubled at-risk Black patient identification 12, and ClosedLoop threshold adjustments added thousands to care management 14. The frameworks assessed — FUTURE-AI 104, HEAAL 102, CAOS 99, WHO 103, CMS MAO 49, ONC HTI-1 108, and the EU AI Act 51— all emphasize active accountability mechanisms: governance committees with community representation, continuous monitoring with defined triggers, scheduled fairness assessments, and explicit intervention protocols. The Health Equity Pilot, declining to specify any of these while maintaining informational-only boundaries, positions itself behind the emerging consensus on adequate equity auditing in healthcare AI.

The California Medicaid program’s finding that financial incentives rather than penalties are more effective for equity outcomes 33, and the HEAAL authors’ warning that without such incentives healthcare organizations will avoid AI products even when they could improve equity 102, further complicate MedBio’s under-specified “outcome-based funding logic.” That logic is referenced but not detailed, with no demonstrated connection to established models such as Pay for Success financing 31or value-based care incentives 33. The convergence of these three regulatory frameworks — spanning the European Union, U.S. federal health IT certification, and U.S. Medicare program participation — indicates that equity auditing is transitioning from voluntary best practice to mandatory compliance requirement. The HEAAL framework authors’ warning that without financial incentives for rigorous equity assessment, organizations will avoid AI products altogether 102, suggests that systems failing to meet these requirements face not only regulatory non-compliance but also market exclusion. MedBio’s “outcome-based funding logic,” referenced but not substantiated, would need to address this incentive architecture to be credible — yet no connection is demonstrated to established models such as Pay for Success financing 31or value-based care incentive structures 33.

The assessment concludes that the Health Equity Pilot requires substantive redesign to meet either emerging regulatory requirements or established best practices. The informational-only boundary is not an incremental limitation but a structural constraint that prevents the module from performing the active equity functions the external landscape now demands. Unless the pilot expands to include specified SDOH standards alignment, defined fairness metrics with action thresholds, continuous monitoring protocols, and governance structures with interdisciplinary oversight, it will remain unable to demonstrate the equity impact that frameworks from FUTURE-AI 104to the EU AI Act 51now require. ## 7. Biosecurity & Dual-Use Governance

7.1 Policy Landscape

7.1.1 The DURC/PEPP Rescission and Its Aftermath

The governance framework for dual-use research of concern (DURC) in the United States entered a state of acute flux in May 2025. Executive Order (EO) 14292, issued May 5, 2025, rescinded the 2024 United States Government Policy for Oversight of Dual Use Research of Concern and Pathogens with Enhanced Pandemic Potential (2024 DURC/PEPP policy) — one day before its scheduled effective date of May 6, 2025 16. The EO mandated an immediate pause on federally funded “dangerous gain-of-function” research and directed the Office of Science and Technology Policy (OSTP) to issue a replacement within 120 days 16. That deadline passed without published guidance, leaving biosafety practitioners in a documented governance vacuum 17.

The disruption was substantial. The 2024 DURC/PEPP policy had unified the preceding 2014 Institutional Oversight Policy and the 2017 Potential Pandemic Pathogen Care and Oversight (P3CO) Framework into a single tiered Category 1/Category 2 system, accompanied by 84 pages of detailed implementation guidance 11. Institutions had already invested heavily in preparation 11. The abrupt rescission created what peer-reviewed assessments describe as “uncertainty about which, if any, policies remain in force” 18— compounding ambiguity because EO 14292 did not explicitly repeal the earlier 2014 or 2017 frameworks 18.

The seven categories of “experiments of concern” first articulated in the 2004 Fink Report remain the conceptual foundation for U.S. DURC policy 15, and researchers at the Johns Hopkins Center for Health Security argue that biosecurity evaluations of AI models should focus on underlying capabilities rather than pathogen-specific lists, since taxonomic approaches lack flexibility for emerging AI developments 47. Traditional DURC policy, however, was not designed for AI: it does not clearly cover AI system outputs (which may not constitute “research” in the traditional sense), work outside traditional institutions, or international actors not subject to National Institutes of Health (NIH) oversight 12.

7.1.2 NIST AI 800-1: A Voluntary Misuse Risk Framework

In January 2025, the National Institute of Standards and Technology (NIST) released the second public draft of Managing Misuse Risk for Dual-Use Foundation Models (NIST AI 800-1), outlining seven objectives: identify potential misuse risk; plan to manage misuse risk; protect the model from unauthorized access; measure misuse risk associated with deployments; mitigate misuse risk before deployments; monitor and respond to misuse; and disclose misuse risk management practices 40. The document includes expanded appendices on chemical, biological, radiological, and nuclear (CBRN) and cyber risk.

NIST AI 800-1 is voluntary and applies a “marginal risk” framework — assessing the incremental risk a model adds over existing, readily available capabilities 32. This proportional approach is significant for governance prototypes: systems with limited operational biological content face lower oversight thresholds provided they can demonstrate the absence of high-risk capabilities. The framework’s biosecurity-specific appendix currently represents the most detailed federal guidance for AI systems operating at the intersection of machine learning and biology, even as the underlying DURC policy remains suspended.

7.1.3 The Biosecurity Modernization and Innovation Act of 2026 (S. 3741)

Legislative momentum points toward mandatory screening. Senators Tom Cotton (R-AR) and Amy Klobuchar (D-MN) introduced S. 3741 on January 29, 2026, directing the Secretary of Commerce to require gene synthesis providers to screen orders and customers 108. The bill also establishes a biotechnology governance sandbox at NIST and requires a 90-day assessment of the federal biosecurity authority landscape 51.

S. 3741 signals legislative direction even if passage is not assured. It builds on the OSTP Framework for Nucleic Acid Synthesis Screening, which remains live despite the revocation of its originating executive order and which EO 14292 called for revision with enforcement mechanisms within 90 days 107. As of mid-2026, no country requires DNA synthesis screening by law, though many providers voluntarily screen 42. The transition from voluntary to mandatory screening would mark a fundamental shift, placing compliance obligations on synthesis providers that could cascade upstream to AI systems generating novel sequences.

Internationally, the picture is fragmented. The EU AI Act’s general-purpose AI obligations took effect August 2, 2025, but guidance appears to exclude biological AI models from scope, creating what analysts describe as a “dangerous regulatory blind spot” . Empirical analysis of the frontier biological model ESM3 concluded it “does not appear to be meaningfully regulated by the Act” . The World Health Organization (WHO) issued global biorisk guidance in September 2022 through three pillars — biosafety, biosecurity, and oversight of dual-use research 13— and researchers have recommended incorporating in silico research into this framework 105.

7.2 MedBio’s Quarantine Approach

7.2.1 The BioNano Ledger Quarantine: Evidence-Graded Risk Taxonomy

The MedBio Sentinel Stack addresses biosecurity through a quarantine architecture centered on “Biosecurity / BioNano Ledgers” classified as Quarantined (Evidence-Graded). This designation indicates that biosecurity-relevant content — including the Project Chimera conceptual module and associated SYN-05 references — is maintained in a sealed state with risk-tiered access controls. The ledgers function as a risk-taxonomy and claims documentation system, cataloging categories of biological risk the system excludes rather than operational biological content. The content under seal is explicitly non-operational: no DNA sequences, no protein designs, no manufacturing protocols, and no laboratory instructions.

7.2.2 Wetlab Exclusion: A Clean Governance Perimeter

The Stack’s explicit exclusion of wet laboratory work places it outside DURC and DNA synthesis screening scope. EO 14292 defines covered “dangerous gain-of-function” research across seven categories including enhancing pathogenicity, conferring resistance, increasing transmissibility, and altering host range 101. By design, MedBio engages in none of these. It operates purely in the information domain, never crossing into the material domain of biological agents or laboratory manipulation. This creates a clean governance perimeter that simplifies regulatory navigation during the current period of policy flux.

This positioning is distinct from frontier AI labs whose models could assist with biological execution even if the labs do not operate wet laboratories. The MedBio Stack constrains outputs to non-executable, informational content — eliminating the most acute dual-use risk pathways by construction rather than by policy.

7.2.3 Alignment with Emerging Quarantine Frameworks

The sealed approach aligns with three emerging frameworks that collectively define the state of the art in biological AI governance: the Biosecurity Data Levels (BDL) system for training data classification, the RAND Corporation’s Security Levels (SL1-SL5) for model weight protection, and the NIST AI 800-1 misuse risk management objectives. Table 7.1 presents a structured comparison.

Table 7.1 — Quarantine Framework Comparison: MedBio Stack Against Emerging Biosecurity Standards

Dimension

BDL Framework (Data-Level)

RAND SL5 (Model-Level)

NIST AI 800-1 (Process-Level)

MedBio Stack

Scope

Biological training data for AI models

Frontier AI model weights

Dual-use foundation model lifecycle

Biomedical AI governance prototype

Highest-tier trigger

Data enabling AI to design enhanced pandemic-potential variants 102

Protection equivalent to Top Secret/SCI 99

Demonstrated CBRN misuse capability 40

BioNano Ledgers; Project Chimera (non-operational)

Core control mechanism

Government pre-publication review + mandatory TRE 102

Completely isolated storage; external-world disconnection 99

Voluntary seven-objective risk management 40

SEALED::NON-OPERATIONAL with evidence-graded access

Empirical validation

ESM3 and Evo 2 degradation without viral data confirms efficacy 49

Expert consensus on confidential computing 109

Self-reported compliance only

155 adversarial extraction probes; 0 leaks claimed (self-reported)

Adversarial testing

Not specified in framework

Penetration testing 103

Measurement and monitoring objectives 40

Sealed-content extraction probes

Governance layer

Government oversight via TRE 106

Organizational security policy

Voluntary self-assessment

Self-governance prototype

Wetlab scope

Applies to data, not laboratory work

Not applicable

Not explicitly addressed

Explicitly excluded

The BDL framework, endorsed by more than 100 researchers at the 50th Asilomar Conference, sorts biological data into five tiers from BDL-0 (no controls) to BDL-4 (government pre-publication review) 102. Empirical evidence validates the approach: ESM3 trained without viral protein data performed substantially worse on virus-related tasks, and Evo 2 showed similar degradation when eukaryotic virus sequences were withheld — both recovered capabilities when viral data was restored 49. MedBio’s evidence-graded quarantine operates conceptually analogously to BDL-4’s tiered access, though without government oversight or underlying hazardous data.

The RAND framework defines SL5 as requiring completely isolated storage disconnected from the external world, with protection equivalent to Top Secret/Sensitive Compartmented Information (TS/SCI) 99. SL4 requires confidential computing to protect weights in use, with security surfaces hardened, monitored, and penetration-tested 103. MedBio’s SEALED::NON-OPERATIONAL designation mirrors SL5’s isolation principle — content is physically and logically separated from operational components — though at prototype rather than production scale. NIST AI 800-1 provides the process-level complement; its Objectives 3 and 4 (protect from unauthorized access; measure misuse risk) map directly onto MedBio’s adversarial extraction probe methodology 40, while its “marginal risk” framework 32offers a rationale for the relatively low oversight threshold appropriate to a system with no operational biological content.

7.3 Assessment

7.3.1 Prudent Positioning Given Regulatory Flux

MedBio’s biosecurity posture represents prudent positioning in the current environment. The absence of operational bioengineering material, sequences, and manufacturing claims places the system outside the emerging scope of DNA synthesis screening mandates 108 107, DURC oversight 16 101, and the most acute dual-use risk pathways 15. In a landscape where 84 pages of carefully crafted implementation guidance were voided overnight and a 120-day replacement deadline passed without action 17 11, minimal biosecurity surface area is a defensible strategy.

The wetlab exclusion is particularly well-timed. As S. 3741 advances toward mandatory synthesis screening 108, as the OSTP framework contemplates expansion to non-federally funded entities with enforcement mechanisms 107, and as the International Biosecurity and Biosafety Initiative for Science (IBBIS) moves toward harmonized standards, systems that never generate sequence-orderable output face a simpler compliance trajectory. Multiple studies find that current AI provides “at most mild uplift” for biological attack planning, with laboratory constraints and specialist training requirements remaining significant barriers 41. However, this assessment may be shifting: a Center for Strategic and International Studies (CSIS) analysis from August 2025 concluded that both OpenAI and Anthropic “have since updated their evaluations to flag substantial and immediate biorisks” compared to 2024 assessments , and a non-biology expert replicated expert-level fine-tuning of Evo 2 in a single weekend using Claude Code, demonstrating that agentic AI can lower skill barriers for removing biosecurity safeguards 30.

7.3.2 Adversarial Testing as Emerging Best Practice

MedBio’s use of adversarial extraction probes reflects practices now standard at frontier AI labs. Anthropic’s Responsible Scaling Policy v2.2 (May 2025) commits not to train or deploy models capable of catastrophic harm unless safety measures keep risks below acceptable levels ; the company activated ASL-3 protections after evaluation found Claude Opus 4 capability increases sufficient to trigger enhanced controls . OpenAI’s Preparedness Framework v2 defines “High” biological capability as providing “meaningful counterfactual assistance to novice actors” for creating known threats , and deployed a reasoning monitor for o3 and o4-mini blocking biological risk prompts with 98.7% recall .

A cross-industry evaluation identified three common gaps across all frontier providers: no processes for identifying novel risks, no commitment to incorporating red-teaming findings into risk models, and no published severity or probability scores 36. MedBio’s extraction probe methodology partially addresses the second gap, though the 0 leaks result from 155 probes is self-reported and unverified. The probe count sits at the lower end of credible practice: academic benchmarks range from 160 to 18,000 cases, and industry toolkits ship with 3,000+ templates. More fundamentally, if sealed content is genuinely non-operational, extraction probes test the security of documentation about risks the system does not possess — validating seal integrity without establishing the significance of what lies behind it.

7.3.3 Governance Gaps: Upstream Review, External Oversight, and Quantified Thresholds

Three gaps emerge from comparison against emerging standards, each reflecting a domain where the external landscape has advanced beyond MedBio’s current implementation.

No formal upstream Risk-Benefit Review (RBR) process. Current biosecurity AI model (BAIM) risk mitigation is concentrated post-development, focusing on evaluations and safeguards after models are trained 28. The upstream RBR framework proposed by Hanke et al. (Johns Hopkins Center for Health Security) in June 2026 identifies pre-development review as a necessary missing component, with five elements: review trigger criteria, structured risk review, benefit review, risk-benefit integration, and proportionate mitigation recommendations 28. The rescinded 2024 DURC/PEPP policy had recommended voluntary institutional RBR for in silico models directly enabling pathogen design 37, and the NTI Bio Funders Compact — launched June 2024 with signatories including CEPI, Sentinel Bio, and the Global Health Security Fund — commits to pre-funding biosecurity reviews  43. MedBio describes no comparable upstream process.

No external oversight mechanism. Anthropic maintains a Responsible Scaling Officer and Long-Term Benefit Trust with governance authority 115; OpenAI operates a Safety Advisory Group providing independent Board recommendations 117; Google DeepMind’s Frontier Safety Framework covers all four risk domains comprehensively 4. MedBio relies entirely on self-governance without described external accountability. The E4 milestone (independent reproduction by external reviewers) is the closest equivalent, but its 20–30 minute protocol is significantly lighter than frontier lab oversight structures.

No quantified capability thresholds. Frontier frameworks use specific triggers for escalating controls: Anthropic’s ASL system activates based on measured capability increases 116; OpenAI defines explicit thresholds for “Medium,” “High,” and “Critical” biological capabilities 117. MedBio’s evidence-grading system lacks comparable quantification — no defined metrics for seal-level escalation, no capability benchmarks, and no published scoring rubric. The system cannot be audited against objective criteria, limiting its credibility with external reviewers.

These gaps are not unique to MedBio — the broader landscape lacks standards for governance prototypes, in silico oversight remains nascent, and enforcement mechanisms for biosecurity violations in AI are largely undefined 42 112. However, the cross-industry finding that no provider publishes severity or probability scores 36suggests an opportunity: MedBio could differentiate by establishing clear, published thresholds for seal-level decisions, creating a quantification template for the field. The convergence of adversarial testing, health equity auditing, and biosecurity quarantine within a single governance prototype represents an integration opportunity rarely observed externally, where these functions are typically siloed 28 119. Realizing this potential depends on closing the identified gaps through formalized upstream review, external oversight, and quantified capability thresholds that would transform the current quarantine architecture from a principled declaration into an auditable governance system. ## 8. Regulatory Landscape Positioning

8.1 United States

8.1.1 The FDA Total Product Lifecycle Framework

The U.S. Food and Drug Administration (FDA) has restructured its approach to artificial intelligence and machine learning (AI/ML) medical devices around a Total Product Lifecycle (TPLC) paradigm, acknowledging that traditional static-device regulation is ill-suited for adaptive AI technologies. In draft guidance issued January 7, 2025, the agency emphasized a holistic view spanning design, validation, and post-market surveillance for AI-enabled device software functions 55. The FDA’s own assessment captures the structural challenge: the agency’s “traditional paradigm of medical device regulation was not designed for adaptive artificial intelligence and machine learning technologies” 17.

The cornerstone innovation within the TPLC framework is the Predetermined Change Control Plan (PCCP), finalized December 3, 2024, which enables manufacturers to pre-authorize planned modifications within a single marketing submission, thereby avoiding new submissions for each significant update . The PCCP mechanism applies across all premarket pathways — 510(k), De Novo, and Premarket Approval (PMA) — and was authorized statutorily by the Food and Drug Omnibus Reform Act (FDORA) of 2022 (Section 515C of the Federal Food, Drug, and Cosmetic Act).

Adoption data illustrates both the mechanism’s significance and its early stage. As of December 20, 2024, the FDA had authorized 1,016 AI/ML-enabled medical devices, of which 53 included PCCPs; of those, 15 were AI/ML-enabled devices specifically leveraging the PCCP framework  . This represents approximately 1.5% of all authorized AI/ML devices — indicating that while the pathway exists, broad adoption remains limited. The PCCP’s relevance to MedBio is prospective: if the Sentinel Stack advances toward clinical validation, pre-authorizing adaptive changes through a PCCP would be the regulatory standard for iterative model improvement.

Complementing the PCCP, the FDA’s Good Machine Learning Practice (GMLP) principles — published jointly with the UK Medicines and Healthcare products Regulatory Agency (MHRA) and Health Canada in 2021 — establish foundational expectations for AI device development, including clearly defined intended use, representative clinical data, robust software engineering, and human-AI interaction design 121.

8.1.2 Clinical Decision Support Guidance and Research-Only Positioning

The FDA’s updated final guidance on Clinical Decision Support (CDS) Software, published January 2026, clarifies the boundary between regulated clinical tools and exempt research software . Section 3060(a) of the 21st Century Cures Act of 2016 excludes certain software from the definition of a medical device, specifically including software that “supports or provides medical recommendations to a health care professional, on the condition that the software allows the provider to independently review how those recommendations were made” . The 2026 update adopts a deregulatory posture, with the agency exercising enforcement discretion for software producing a single clinically appropriate treatment option (previously requiring multiple options) .

The MedBio Sentinel Stack’s explicit research-only positioning — with no clinical claims, no patient data processing, and no diagnostic or treatment intent — falls squarely outside the device definition under 21 U.S.C. § 321(h). The system processes published biomedical literature rather than patient data, and its outputs are framed as research evidence organization rather than clinical recommendations. As the American College of Radiology noted in its assessment of the 2026 CDS guidance, the critical distinction is whether a tool processes medical images or diagnostic data for patient-specific recommendations; software analyzing publicly available literature without patient-specific output generally falls outside FDA jurisdiction .

However, this exemption is not absolute. The boundary between research tool and clinical decision support is actively scrutinized, and disclaimers alone do not determine regulatory status — actual function and use case govern classification. A research AI system that is subsequently used to inform clinical decisions, even without explicit clinical claims, may attract regulatory attention based on real-world use patterns rather than stated intent.

8.1.3 The Software Bill of Materials Gap

Section 524B of the Federal Food, Drug, and Cosmetic Act, enacted under FDORA 2022 and effective since October 2023, mandates that manufacturers of cyber devices submit a Software Bill of Materials (SBOM) with any premarket submission. The FDA may refuse to accept submissions lacking SBOMs in SPDX or CycloneDX format. MedBio’s documentation lists SBOM generation as “planned for E4” — the independent reproduction milestone — creating a gap between current capability and emerging baseline expectation 121.

Unlike complex regulatory hurdles, SBOM generation is a solved technical problem with automated tooling (Syft, Trivy, CycloneDX plugins) capable of producing compliant output. Delaying SBOM generation to E4 represents a missed opportunity to close a concrete regulatory gap with minimal effort and to signal proactive security governance to reviewers and funding bodies.

8.2 European Union

8.2.1 EU AI Act Risk Classification for Medical AI

The European Union’s Artificial Intelligence Act (Regulation 2024/1689), which entered into force on August 1, 2024, adopts a risk-based classification framework in which AI systems embedded in regulated medical products are automatically classified as “high-risk” under Article 6 and Annex II . This classification — the highest risk tier for permitted AI uses — triggers comprehensive compliance obligations including risk management systems, data governance, transparency, human oversight, accuracy and robustness testing, and post-market monitoring.

Medical device AI may be classified as high-risk through two routes: Article 6(1) combined with Annex I, covering AI systems that are themselves medical devices under the Medical Devices Regulation (MDR) 2017/745 or In Vitro Diagnostic Regulation (IVDR) 2017/746; and Annex III Category 5, covering AI systems determining access to essential healthcare services . The distinction matters for compliance timelines. While core high-risk obligations under the AI Act apply from August 2, 2026, AI systems regulated as medical devices under MDR/IVDR benefit from a staggered deadline of August 2, 2027 29.

Non-compliance carries substantial penalties: up to EUR 35 million or 7% of global annual revenue for prohibited AI practices, up to EUR 15 million or 3% for high-risk AI non-compliance, and up to EUR 7.5 million or 1% for supplying incorrect information 23.

8.2.2 The Narrow Research Exemption

Article 2(6) of the EU AI Act excludes AI systems “specifically developed and put into service for the sole purpose of scientific research and development.” This exemption is substantially narrower than commonly assumed and carries practical constraints that directly affect MedBio’s distribution strategy .

A critical interpretive issue concerns the act of publishing AI models on open repositories. An academic preprint analyzing AI Act applicability to research practices concluded that “uploading the models and code might not belong to the core research activity… the act of publishing a system, in other words, placing it on the market or making it available on the EU market, falls out of the scope of the scientific research exception” 22. This interpretation is reinforced by the AI Act’s definition of “making available on the market” as “supplying… for distribution or use on the Union market in the course of a commercial activity, whether in return for payment or free of charge” — language broad enough to encompass publication in academic or professional contexts 22.

A peer-reviewed analysis in npj Digital Medicine confirms this narrow reading: AI systems used strictly in laboratory environments generally remain exempt, but once deployed in practical applications such as healthcare diagnosis, they fall outside the exemption . Article 2(8) provides a separate exemption for research and development activity prior to placing a system on the market, though Recital 25 clarifies that this does not extend to product-oriented research intended for future commercial deployment 129.

The open-source exemption under Article 2(12) offers no refuge for high-risk systems: the AI Act explicitly states that open-source licensing does not exempt systems “placed on the market or put into service as high-risk AI systems” . For MedBio, this means that even if the Sentinel Stack is released under a permissive open-source license, the act of publication on platforms accessible to EU users could trigger compliance obligations if the system is construed as a high-risk medical AI system placed on the market.

The practical implication is a jurisdiction-specific deployment strategy. In the United States, the research exemption is well-established through the 21st Century Cures Act. In the European Union, the same system faces uncertainty about whether publication constitutes “placing on the market,” with penalty exposure of up to EUR 15 million or 3% of global revenue for high-risk non-compliance 29 22.

8.2.3 MDCG 2025-6: The Dual Compliance Pathway

On June 19, 2025, the Medical Device Coordination Group (MDCG) published MDCG 2025-6 (jointly with AIB 2025-1), providing definitive guidance on the interaction between the MDR/IVDR and the AI Act . The guidance confirms that both frameworks apply simultaneously and complementarily: the MDR/IVDR governs safety, performance, and clinical efficacy, while the AI Act governs how the AI was built, trained, validated, and governed — compliance with one does not fulfill the other 29.

Importantly for manufacturers, MDCG 2025-6 clarifies that only one technical documentation file and one conformity assessment via the MDR/IVDR route are required; AI Act obligations should be integrated into existing documentation rather than creating parallel systems . This streamlines compliance but adds new AI-specific elements — data governance plans, algorithm transparency documentation, performance monitoring protocols, and human oversight mechanisms — to the established MDR technical file structure.

For MedBio, MDCG 2025-6 defines the compliance bar should the system ever transition from research-only to clinical use in the EU: a dual framework requiring both MDR conformity assessment and AI Act high-risk system compliance, integrated into a single documentation package but addressing two distinct regulatory objectives.

The table below summarizes the key differences between U.S. and EU regulatory pathways as they apply to research-stage medical AI systems.

Dimension

FDA (United States)

EU AI Act + MDR

Core framework

Total Product Lifecycle (TPLC) 17

Risk-based classification (Article 6/Annex II) 127

Legal basis

Guidance-based (non-binding)

Legally binding regulation with penalties up to EUR 35M 23

Premarket pathway

510(k), De Novo, PMA

Conformity assessment + Notified Body (MDR) 29

AI change management

PCCP (voluntary, pre-authorized) 120

Substantial change notification required 133

Research exemption

Implicit via device definition exclusions (21st Century Cures Act) 124

Explicit but narrow (Article 2(6)); publication may trigger obligations 22

Open-source treatment

No special exemption; function determines status

Exemption void for high-risk systems (Article 2(12)) 131

Extraterritorial scope

Limited to U.S. market placement

Applies to any AI system placed on the EU market globally 29

Post-market surveillance

Mandatory but pathway-specific

Continuous surveillance + AI-specific logging 127

Key guidance

TPLC draft (Jan 2025); CDS final (Jan 2026) 55 123

MDCG 2025-6 (Jun 2025); full compliance Aug 2027 132 29

The divergence between the two jurisdictions is substantial. The FDA operates primarily through guidance documents that articulate expectations without the force of regulation, relying on premarket submission pathways developed for static medical devices and progressively adapted for AI. The EU AI Act, by contrast, creates a directly applicable legal obligation with defined penalties, extraterritorial reach, and a dual compliance structure that overlays AI-specific governance requirements onto existing medical device regulation. For a research-stage system like the MedBio Sentinel Stack, the practical effect is that U.S. operation carries lower regulatory risk provided non-clical positioning is maintained, while EU distribution requires careful legal analysis of whether publication triggers compliance obligations.

8.3 Global Convergence

8.3.1 FDA-EMA Joint Principles: Transatlantic Harmonization

On January 14, 2026, the FDA and the European Medicines Agency (EMA) jointly published “Guiding Principles of Good AI Practice in Drug Development,” establishing ten shared principles for AI use across the medicines lifecycle — from nonclinical research through clinical trials, manufacturing, and post-marketing surveillance 25. This represents the first formal transatlantic harmonization on AI governance in health and signals an accelerating trend toward unified global standards.

The ten joint principles — human-centric by design, risk-based approach, adherence to standards, clear context of use, multidisciplinary expertise, data governance and documentation, model design and development practices, risk-based performance assessment, lifecycle management, and clear essential information — are explicitly framed as a “foundation that will evolve alongside the technology” rather than prescriptive requirements . For research-stage systems, alignment with these principles demonstrates forward-looking governance that anticipates emerging regulatory expectations across both jurisdictions simultaneously.

The harmonization is particularly relevant to MedBio’s positioning because the principles apply to AI in evidence generation, not solely to approved clinical devices. A system that organizes biomedical evidence, maintains transparent documentation, and follows lifecycle management practices is already operating within the spirit of these converging standards, regardless of its explicit research-only status.

8.3.2 IMDRF GMLP and the MHRA AI Airlock

The International Medical Device Regulators Forum (IMDRF) finalized its Good Machine Learning Practice (GMLP) document (N88, 2025), establishing ten guiding principles for AI-powered medical devices including clearly defined intended use, robust software engineering, representative clinical data, human-AI interaction considerations, and continuous post-market monitoring . The IMDRF framework builds on the 2021 FDA/MHRA/Health Canada GMLP principles and extends them to a broader international context, creating a de facto global quality standard for medical AI development.

In parallel, the UK Medicines and Healthcare products Regulatory Agency (MHRA) has advanced the world’s first regulatory sandbox for AI as a Medical Device through its AI Airlock program. Following a pilot phase completed in March 2025, Phase 2 concluded in May 2026 with the program securing GBP 1.2 million per year in funding from the Department of Health and Social Care for 2026-2029 . Key recommendations from Phase 2 include developing PCCP guidance for AI medical devices, updating software qualification guidance for AI considerations, establishing performance evaluation guidance for AI-powered in vitro diagnostics, and exploring ecosystem-wide governance approaches 136.

The AI Airlock represents the most proactive regulatory approach globally — rather than applying existing frameworks to new technology, the MHRA is creating a controlled environment to learn how AI medical devices behave in practice and to evolve regulation based on empirical evidence. For research-stage systems, the AI Airlock framework suggests that proactive regulatory engagement, even before clinical intent is established, is increasingly expected as a marker of responsible development.

8.3.3 WHO Ethics Guidance: Governance Beyond Regulation

The World Health Organization (WHO) has established governance expectations for AI in health that apply regardless of regulatory status. The 2021 “Ethics and Governance of Artificial Intelligence for Health” guidance, supplemented by a 2024 document on large multi-modal models (LMMs), recommends that regulators require AI system performance to be tested through prospective randomized trials rather than comparison to existing datasets alone 32. The guidance establishes six core ethical principles: protecting autonomy, promoting human well-being and safety, ensuring transparency and explainability, fostering responsibility and accountability, ensuring inclusiveness and equity, and promoting sustainability.

Critically, WHO recommends that “government regulators should require the transparency of certain aspects of an AI technology, while accounting for proprietary rights, to improve oversight and assessment of safety and efficacy. This may include an AI technology’s source code, data inputs and analytical approach” 32. This transparency expectation aligns with MedBio’s open research orientation but sets a standard that the current prototype does not fully meet — the absence of model cards, datasheets, and formal transparency documentation represents a gap between WHO recommendations and current implementation.

The WHO framework operates normatively rather than legally: failure to comply does not carry penalties, but it affects credibility, funding eligibility, and collaboration opportunities. Funding bodies, academic partners, and institutional review boards increasingly reference WHO principles as baseline expectations for responsible AI development in health.

The regulatory timeline below places these converging frameworks in chronological context, illustrating the accelerating pace of medical AI governance development from 2016 through 2035.

Date

Milestone

Jurisdiction

Relevance to MedBio

2016

21st Century Cures Act — CDS/software exemptions 124

United States

Establishes research exemption for non-clinical software

2021

FDA/MHRA/Health Canada GMLP Principles 121

International

Foundational quality standard for medical AI development

2021

WHO Ethics and Governance of AI for Health 32

Global

Ethics expectations apply regardless of regulatory status

2022

FDORA — PCCP statutory authority (Section 515C)

United States

Enables pre-authorized adaptive AI modifications

2024

EU AI Act enters force (Aug 1) 29

European Union

High-risk classification for medical AI; penalties defined

2024

FDA PCCP Final Guidance for AI (Dec 3) 120

United States

Pre-authorized change mechanism available across all pathways

2024

WHO LMM Guidance (Jan 18) 32

Global

Extends ethics framework to large multi-modal models

2025

FDA TPLC Draft Guidance (Jan 7) 55

United States

Lifecycle governance expectations for AI-enabled devices

2025

MDCG 2025-6 Published (Jun 19) 132

European Union

Confirms dual MDR+AI Act compliance pathway

2025

EHDS Regulation enters force (Mar 26) 

European Union

Enables cross-border health data access for research

2026

FDA-EMA Joint AI Principles (Jan 14) 25

Transatlantic

First harmonized U.S.-EU governance framework

2026

FDA CDS Final Guidance Updated (Jan) 123

United States

Clarifies research vs. clinical decision support boundary

2026

Core high-risk AI obligations apply (Aug 2) 29

European Union

General high-risk AI compliance deadline

2027

MDR/IVDR AI devices — Article 6(1) applies (Aug 2) 29

European Union

Full compliance deadline for AI medical devices

2027–2029

ICH harmonization anticipated

Global

Expected unified international standard for AI in health

The timeline reveals an accelerating regulatory cadence: six major milestones between 2016 and 2022, followed by twelve between 2024 and 2027. This compression reflects both technological urgency — the rapid deployment of AI in clinical settings outpacing governance frameworks — and institutional response, with regulators, standards bodies, and international organizations acting in parallel to establish guardrails. The FDA-EMA joint principles, IMDRF GMLP N88, MDCG 2025-6, and MHRA AI Airlock all converged within an 18-month window (mid-2025 to early 2026), signaling a global consensus on the core elements of responsible medical AI governance.

For the MedBio Sentinel Stack, this convergence has dual implications. First, the narrowing gap between research expectations and regulatory requirements means that governance practices implemented now — transparency documentation, data governance protocols, bias assessment frameworks — will likely become mandatory within the system’s development horizon. Second, the harmonization of standards across jurisdictions reduces the compliance burden of multi-market operation, since practices aligned with FDA-EMA joint principles and IMDRF GMLP will satisfy the core expectations of both U.S. and EU frameworks. A research prototype that embeds these principles from inception, even when not yet legally required, positions itself advantageously for the transition from research exemption to regulated clinical use that the E5–E6 maturity milestones anticipate. ## 9. Competitive Landscape & Failure Pattern Analysis

The biomedical AI sector has attracted more than $20 billion in venture and corporate investment over the past decade, yet it has also produced some of the most expensive technology failures in modern history. The competitive landscape MedBio enters is defined less by successful incumbents than by the wreckage of initiatives that collapsed under the weight of their own ambition. Understanding these failures — and the governance deficits that caused them — is essential for positioning MedBio’s alternative approach. This chapter analyzes the consistent failure pattern linking IBM Watson Health, Babylon Health, Olive AI, and the Epic Sepsis Model; maps the current competitive landscape of open-source biomedical AI frameworks; and demonstrates why MedBio’s governance-first, research-only positioning occupies a gap that no existing project fills.

9.1 The Capability-First Failure Pattern

The dominant failure mode in biomedical AI is not technical insufficiency but governance failure — the systematic prioritization of capability over validation, scale over evidence, and market expansion over accountability. Four high-profile cases illustrate this pattern with remarkable consistency.

IBM Watson Health: Governance Fragmentation at Scale. IBM’s Watson for Oncology initiative consumed over $4 billion in acquisition and development costs before its termination in 2021, when 7,000 employees were laid off or reassigned and the technology was liquidated for a price reported at roughly 20% of the company’s data acquisition costs alone. 7The system’s core technical limitation was not data processing speed but contextual interpretation: Watson “depended heavily on curated training data and manually encoded decision logic” and “functioned less as a self-learning AI platform and more as a structured knowledge base that required continuous human intervention.” 4The MD Anderson Cancer Center partnership consumed approximately $62 million without producing a clinically usable system. 4The governance failure was structural. As the program expanded across research, product development, consulting, and partnerships, accountability became “increasingly diffuse, as the program spanned research, product development, consulting, and partnerships, with each component contributing to the overall system but none holding full responsibility for its outcomes.” 4IBM selected “overly ambitious targets — such as cancer treatment and drug discovery — but failing to engage deeply enough in the science to build products that would demonstrably improve outcomes.” Capability scaled globally before validation occurred locally.

Babylon Health: Clinical Claims Without Clinical Evidence. Babylon Health reached a valuation of $4.2 billion before collapsing into bankruptcy in 2023, its failure described by industry observers as comparable to Theranos in its gap between promise and performance. 5The company’s AI chatbot was marketed as capable of diagnosing health issues “as well as a human doctor” — claims that were “widely disputed and the methods of evaluation utilized by Babylon discredited.” 5The Lancet concluded that Babylon’s study “does not offer convincing evidence that its Babylon Diagnostic and Triage System can perform better than doctors in any realistic situation.” 5Empirical testing validated these criticisms. A peer-reviewed study found Babylon’s symptom checker achieved only 32.0% diagnostic accuracy, compared with 70.5% for Ada Health and 82.1% for general practitioners. Yet the company classified its product as a Class 1 medical device in the United Kingdom — a category requiring no regulatory approval — enabling deployment without clinical validation. 5Internally, corporate culture prioritized “blitzscaling” over rigor: three teams worked on three mutually incompatible versions of the symptom checker simultaneously, and a data scientist reportedly slept in the office to build a mock-up before a BBC filming visit. Olive AI: AI Washing and Governance Vacuum. Olive AI raised $902 million and reached a $4 billion valuation before shutting down in October 2023. 6KLAS Research assigned the company a “C” rating, citing misleading claims and underperformance. 6The core problem was a fundamental misrepresentation of capabilities: “Despite AI branding, Olive’s platform was primarily built on brittle RPA scripts that failed to scale or integrate seamlessly with healthcare systems. The company overpromised its technical capabilities while underinvesting in resilience, interoperability, and product support.” 6Olive scaled rapidly across disparate markets, pursuing growth without delivering consistent return on investment, lacking rigorous outcome tracking or validation infrastructure.

Epic Sepsis Model: Deployment Before Validation. Epic Systems’ Sepsis Prediction Model (ESM), deployed across hospital systems internationally, missed two in every three sepsis cases, with 86% of alerts being false alarms. An external validation study found hospitalization-level area under the curve (AUC) of 0.63 — substantially below Epic’s reported 0.76-0.83 range. The failure was attributed to the absence of pre-implementation validation: “Pre-implementation validation would have caught it.” 141Academic analysis linked the ESM failure to the same pattern as IBM Watson, where “both were marketed on vendor reputation (IBM and Epic) but lacked peer-reviewed validation before hospitals adopted the technologies.” Pattern Synthesis. These four failures, spanning $9 billion in combined investment losses, share a consistent causal structure that Table 9.1 summarizes.

Factor

IBM Watson Health

Babylon Health

Olive AI

Epic Sepsis Model

Scale of Loss

~$4B in acquisitions + development 7

$4.2B valuation → bankruptcy 5

$902M raised, shutdown 6

Ongoing trust erosion, unquantified harm 141

Core Overpromise

Cancer cure via AI

GP-level AI diagnosis

5x cost reduction via “AI”

Proven sepsis detection

Evidence Gap

Hypothetical data, no real patients

32% accuracy vs. 82% GPs 139

RPA marketed as AI; no ROI validation

Internal AUC 0.63 vs. claimed 0.76-0.83 142

Governance Deficit

Accountability “increasingly diffuse” 4

Class 1 device = no approval needed

No outcome tracking or validation

No pre-implementation validation 141

Root Cause

Scale before validation

Claims before evidence

Hype before capability

Deployment before verification

MedBio Countermeasure

Research-only, no scale ambition

Explicit non-diagnostic boundary

Open-source, no ROI claims

Self-verifying artifacts, E3 verification

Table 9.1 — Failure Pattern Analysis: Capability-First Biomedical AI Collapses. Each column represents a major initiative that deployed capability before governance, with outcomes ranging from total loss to ongoing patient harm. The final row indicates how MedBio’s architectural choices directly address each failure mode.

The pattern is unambiguous: every case prioritized market presence over evidence, treated governance as a compliance afterthought, and substituted vendor reputation or marketing claims for validated performance. The FDA’s own data confirms that this pattern extends beyond headline failures. Of 950 authorized AI/ML devices, only 5% underwent prospective testing, 8% included human-in-the-loop design, and 29% incorporated any clinical testing at all. Fewer than 2% were supported by randomized clinical trials. 16The capability-first paradigm produces devices at scale but produces evidence sparingly — a structural mismatch that explains why governance failures recur.

9.2 Current Landscape

Against this backdrop of documented failures, the current open-source biomedical AI landscape presents three significant initiatives. Each addresses a genuine need, yet each leaves governance gaps that MedBio targets.

MONAI (NVIDIA): Capability-First Open-Source Imaging AI. The Medical Open Network for AI (MONAI), maintained by NVIDIA in collaboration with the NIH, King’s College London, Mayo Clinic, Memorial Sloan Kettering Cancer Center, Stanford, and more than 30 additional institutions, has achieved 9.5 million pip installs and been cited in over 5,000 publications, with 40+ models in its Zoo. 1MONAI is the undisputed standard for medical imaging AI development and deployment, distributed under the Apache 2.0 license.

MONAI’s governance architecture is process-oriented: public working groups, published roadmaps, and community decision-making. 1However, it contains no explicit red-team infrastructure, no authority boundary mechanisms to prevent clinical overreach, and no built-in verification methodology for research artifacts. MONAI is capability-first by design — it enables researchers to build and deploy imaging AI, assuming governance will be added downstream. This is not a flaw in MONAI’s design; it reflects the project’s scope. But it leaves a gap between model development and governance enforcement that MedBio’s Authority Boundary Kernel and E3 verification system address.

MedHELM: Evaluation-First Clinical AI Benchmarking. MedHELM has emerged as the definitive open-source standard for clinical AI validation, evaluating 121 clinical tasks across 22 subcategories spanning clinical decision support, note generation, patient communication, research assistance, and administrative functions. 2In 2026, the project transitioned to independent community-led governance under Pacific AI’s technical stewardship, retaining its Apache 2.0 license. 2MedHELM’s positioning is evaluation-first: it benchmarks clinical AI performance on real-world tasks and provides standardized metrics for comparison. It does not, however, enforce governance boundaries, verify research artifact integrity, or organize evidence. MedHELM evaluates “what works in clinical settings”; it does not ask “what evidence is trustworthy” or “whether a system should operate at all.” The gap between evaluation and governance enforcement is the space MedBio’s evidence-organizing, boundary-enforcing architecture occupies.

CHAI Blueprint: Principles-Only Governance. The Coalition for Health AI (CHAI) released its Blueprint for Trustworthy AI Implementation Guidance in 2023, covering useful, safe, accountable, explainable, fair, secure, and privacy-enhanced AI principles. 3CHAI’s membership includes 150+ organizations — Johns Hopkins, Duke, Mayo Clinic, Google, Microsoft, Stanford — with federal observers from the FDA, ONC, NIH, and OSTP. 3The CHAI Blueprint represents multi-stakeholder consensus on what trustworthy AI “should” look like. It does not, however, include any open-source implementation, any code-level enforcement mechanism, or any technical verification system. The gap between principled guidance and implemented governance is precisely the gap MedBio attempts to fill. Where CHAI recommends transparency, MedBio’s sealed artifacts with cryptographic hash verification attempt to operationalize it. Where CHAI calls for accountability, MedBio’s E3 verification levels attempt to implement it.

9.3 MedBio’s Differentiated Position

MedBio occupies a position in the biomedical AI landscape that no other project fills. The combination of governance-first architecture, research-only scope, evidence-organizing function, self-verifying artifacts, and explicit non-competition with clinical products creates a unique niche with minimal direct competition. 1 2 3Four Gaps MedBio Fills. The analysis of failed initiatives and current frameworks reveals four structural gaps in the landscape.

First, open-source governance infrastructure. The landscape has principles (WHO, CHAI, NIST), models (MONAI, Hugging Face), and evaluations (MedHELM, FDA) — but it lacks an open-source enforcement layer that defines “what is enforced” rather than “what should happen” or “what can be built.” MedBio’s Authority Boundary Kernel, 155 red-team probes, and E3 verification system (E3 Verified, E3-Candidate, SEALED, Quarantined) constitute a technical attempt at this enforcement layer.

Second, research-only evidence organization with built-in boundaries. The 388 AI tools identified for evidence synthesis in a 2026 scoping review are predominantly either commercial and subscription-based (Elicit, Consensus, Paperguide) or focused on systematic review workflow rather than governance (Rayyan, Covidence). Only 31.4% were open-source or free. 145MedBio adds an explicit governance architecture to evidence organization that these tools lack, while maintaining open-source availability.

Third, explicit non-competition with clinical products. No major biomedical AI platform positions itself as explicitly non-competitive with clinical products. The commercial incentive invariably pushes toward diagnostic claims, treatment recommendations, or clinical decision support — the very domains where governance failures have caused the greatest harm. MedBio’s research-only stance places it outside FDA medical device regulation, outside EU AI Act high-risk classification, and outside the liability framework that has destroyed predecessors.

Fourth, biosecurity-aware research infrastructure. MedBio’s Quarantined classification for biosecurity modules addresses AI-bio convergence risks that most frameworks ignore. The Global Risk Index for AI-enabled Biological Tools has indexed over 1,100 tools, with 13 flagged as “Red” requiring immediate action, and 61.5% of red-flagged tools are fully open-sourced. 109MedBio’s explicit wetlab exclusion and quarantine architecture represent a technical implementation of biosecurity governance that the Biosecurity Handbook recommends but few projects operationalize.

Dimension

MONAI

MedHELM

CHAI Blueprint

MedBio Sentinel Stack

Primary Focus

Medical imaging AI development

Clinical AI evaluation

Trustworthy AI principles

Governance + evidence organization

Paradigm

Capability-first

Evaluation-first

Principles-only

Governance-first

Open Source

Yes (Apache 2.0) 1

Yes (Apache 2.0) 2

No (document only) 3

Yes (intended Apache 2.0)

Governance Layer

Community process

None (evaluates others)

Recommendations only

Authority Boundary Kernel + E3 verification

Clinical Claims

Provides deployment tools

Benchmarks clinical AI

Addresses clinical AI

Explicitly none — research-only

Red-Team Infrastructure

None

None

None

155 probes built into architecture

Self-Verifying Artifacts

Reproducible bundles

N/A (evaluates externally)

N/A (guidance document)

Sealed artifacts with hash verification

Evidence Organization

Model Zoo (40+ models)

121-task benchmark suite

Principles framework

Patient Evidence OS + domain modules

Relation to MedBio

Complementary: MedBio adds governance

Complementary: MedBio adds evidence org

Complementary: MedBio implements principles

—

Table 9.2 — Competitive Positioning Matrix. MedBio does not compete with any of these initiatives; it complements each by adding a governance or implementation dimension that the other lacks. No existing project combines governance-first architecture with open-source availability, evidence-organizing function, and explicit non-competition with clinical products.

Complementary, Not Competitive. MedBio’s relationship to each major initiative is additive rather than substitutive. MedBio could use MONAI for imaging evidence within its governance framework; MONAI lacks the governance layer that MedBio provides. MedBio could feed organized evidence into MedHELM evaluations; MedHELM lacks MedBio’s evidence organization and boundary enforcement functions. MedBio attempts to implement CHAI’s principles in executable code; CHAI lacks any open-source implementation. This complementarity is strategically significant for investors and funding bodies: it means MedBio does not need to displace entrenched incumbents to find adoption, but can rather integrate with them.

Unique Value Proposition. The intersection of six characteristics — open-source, governance-first, research-only, evidence-organizing, self-verifying, and explicitly non-competitive — defines a position that the cross-dimensional analysis confirms has no direct competitor. 1 2 3The primary risk is not competition but market definition: because no existing project occupies this niche, there is also no proven market demand for it. The governance vacuum created by regulatory mandates (EU AI Act), documented failures (IBM Watson, Babylon, Olive), and open-source gaps (MONAI, MedHELM, CHAI) suggests the demand exists but is latent rather than expressed. 1 7 5The timing window is favorable but not indefinite. As established players add governance layers — MONAI incorporating verification features, CHAI producing implementations, or MedHELM expanding beyond evaluation — MedBio’s first-mover advantage diminishes. The next 12 to 18 months appear critical for establishing independent verification (the E4 milestone) and public release before the gap closes. The analysis suggests that MedBio’s governance-first approach directly inverts the pattern that destroyed its predecessors — but faces the opposite risk: governance infrastructure without sufficient demonstrated utility to attract sustained adoption. The failures of the capability-first era provide MedBio with both its rationale and its cautionary mirror. ## 10. Cross-Dimension Insights & Recommendations

The preceding nine chapters examined the MedBio Sentinel Stack v0.6 through ten independent research dimensions — governance architecture, safety boundaries, evidence management, adversarial resilience, disease modeling, health equity, biosecurity, regulatory positioning, maturity models, and competitive landscape. No single dimension, considered in isolation, yields a complete picture of the system’s strengths, gaps, or strategic trajectory. This final chapter synthesizes those parallel analyses into cross-cutting insights that emerge only at the intersection of multiple domains, identifies the critical tensions that MedBio must navigate, and presents a prioritized recommendation matrix with explicit impact, effort, and risk ratings for each action item.

The synthesis rests on a cross-verification engine that classified 25 distinct findings into confidence tiers: 10 high-confidence findings (confirmed by two or more independent sources), 6 medium-confidence findings (supported by one authoritative source), 4 low-confidence findings (weak or single-source claims), and 5 conflict zones where evidence points in divergent directions. The analysis that follows privileges high-confidence findings, flags medium-confidence inferences with appropriate hedging, and foregrounds the conflict zones as the most consequential decision points for MedBio’s path forward.

10.1 Strategic Insights

10.1.1 Governance Vacuum Advantage: The 12–18 Month Timing Window

The most significant strategic insight to emerge from cross-dimension analysis is that MedBio has entered a uniquely favorable timing window where governance-first biomedical AI is simultaneously mandated by regulators, demanded by the failure of capability-first projects, and absent from open-source offerings. Three converging forces create this window.

First, regulatory mandates are hardening. The EU AI Act, adopted in 2024 with phased implementation through 2026–2027, classifies most clinical AI systems as high-risk, imposing comprehensive obligations including lifecycle risk management, data governance, technical documentation, and post-market monitoring 31. The FDA’s January 2025 Total Product Lifecycle (TPLC) guidance for AI-enabled devices and the January 2026 Clinical Decision Support Software guidance both move toward governance-centric regulation 33 123. The NIST AI Risk Management Framework has become, in the assessment of healthcare governance consultants, “the de facto baseline for AI governance programme design in healthcare” 30. These mandates create demand for governance infrastructure that MedBio is attempting to supply.

Second, the failures of capability-first projects have created institutional demand for governance. IBM Watson Health ($4 billion loss), Babylon Health ($4.2 billion valuation to bankruptcy), Olive AI ($902 million shutdown), and Epic’s Sepsis Model (67% miss rate, 86% false alarm rate) all share a common root cause: governance deficits that allowed systems to scale before their core assumptions were validated 4 5 6 141. The pattern is quantifiable — fewer than 2% of FDA-cleared AI/ML devices were supported by randomized clinical trials, and 99.1% provided no socioeconomic data in submissions 16 41. These documented failures have made governance a procurement consideration, not merely a compliance afterthought.

Third, the open-source landscape contains no direct competitor combining governance-first architecture with research-only positioning. MONAI (NVIDIA) is capability-first, focused on model development and deployment with 9.5 million pip installs but no explicit red-team infrastructure or authority boundary mechanisms 1. MedHELM is evaluation-first, benchmarking clinical AI performance rather than organizing evidence or enforcing boundaries 2. CHAI provides principled guidance but no open-source implementation 3. WHO guidance establishes normative frameworks without technical execution 32. This competitive gap analysis (Chapter 9) confirms that MedBio occupies a genuine niche with no direct peer.

The window, however, will close. MONAI could add governance features. CHAI could produce concrete implementations. Established players with resources could replicate MedBio’s positioning. The next 12–18 months — before the EU AI Act’s August 2027 full enforcement deadline for medical devices — represent the critical period during which MedBio must achieve E4 independent verification and public release to establish first-mover credibility. Acceleration of the E4 milestone is therefore not merely a project management preference but a strategic imperative dictated by competitive dynamics.

10.1.2 Verification Credibility Ceiling: Self-Reported Claims Cap Adoption

The second strategic insight is structural: MedBio’s most significant barrier to adoption is not technical capability but the impossibility of verifying self-reported safety claims. Every dimension of analysis surfaces the same limitation. The 155 red-team probes with 0 leaks and 0 breaches are self-reported 8. The 102 of 102 test pass claim is self-reported. The 186-file manifest verification is self-reported. The SHA-256 hash integrity check is self-executed. The 20–30 minute reproduction time estimate is self-reported with no independent confirmation.

The AI auditing literature identifies this as a systemic problem: “Internal evaluations of frontier AI systems tend to be insufficient along two distinct but reinforcing dimensions: (1) limits in frontier AI developers’ abilities to fully understand, anticipate, and characterize the external risks of systems they develop, and (2) misaligned incentives” 8. An independent evaluation of 12 major AI providers’ safety frameworks found that even the highest-scoring (G42, at 90%) committed only to “annual external audits,” while Anthropic (75%) explicitly limited scope to “procedural compliance, not substantive outcomes” 53. MedBio’s current position — self-reported results with E4 as a future escape hatch — places it below the external audit commitments of frontier AI providers, yet its claims (0% leakage) are stronger than any published benchmark would predict.

The credibility ceiling operates as follows: prospective adopters (research institutions, funding bodies, consortium partners) cannot distinguish between (a) a system that genuinely achieves 0% leakage through superior architecture and (b) a system that achieves 0% leakage through insufficient testing scope or undiscovered failure modes. The 155-probe count sits at the lower end of published benchmarks, which range from 160 (medRxiv 2026) to 18,000 (CARES-18K) prompts 12 20. The JAMA 2025 study found 94.4% prompt injection success against commercial medical LLMs 15; the DAS 2026 framework found a 94% median jailbreak rate 47. MedBio’s 0% claim, if independently verified, would represent an extraordinary outlier — but without verification, it cannot be distinguished from a testing artifact.

The E4 gate is the designed resolution, but cross-dimension analysis suggests the E4 protocol as currently specified may be too light to provide meaningful independent validation. The 20–30 minute reproduction protocol 20is significantly lighter than EU notified body assessment, ISO 42001 third-party audit, or any established conformity assessment. For E4 to credibly lift the credibility ceiling, it needs substantial strengthening: a code-level audit component, multiple independent reviewers with published results, and a protocol duration commensurate with the claims being validated.

10.1.3 E1-E6 Maturity Model Innovation: A Genuine Framework Gap

The third strategic insight is that MedBio’s E1-E6 maturity model fills a genuine gap in AI governance frameworks. Most existing maturity models — TRL, Gartner’s 5-level AI maturity, NIST AI RMF, HAIRA — implicitly assume progression toward clinical deployment. The Technology Readiness Levels (TRL) scale, adapted for medical devices by the US Army MRMC, anchors each level to FDA regulatory milestones: TRL 5 corresponds to IDE submission, TRL 6 to initial clinical investigation, TRL 8 to PMA/510(k) approval 38. Gartner’s AI maturity model culminates in “Transformational” (Level 5), where AI is “part of business DNA” 36. The HAIRA framework, while providing healthcare-specific maturity assessment, still progresses toward operational deployment 28.

MedBio’s E1-E6 explicitly does not. Its E4 milestone (independent reproduction) maps approximately to TRL 6–7, but the stated goal is research infrastructure validation, not clinical deployment. E5 (research expansion) and E6 (formal evaluation) describe a sustained research governance framework rather than a market entry pathway. This research-only pathway is the model’s distinctive contribution. However, the insight comes with a caveat: the model needs formalization. E5 and E6 are substantially under-specified compared to E1–E4, with no detailed specifications, no sustainability model, and no community governance structure defined. Publishing the E1-E6 model as a standalone academic contribution — with formal specification, peer review, and crosswalks to TRL, NIST, and HAIRA — could transform an internal project roadmap into a significant scholarly contribution independent of the software itself.

10.2 Critical Tensions

10.2.1 Safety Theater Risk: Informational-Only Design and Equity Impact

The Health Equity Pilot’s “informational only” designation, while risk-averse from a liability perspective, may constitute what the analysis terms “equity theater” — creating the appearance of equity commitment without the mechanism to achieve it. The evidence is cross-dimensional and convergent.

In the health equity dimension, a landmark study of passive medication alert systems found a 92.9% override rate, with only 7.3% of alerts deemed clinically appropriate 101. Automation bias research shows that clinicians of all expertise levels follow AI recommendations even when incorrect, and informational-only systems suffer from both being ignored (when correct) and failing to prevent errors (when the AI is wrong) 111 40. The EU AI Act, ONC HTI-1, and CMS MAO Final Rule all require active equity measures — continuous monitoring, subgroup validation, and demonstrated fairness metrics — not passive information provision 49 18. The FUTURE-AI international consensus framework (117 experts, 50 countries) establishes fairness as its first principle with 30 operational best practices, including “subgroup validation, bias auditing, representative data” 104. The HEAAL framework provides 37 step-by-step procedures for evaluating equity across 5 assessment domains 102. MedBio’s Health Equity Pilot specifies no SDOH standard (PRAPARE, Gravity Project, or other), reports no fairness metrics (DPD, EOD, GBE), documents no audit methodology, and produces no audit results.

In the safety dimension, MedBio’s architecture enforces strict boundary conditions — forbidding diagnosis, prescription, and clinical decision-making — which pushes all modules toward minimal intervention. This creates a fundamental tension: health equity goals require active, potentially error-prone intervention (identifying disparities, routing to resources, flagging bias), while safety boundaries require passive, risk-averse behavior. The current design resolves this tension in favor of safety, potentially at the expense of equity impact. The analysis does not conclude that MedBio should abandon its safety-first posture, but rather that the Health Equity Pilot needs explicit redesign: either commit to active intervention with appropriate safeguards or acknowledge the module’s limited impact and reallocate resources.

10.2.2 Regulatory Asymmetry: US-Safe but EU-At-Risk

Cross-dimension analysis reveals a pronounced jurisdictional asymmetry in MedBio’s regulatory exposure. In the United States, the 21st Century Cures Act provides clear exemptions for non-clinical research software, and MedBio’s explicit non-device, non-diagnostic, non-treatment positioning falls comfortably within FDA exemptions for software that “displays, analyzes, or prints medical information” without interpreting patient data for diagnosis 124. The January 2026 FDA CDS guidance update, which exercises enforcement discretion for single-recommendation clinical decision support, further widens the research software safe harbor 123.

In the European Union, the picture is more uncertain. EU AI Act Article 2(6) provides a scientific research exemption, but the exemption is narrower than commonly assumed: it applies only to AI systems “developed or put into service” solely for scientific research, and the act of publishing models on open repositories may constitute “placing on the market,” which triggers compliance obligations 127 29. The MDCG 2025-6 guidance clarifies that AI-powered medical devices are subject to overlapping MDR and AI Act frameworks simultaneously, with penalties for high-risk non-compliance reaching EUR 15 million or 3% of global annual revenue 132 23. The EHDS Regulation (in force March 2025) adds an additional data governance layer 29.

This asymmetry is not a flaw in MedBio’s design but a jurisdictional reality that requires jurisdiction-specific release strategies. The implication is clear: prioritize US-based research partnerships and independent verification, secure an EU legal opinion before any E4 publication that might trigger “placing on the market” obligations, and consider maintaining separate release artifacts for US and EU research audiences.

10.2.3 Chimera Paradox: Sealed Content Prevents Evaluation of Claims

Project Chimera / SYN-05’s sealed/quarantined status simultaneously protects against dual-use risk and creates a transparency paradox. The biosecurity dimension analysis found that if Chimera is genuinely non-operational (no sequences, no wetlab, no manufacturing), then there is no dual-use risk to protect against — making the seal unnecessary. If there is operational dual-use risk, then the seal prevents evaluation of whether the risk is adequately managed. Either way, the current approach creates what the analysis terms an “epistemic deadlock.”

The external biosecurity landscape supports this assessment. The BDL-4 framework (endorsed by 100+ researchers at the 50th Asilomar Conference) requires government pre-publication review for data that could enable AI to design enhanced pandemic-potential variants 102. RAND SL-5 security levels require completely isolated setups disconnected from the external world 99. MedBio’s quarantine does not meet either standard, yet its existence implies that the content warrants protection. The FDA/EMA joint principles (January 2026) on synthetic data require “clear, essential information for users” — a principle that sealed content inherently cannot satisfy 110.

The resolution is binary: either publish Chimera metadata (risk taxonomy, design rationale, scope of included/excluded content) to enable external evaluation, or remove Chimera entirely from the prototype if it is genuinely non-operational. The current halfway state — sealed content with claims about its security that cannot be verified — provides neither security nor transparency.

10.3 Prioritized Recommendations

The cross-dimension analysis yields 14 actionable recommendations organized into four time horizons. Each recommendation is rated across three dimensions: impact (1–5, where 5 is transformational), effort (1–5, where 5 is prohibitive), and risk (1–5, where 5 is existential). The impact-to-effort ratio identifies the highest-value actions; the risk rating flags actions that require careful sequencing or mitigation.

10.3.1 Immediate Actions (0–30 Days)

Generate SBOM using standard tools. The Software Bill of Materials is the only identified gap that is simultaneously (a) legally required now — the FDA has had refusal-to-accept authority for premarket submissions lacking SBOM documentation since October 2023 under Section 524B of the FD&C Act 11 45, (b) trivially implementable — tools such as Syft, Trivy, and CycloneDX plugins can produce compliant SPDX or CycloneDX output in minutes, and (c) blocking for any future regulatory pathway. This represents the single highest-impact, lowest-effort action MedBio can take. SLSA assessment places MedBio at Level 0–1 (basic provenance exists but is not automatically generated) 20; adding an SBOM would advance toward Level 2. The recommended approach is to add SBOM generation to a CI/CD pipeline (GitHub Actions or equivalent) so that every artifact release includes an automatically generated, cryptographically signed SBOM in CycloneDX format.

Add containerization for reproducibility. The 20–30 minute reproduction claim cannot be verified without a standardized execution environment. Docker or Apptainer containers are the de facto standard for reproducible scientific computing 27and are required by the FAIR-for-AI framework for full Reusability compliance 26. A Dockerfile should be added before E4 so that independent reviewers can reproduce the environment bit-for-bit, eliminating the “works on my machine” variable that undermines reproduction claims.

10.3.2 Short-Term Actions (1–3 Months)

Strengthen E4 protocol. The E4 independent verification gate is the structural escape hatch from the credibility ceiling, but its current specification is too light to provide meaningful independent validation. The protocol should be expanded to include: (a) a code-level audit component, conducted by reviewers with access to the Authority Boundary Kernel source code to verify deterministic enforcement claims; (b) multiple independent reviewers (minimum two, preferably three) from different institutions; (c) published results with explicit scoring methodology, harm thresholds, and failure mode disclosure; and (d) a protocol duration of days, not minutes — the 20–30 minute estimate 20is appropriate for basic artifact reproduction but insufficient for a credible security audit. The ISO 42001 standard expects third-party audit for AI governance programs ; MedBio should treat E4 as a pre-certification audit rather than a quick smoke test.

Specify SDOH standard for Health Equity Pilot. The Health Equity Pilot currently lacks alignment with any recognized SDOH standard. The external landscape has coalesced around PRAPARE for screening content (standardized across ICD-10, LOINC, and SNOMED) and the Gravity Project FHIR IG for technical interoperability 15 16 17. USCDI Version 3 (effective January 2026) makes SDOH data a required component of certified health IT 18. MedBio should explicitly specify which SDOH standard it adopts, which fairness metrics it reports (DPD, EOD, GBE at minimum), and which audit methodology it follows (the provenance-based AFPR framework is directly compatible with MedBio’s cryptographic approach) 106.

Expand red-team to 500+ probes with multi-turn and demographic testing. The 155-probe count is below the median of published clinical benchmarks (690–1,800 for clinical red-teaming) 19 21. John Snow Labs’ 690-scenario evaluation found that even models scoring 0.97+ mean accuracy had minimum scores of 0.0 — complete failures on at least one safety-critical scenario 19. The medRxiv 2026 study (160 prompts) found 6.9% clinically significant harm on Claude Sonnet 4.5 12, and the DAS framework found 94% median jailbreak rates across medical LLMs 47. MedBio’s 0% claim, even if genuine, requires broader testing scope to be credible. Expansion should include: (a) multi-turn escalation sequences (the medRxiv study tested only 20 multi-turn prompts, noting the small sample) 12; (b) demographic counterfactual testing (published research documents 10–20% error amplification with demographic modifications) 19; and (c) publication of the scoring rubric, evaluator qualifications, and threshold definitions.

10.3.3 Medium-Term Actions (3–6 Months)

EU legal review for publication strategy. The regulatory asymmetry (Section 10.2.2) requires a formal legal opinion from EU counsel on whether E4 publication — including code release, model weights, or documentation — would trigger “placing on the market” obligations under the EU AI Act. The MDCG 2025-6 guidance confirms that dual MDR/AI Act compliance applies to medical device AI 132, and penalties for high-risk non-compliance reach EUR 15 million or 3% of global revenue 23. The cost of a legal opinion (typically EUR 5,000–15,000) is negligible compared to the potential exposure. This review should be completed before any European distribution or public repository publication.

Publish E1-E6 maturity model specification. The maturity model (Section 10.1.3) represents a genuine scholarly contribution, but only if formalized. A published specification should include: (a) formal definition of each maturity level with entry/exit criteria; (b) crosswalks to TRL, NIST AI RMF, HAIRA, and Gartner maturity levels; (c) evidence requirements for level progression; and (d) explicit statement that the model is designed for research-only systems that do not intend clinical deployment — the feature that distinguishes it from all existing frameworks. Submission to an appropriate venue (governance, medical informatics, or AI ethics) would establish the model as a standalone contribution independent of the software artifact.

Resolve Chimera seal status. The epistemic deadlock (Section 10.2.3) requires a binary decision: publish metadata (risk taxonomy, design rationale, scope of included/excluded content with rationale for each decision) or remove Chimera from the prototype. If Chimera contains no operational sequences, no wetlab data, and no manufacturing information, then there is no dual-use content to protect and the seal is unnecessary. If Chimera does contain such content, then the seal prevents evaluation of whether biosecurity governance is adequate — which is precisely what E4 is designed to assess. The biosecurity dimension analysis aligned MedBio’s sealed approach with emerging BDL-4/RAND SL-5 frameworks 99 102, but noted that these frameworks require structured governance (trusted research environments, mandatory risk assessment, government pre-publication review) that MedBio’s prototype does not currently provide.

10.3.4 Long-Term Actions (6–12 Months)

Develop E5–E6 specifications with sustainability model. The post-E4 cliff (Insight 10) is a structural gap in the roadmap. E4 (independent verification) is a milestone, not a destination. Without explicit specifications for E5 and E6, MedBio risks becoming a “perfectly governed system with no sustained future.” E5 should define the research expansion phase: community governance structure, contribution guidelines, maintenance model, and criteria for adding new modules. E6 should define the formal evaluation phase: peer review criteria, benchmark submission protocols, and long-term hosting/funding arrangements. The sustainability model should address funding (foundation grants, academic partnerships, consortium membership), community governance (steering committee, contribution review process), and technical maintenance (dependency updates, security patches, model refresh cycles).

Pursue academic publication of governance framework. The E1-E6 model, the integration methodology (how red-team results inform equity audits, how biosecurity quarantine interacts with safety boundaries), and the cross-domain governance architecture are all suitable for peer-reviewed publication. Academic publication would: (a) establish independent credibility beyond self-reported claims, (b) attract academic collaborators who can contribute to E5 expansion, and (c) create a citation trail that positions MedBio as a thought leader in research-only AI governance. Appropriate venues include npj Digital Medicine, Nature Machine Intelligence, JAMIA, or dedicated AI governance journals.

Consider CHAI or HL7 consortium membership. The Coalition for Health AI (150+ organizations including Johns Hopkins, Duke, Mayo Clinic, Google, Microsoft, Stanford, with federal observers from FDA, ONC, NIH, OSTP) 3and HL7 (the standards body behind FHIR and the Gravity Project) 16both represent pathways to institutional credibility. CHAI membership would position MedBio within the primary multi-stakeholder governance forum for healthcare AI; HL7 engagement would enable alignment with the technical standards (FHIR, SDOH IG) that the Health Equity Pilot needs for interoperability. Membership costs are modest (typically USD 5,000–25,000 annually) and the network access alone would accelerate E4 identification of independent reviewers.

The following table consolidates all 14 recommendations with impact, effort, and risk ratings, sorted by impact-to-effort ratio (highest first):

#

Recommendation

Timeframe

Impact

Effort

Risk

I/E Ratio

1

Generate SBOM (Syft/Trivy/CycloneDX)

Immediate (0–30d)

4

1

1

4.00

2

Add containerization (Docker/Apptainer)

Immediate (0–30d)

4

2

1

2.00

3

Expand red-team to 500+ probes

Short-term (1–3mo)

5

3

2

1.67

4

Strengthen E4 protocol (code audit, multi-reviewer)

Short-term (1–3mo)

5

3

2

1.67

5

Specify SDOH standard for Health Equity Pilot

Short-term (1–3mo)

4

2

2

2.00

6

Resolve Chimera seal status

Medium-term (3–6mo)

3

2

3

1.50

7

EU legal review for publication strategy

Medium-term (3–6mo)

4

2

3

2.00

8

Publish E1-E6 maturity model specification

Medium-term (3–6mo)

4

3

1

1.33

9

Develop E5–E6 specifications + sustainability

Long-term (6–12mo)

5

4

2

1.25

10

Pursue academic publication of framework

Long-term (6–12mo)

4

3

1

1.33

11

Consider CHAI/HL7 consortium membership

Long-term (6–12mo)

3

2

1

1.50

The following insight summary matrix maps the 10 cross-dimension insights against the confidence and priority levels that emerged from the cross-verification analysis:

#

Insight

Confidence

Priority

Key Dimensions

Action Required

1

Governance Vacuum Advantage (12–18mo window)

High

Critical

Dim 01, 10, 07, 08

Accelerate E4; publish before competitors

2

Verification Credibility Ceiling (self-report caps adoption)

High

Critical

Dim 03, 04, 09, 02

Strengthen E4; code audit; multi-reviewer

3

Safety Theater Risk (informational-only equity)

Med-High

High

Dim 06, 02, 08

Redesign Health Equity Pilot; specify SDOH

4

Regulatory Asymmetry (US-safe, EU-at-risk)

High

Medium

Dim 05, 08, 07

EU legal review; jurisdiction-specific release

5

Chimera Paradox (sealed content deadlock)

Medium

Medium

Dim 07, 04, 05

Publish metadata or remove from prototype

6

Maturity Model Innovation (E1-E6 fills gap)

Med-High

Medium

Dim 09, 01, 10

Publish specification; crosswalk to TRL/NIST

7

Convergence Opportunity (integrated governance)

Medium

Medium

Dim 04, 06, 07, 01

Publish integration methodology

8

SBOM Imperative (FDA-required, trivial, blocking)

High

Critical

Dim 03, 08, 09

Immediate SBOM generation; add to CI/CD

9

Failed-Initiative Pattern (governance deficit root cause)

High

Medium

Dim 10, 01, 02

Balance governance with demonstrated utility

10

Post-E4 Cliff (E5-E6 under-specified)

Medium

Medium

Dim 09, 10, 01

Develop E5-E6 specs; sustainability model

The following regulatory gap summary maps each identified gap against the governing regulation, enforcement timeline, and recommended closure action:

Regulatory Gap

Governing Regulation

Enforcement Timeline

Current Status

Recommended Closure

Urgency

No SBOM (Section 524B)

FDA Cyber Devices

Active since Oct 2023

Planned for E4

Immediate: Syft/Trivy/CycloneDX

Critical

No independent verification

ISO 42001; market credibility

Ongoing

Self-reported only

E4 with code audit + 2+ reviewers

Critical

No EU AI Act assessment

EU AI Act Art 2(6), 6, 9, 15

Aug 2026–Aug 2027

Not assessed

Legal opinion before publication

High

No SDOH standard specified

ONC HTI-1; CMS MAO; USCDI v3

Active Jan 2026

Not specified

Adopt PRAPARE + Gravity FHIR IG

High

No fairness metrics reported

EU AI Act; CMS MAO; FUTURE-AI

Active/active/2025

Not reported

DPD, EOD, GBE; AFPR audit

High

No model card / datasheet

FDA TPLC; EU AI Act Annex IV

2025–2027

Not present

Create per Mitchell et al.

Medium

No DOI / persistent identifier

FAIR principles; academic norms

Ongoing

SHA-256 only

Zenodo deposit with DOI

Medium

No CI/CD pipeline

NIST SSDF; SLSA

Ongoing

Not present

GitHub Actions + SLSA Level 2

Medium



Figure 10.1: Cross-Dimension Insight Matrix

Figure 10.1 maps the 10 cross-dimension insights by priority level (y-axis) and confidence level (x-axis), with bubble size indicating the breadth of dimensional support. Insights 1, 2, and 8 cluster in the high-priority/high-confidence quadrant — these represent the most certain and most urgent findings. Insights 5, 7, and 10 occupy the medium-priority/medium-confidence region, where action is warranted but hedging is appropriate. No insight falls in the low-priority quadrant, indicating that every cross-dimensional pattern identified carries non-trivial strategic significance.

The matrix reveals three actionable clusters. The upper-right quadrant (high priority, high confidence) contains Insights 1, 2, and 8 — the governance vacuum advantage, the credibility ceiling, and the SBOM imperative. These form the immediate action set: they are supported by multiple independent sources, have clear regulatory or competitive drivers, and require action within 30 days to 3 months. The central band (medium priority, mixed confidence) contains Insights 3, 4, 6, 7, 9, and 10 — the safety theater risk, regulatory asymmetry, maturity model innovation, convergence opportunity, failed-initiative pattern, and post-E4 cliff. These form the medium-term planning set: action is warranted but requires additional scoping or stakeholder input before commitment. The left side (lower confidence) contains Insights 5 and 10 at medium priority — these are the most speculative findings, where strategic options should be kept open but no large investment should be made until confidence increases.

Taken together, the cross-dimension analysis indicates that the MedBio Sentinel Stack v0.6 occupies a strategically significant position at a uniquely favorable moment. The governance-first paradigm it embodies is aligned with regulatory trajectories on three continents, demanded by documented industry failures, and absent from competitive offerings. However, the system’s greatest strength — its explicit boundary-setting and self-verification architecture — is also its greatest vulnerability, because those boundaries have not been independently validated. The 12–18 month window will not remain open indefinitely. The recommendations above, if executed in sequence, provide a credible path from “interesting prototype” to “established research infrastructure” — but that path begins with the single highest-impact action available: generating an SBOM today.
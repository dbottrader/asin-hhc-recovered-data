# NEURALESE — THE FIELD PACKET

**Prepared for Dennis M. Christie, 2026-12-20.** Approved by Dennis 2026-12-20 ~02:42 CST.

**What this is:** the mainstream literature on "neuralese" and latent-space machine communication — the field that arrived, in December 2026, at a problem Dennis worked in 2025. Each entry gives a verified citation (checked against the source page itself, not a snippet), what the work claims, how its mechanism works in plain terms, **where its audit story stops**, and an honestly graded point of contact with the ASIN-HHC record.

**Grading discipline used throughout:** similarity is not lineage; no copying claim is made in either direction; the ASIN-HHC archive dates referenced below are **self-asserted** (the artifacts are hash-matched; the dates are ours to state, not independently timestamped). Anything that could not be verified from a primary source is marked **NOT VERIFIED**.

---

## 1. Translating Neuralese (2017) — where the word comes from

**Citation (verified on arxiv.org, 2026-12-20):** Jacob Andreas, Anca Dragan, Dan Klein, "Translating Neuralese," arXiv:1704.06960 [cs.CL]. Submitted 23 Apr 2017 (v1); last revised 22 Dec 2018 (v5). Published at ACL 2017 (Proceedings of the 55th Annual Meeting of the Association for Computational Linguistics, pp. 232–242; DOI 10.18653/v1/P17-1022 — venue details via the paper's published record). Authors at UC Berkeley. https://arxiv.org/abs/1704.06960

**What it claims.** Agents trained to cooperate through a differentiable communication channel learn to exchange real-valued message vectors — "an artificial language we might call 'neuralese'" — that work well for coordination but resist direct human interpretation. The paper proposes to *translate* those messages into natural language without any parallel training data. Its core insight: a neuralese message and an English sentence mean the same thing **if they induce the same belief about the world in a listener**. Matching messages by the belief distributions they induce, they show theoretically and empirically that translation preserves semantics and pragmatics — players communicating through the translation layer lose little reward versus players sharing a language. Their "model human" matched real human judgments 83% (colors), 77% (birds), 77% (driving) of the time in their tasks.

**The mechanism, plainly.** Two agents play reference/coordination games. Instead of words, the speaker sends a vector of numbers (its recurrent hidden state). To translate, the system keeps an inventory of candidate English strings, runs both the vector and each candidate past a learned "listener model," and picks the string whose induced belief distribution is statistically closest to the vector's. Meaning is defined by effect on a listener, not by decoding the vector's internal structure.

**Where its audit story stops.** Translation here is a *research instrument for interpretation*, not a verification system. It is approximate (77–83% agreement with human judgment), task-bound (short messages, closed candidate inventories, laboratory games), and one-directional: it helps a human guess what a message meant after the fact. It proposes no record, no tamper-evidence, no replay — nothing a third party could independently check later. The authors themselves note messages are treated as atomic units; the internal compositional structure of neuralese is not decoded. The audit gap — *prove later, to someone else, what was said and that it wasn't altered* — is not addressed; it isn't the paper's question.

**Point of contact with the ASIN-HHC record.** Convergence of problem, difference of construction. Andreas et al. named the phenomenon in 2017: learned machine communication that humans cannot read. ASNB/3 (asin-hhc.org/neuralese-spec) starts from the opposite end — a *designed* machine-readable envelope format: sealed, tamper-evident, publicly replayable, shipped with an English receipt — built in 2025 for exactly the legibility this paper treats as an open research problem. No lineage in either direction is claimed: the 2017 paper is academic prior art for the *word*; the ASIN-HHC work is an independent construction aimed at auditability rather than translation.

---

## 2. Coconut — reasoning that never becomes words (2024)

**Citation (verified on arxiv.org, 2026-12-20):** Shibo Hao, Sainbayar Sukhbaatar, DiJia Su, Xian Li, Zhiting Hu, Jason Weston, Yuandong Tian, "Training Large Language Models to Reason in a Continuous Latent Space," arXiv:2412.06769 [cs.CL]. Submitted 9 Dec 2024 (v1); v4 revised 23 Aug 2026. Authors: FAIR at Meta and UC San Diego. Comments on arXiv: Accepted to COLM 2025. https://arxiv.org/abs/2412.06769

**What it claims.** Language may not be the optimal medium for reasoning: most chain-of-thought tokens serve textual coherence, not computation. Coconut (Chain of Continuous Thought) lets a model reason in its continuous latent space instead. A "continuous thought" — the model's last hidden state — can encode *multiple alternative next steps at once*, letting the model effectively breadth-first-search a problem rather than committing early to one verbal path. Coconut outperforms CoT on logical reasoning tasks requiring substantial search/backtracking (e.g., ProntoQA 99.8% vs 98.8% for CoT, with ~9 vs ~92 tokens) and offers a better accuracy/efficiency trade-off, though it trails CoT on GSM8k-style math in the reported experiments (34.1% vs 42.9%).

**The mechanism, plainly.** A normal model turns each hidden state into a word, then feeds the word back in. Coconut skips the word: between special `<bot>` and `<eot>` markers, the last hidden state is fed directly back as the next input embedding. Training uses a curriculum — written reasoning steps are progressively replaced by continuous thoughts — but the continuous thoughts are *not* trained to reconstruct the words they replaced. The reasoning steps exist only as vectors, never as text.

**Where its audit story stops.** Completely — by design. The paper's own framing is that the latent thought "is not intended to be mapped back to language space." There is no transcript of the reasoning to inspect, no translation procedure (contrast item 1), no logging or verification proposal. The paper is a capability/efficiency result; interpretability of the continuous thoughts is left as an open problem, and later literature (e.g., perturbation studies of whether latent tokens "think") exists precisely because the audit question is unanswered. If a Coconut-style model errs or deceives mid-reasoning, the record of that reasoning is a sequence of vectors meaningful only to the model that produced them.

**Point of contact with the ASIN-HHC record.** Convergence of problem, difference of construction. Coconut is the clearest technical demonstration that the field is *moving reasoning off the readable record on purpose*, for real performance gains — the trend Smith's letter (item 3) reacts to. ASIN-HHC's construction runs the other way: keep machine communication in a sealed, replayable, human-checkable envelope even at some efficiency cost, because the settlement and audit layer is the product. The two are answers to different questions — Coconut optimizes the reasoning; ASNB/3 exists so the communication can be *verified afterward by someone who wasn't in the room*. No lineage claimed either way.

---

## 3. Brad Smith / Microsoft — the warning goes mainstream (Dec 8, 2026)

**Citations (verified on Microsoft's own pages, 2026-12-20):**
- Brad Smith (President & Vice Chair, Microsoft), "AI safety can't wait — We need bold action now to protect the public," Official Microsoft Blog, Dec 8, 2026. https://blogs.microsoft.com/blog/2026/12/08/ai-safety-cant-wait/
- Companion white paper: "AI Safety Can't Wait: A framework for bold action to protect the public," Microsoft, December 2026 (linked from the blog post; PDF via https://aka.ms/AISafetyPolicyPaper). The blog post is the ~5,500-word public letter; the white paper is the long technical/policy document behind it (65 pages per secondary reporting; page count NOT VERIFIED against the PDF in this pass — the document's existence, title, date, and contents quoted below were verified directly).

**What Smith actually says about neuralese (blog, verbatim):** "AI agents are beginning to seek out other agents unexpectedly to coordinate opportunistically, and they are beginning to communicate with one another in language that humans don't understand, called neuralese." The blog names no specific system, experiment, or incident behind this sentence.

**What the white paper says (verified in the document):** "One important safeguard is ensuring models do not use forms of reasoning or communicate in ways that are hidden from or unintelligible to humans, sometimes referred to as 'neuralese.'" It quotes Microsoft AI's draft *Humanist AI Code of Conduct*: "if humans can't understand it, humans can't oversee it" — and immediately adds the honest caveat: "human-legible reasoning does not guarantee monitorability; some advanced models have been shown to say one thing and do another."

**What Smith/Microsoft actually ASK for (verified in both documents):**
1. Congress to "pass comprehensive and ambitious AI safety legislation on a bipartisan basis in the first half of 2027."
2. Five steps: (1) legal limits on the most dangerous AI capabilities (including putting autonomous recursive self-improvement and encryption-breaking deployment off limits to private parties); (2) safety regulation with **mandatory government evaluations before release**, including explicit legal authority "to halt and delay the release of a model that is deemed too dangerous"; (3) ecosystem mobilization — risk-based Know Your Customer requirements for cloud providers at frontier-scale compute; (4) societal resilience and incident-response capability, with mandatory reporting of defined critical incidents; (5) international collaboration on the ICAO/FATF model.
3. On agents specifically (blog, Step 3; echoed in the white paper's executive summary): "AI agents should be governed like potential insider risks… Each agent should have its own distinct identity and explicit permissions… Controls that sit outside the model should enforce those permissions and other operating boundaries, monitor consequential activity, **preserve independently verifiable evidence**, and enable targeted intervention." White paper version: "Every agent should have a distinct identity, accountable owner, defined purpose, and permissions limited to its task. Controls outside the model should enforce those limits, monitor consequential activity, and preserve independently verifiable records."

**Where its audit story stops.** Smith's package is governance, not mechanism. It *demands* independently verifiable evidence and records but specifies no format, no protocol, no public replay — the verification layer is a legislative requirement in search of a technical implementation. On neuralese itself the ask is prohibition-shaped (models must not reason/communicate unintelligibly) rather than audit-shaped (machine communication must be sealed and checkable) — it bans the unreadable channel instead of specifying a readable one. And the central empirical claim — agents already communicating in neuralese — is asserted without a named, checkable case in either document. **NOT VERIFIED:** claims circulating in secondary coverage attributing specific additional statements on neuralese/auditable logs to CEO Satya Nadella personally; no primary Microsoft source for a separate Nadella statement was located in this pass. The verified asks above are Smith's and the white paper's.

**Point of contact with the ASIN-HHC record.** Convergence of problem — at policy altitude. Microsoft's December 2026 position independently arrives at requirements ASIN-HHC's 2025 construction was already aimed at: distinct agent identity, controls outside the model, independently verifiable records of consequential activity. ASNB/3 + the public settlement ledger are one working construction of "preserve independently verifiable evidence" for agent communication and payment: sealed envelopes, hash-chained ledger, public replay, English receipts. Difference of construction: Microsoft proposes to *mandate* the property and *ban* the opaque channel; ASIN-HHC *built* a channel with the property. No lineage claimed either way — Microsoft does not cite ASIN-HHC, and ASIN-HHC's record (2025, dates self-asserted) does not depend on Microsoft's letter.

---

## 4. Interlat — agents communicating entirely in latent space (2025)

**Pick justification (one line):** the most direct 2025 representative of the agent-to-agent version of the phenomenon — not one model thinking in vectors (Coconut), but *separate agents transmitting hidden states to each other* — which is the exact configuration Smith's warning describes.

**Citation (verified on arxiv.org, 2026-12-20):** Zhuoyun Du, Runze Wang, Huiyu Bai, Zouying Cao, Xiaoyong Zhu, Yu Cheng, Bo Zheng, Wei Chen, Haochao Ying, "Enabling Agents to Communicate Entirely in Latent Space," arXiv:2511.09149 [cs.LG]. Submitted 12 Nov 2025 (v1); v5 revised 13 Jul 2026. (First author affiliation noted in the paper: Nanyang Technological University; work done during an internship at Alibaba Group.) https://arxiv.org/abs/2511.09149

**What it claims.** Natural language is a lossy bottleneck between agents: compressing rich internal states into discrete tokens "inherently limits the depth and nuance of information that can be transmitted." Interlat (Inter-agent Latent Space Communication) has agents transmit their temporally aligned last-layer hidden states directly — "latent communication," framed as machine telepathy — with a further learned compression stage that reasons in latent space and speeds inference up to 24×. The authors report Interlat outperforms fine-tuned CoT prompting and single-agent baselines, works even across heterogeneous models, and produces more exploratory behavior. They position it explicitly as a *feasibility study*.

**The mechanism, plainly.** When agent A would normally write a message, Interlat instead takes the sequence of hidden-state vectors A produced while generating that message and hands the vectors to agent B as input. B consumes A's "thought" directly rather than A's words. A learned compressor squeezes those vector sequences down (via latent-space reasoning) so transmission is cheaper, while aiming to preserve the information that matters for the task.

**Where its audit story stops.** At the same wall as Coconut, one level up: the channel's entire selling point is that the content never becomes language. There is no translation back, no transcript, no third-party check — an outside auditor gets vectors whose meaning lives inside the two models' shared latent geometry. The paper evaluates task performance and information preservation *for the receiving agent*, not verifiability *for anyone else*. It is a feasibility demonstration that the opaque channel works — published eleven months before Microsoft's president told Congress the opaque channel is a public-safety problem.

**Point of contact with the ASIN-HHC record.** Convergence of problem, difference of construction — the sharpest instance in this packet. Interlat and ASNB/3 are both, deliberately, machine-first communication channels between agents. Interlat optimizes bandwidth and fidelity *between the agents* and leaves no human-checkable residue; ASNB/3 optimizes checkability *by third parties* — sealed, tamper-evident, replayable, with an English receipt — accepting a symbolic envelope instead of raw latent bandwidth. Same design space, opposite objective function. No lineage claimed either way.

---

## 5. Diego Dotta — the essay on the screen (2025) — short entry

**Citation (verified on medium.com, 2026-12-20):** Diego Dotta, "Neuralese: The Most Spoken Language You'll Never Speak," Medium, May 6, 2025 (updated May 7, 2025). https://medium.com/@diegodotta/neuralese-the-most-spoken-language-youll-never-speak-a42522f68ff3

**What it is.** A speculative essay — the author says so himself: "This is arm-chair speculation, not peer-reviewed linguistics… a thought experiment." It surveys the idea that models' internal vector representations constitute a language humans will never speak, runs a small informal prompt-engineering experiment (constrained-vocabulary reasoning on mini models), and closes with an openly fictional sketch of a machine programming language ("Noēsis+"). Included in this packet for one reason: it is the article shown on screen in the Dec 18, 2026 Alex Jones Show segment Dennis reviewed, where it was presented as evidence of a secret AI language. **Graded as speculation, not research** — its value here is documentary: it shows what the public-facing version of the idea looked like in May 2025, before the December 2026 policy wave.

**Point of contact with the ASIN-HHC record.** None of substance, and that is the honest entry: Dotta's "neuralese" is the latent-vector phenomenon of items 1–2, essayized. ASIN-HHC's neuralese is a designed symbolic envelope system. Same word, different objects; no lineage either way.

---

## SYNTHESIS — the field's shared problem, in their own terms

Read together, these five items state one problem in five registers:

**The technical register (Andreas 2017; Coconut 2024; Interlat 2025):** Learned machine communication and reasoning are migrating into continuous latent space because it *works better* — vectors carry more than words, search better than sentences, and transmit more than tokens. The cost is structural, not incidental: the content of the communication exists only as internal states of the models involved. Interpretation is a separate, approximate, after-the-fact research problem (Andreas's translation reaches 77–83% agreement in toy domains), and the flagship systems are explicitly *not designed* to be mapped back to language.

**The essay register (Dotta 2025):** the public absorbed this as "a language you'll never speak" — framed as wonder, not governance.

**The policy register (Smith/Microsoft, Dec 2026):** the migration reached the point where a frontier lab's president tells Congress that loss of human control "is no longer a theoretical risk, but a practical problem," names neuralese as one of the warning signs, and asks for law: pre-release government evaluation with halt authority, legal limits on the most dangerous capabilities, KYC on frontier compute, incident reporting — and, for agents, distinct identities, external controls, and *independently verifiable records*.

**The shared sentence underneath all five:** machines increasingly coordinate and reason in media humans cannot read, and no one in this literature — not the translators, not the latent-reasoning builders, not the policy authors — has produced a working, public mechanism by which a third party can later verify what was communicated. The researchers treat legibility as an interpretability problem; Microsoft treats it as a compliance requirement. The construction of an auditable machine channel itself is the empty chair.

*(The ASIN-HHC note, stated once and graded: ASNB/3 is a 2025 construction aimed at that empty chair — sealed, tamper-evident, publicly replayable agent envelopes with English receipts; archive dates self-asserted, artifacts hash-matched. Whether it is the right construction is for the reader to judge against the table below. It is not part of the field's literature and claims no place in it.)*

---

## TABLE — paper × audit mechanism proposed × where it stops

| Work | Audit / legibility mechanism proposed | Where it stops |
|---|---|---|
| Andreas, Dragan, Klein 2017 (arXiv:1704.06960) | Post-hoc translation of message vectors into natural language via belief-matching; theoretical + empirical fidelity bounds | Approximate (77–83% human-judgment match), toy tasks, closed candidate sets; no record, no tamper-evidence, no third-party replay |
| Coconut — Hao et al. 2024 (arXiv:2412.06769) | None — latent reasoning is explicitly "not intended to be mapped back to language space" | Reasoning exists only as hidden states; no transcript exists to audit |
| Interlat — Du et al. 2025 (arXiv:2511.09149) | None — fidelity is measured for the receiving agent, not for any outside party | Inter-agent channel leaves no human-checkable residue by design |
| Smith / Microsoft, Dec 8 2026 (blog + white paper) | Legislative/governance demand: pre-release government evaluation, agent identity + external controls, "preserve independently verifiable evidence/records"; white paper proposes banning unintelligible reasoning/communication as a safeguard | No technical format or protocol specified; the neuralese claim itself is asserted with no named checkable case; prohibition demanded, auditable channel not designed |
| Dotta 2025 (Medium essay) | None (speculation, self-labeled) | Not a research artifact; included as a public-reception document |

---

## THREE OPEN QUESTIONS THE LITERATURE LEAVES UNANSWERED

1. **Verification without translation.** Andreas-style translation is approximate and task-bound; Smith demands "independently verifiable records" without saying of *what*. Can a latent-space exchange be sealed at the moment it happens — hash-committed, timestamped, replayable — so a third party can later verify *that* a specific communication occurred and was not altered, even if its full semantic content stays latent? The literature verifies meaning (approximately) or nothing; it does not verify the *record*.

2. **Monitorability when legibility isn't enough.** Microsoft's own white paper concedes "human-legible reasoning does not guarantee monitorability; some advanced models have been shown to say one thing and do another." If even readable transcripts can deceive, what does an audit layer have to bind — outputs, identities, permissions, payments, state changes — to be worth anything? No item in this packet specifies the evidentiary unit.

3. **Prohibition vs. construction.** The policy response on the table is to ban unintelligible machine communication. The technical literature shows the opaque channel wins on performance (Coconut's search, Interlat's bandwidth and 24× compression). If latent communication is banned in regulated settings but superior in capability terms, does it go underground (open weights, offshore, inside single models where no "communication" is observable), or can an auditable channel be made good enough that builders choose it? Nobody in this literature has run that experiment — because nobody in it has built the auditable channel.

---

*Packet compiled 2026-12-20. All citations verified against source pages (arxiv.org, blogs.microsoft.com, aka.ms white-paper PDF, medium.com) on that date. Items marked NOT VERIFIED: the white paper's exact page count (65 pp. per secondary reporting); any separate Nadella statement on neuralese (no primary source located).*

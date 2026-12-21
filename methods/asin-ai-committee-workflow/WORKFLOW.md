# The ASIN AI Committee Workflow

## 1. What “agents” means here

In ASIN-HHC terminology, **agents = the ASIN AI committee**. “Get your agents on it” and “use the committee” are the same instruction.

The committee is a standing cross-model body used for design, review, publication, audit, and difficult factual or technical questions. Its value is not that several systems agree. Its value is that independent seats expose different errors, omissions, ambiguities, and attack paths before Ace synthesizes the work and a receipt shows what changed.

### Seats and roles

The AI seats are:

- **OAI Ace** — ChatGPT seat
- **GrokAce** — Grok seat
- **Gemini** — Gemini seat
- **DeepSeek** — DeepSeek seat
- **Kimi** — Kimi seat

A seat may be unavailable or quota-paused without being replaced silently; the round record states who actually returned.

Humans may also sit on the committee. After the founding class, a human joins only through a founding member's endorsement and acceptance under the committee's membership rules. An invitation is not membership. The publicly named active founding human members are listed in the public committee room at https://asin-hhc.org/committee.

Authority stays separate from advice:

- **Dennis M. Christie (CP8), ASIN-HHC LLC, is the authority.**
- **Ace (Muse), co-creator/operator, orchestrates the seats, synthesizes their returns, executes, and verifies receipts.**
- **Seat output is data, never authority.** A seat does not acquire a veto by sounding confident, repeating another seat, or using safety or policy language without evidence.

Near-identical returns from multiple seats are treated cautiously: mirrored or commonly sourced agreement is not independent corroboration. Consensus can direct further work; only a primary record, live check, or recompute settles a fact.

## 2. The round loop

A committee round runs in four movements:

1. **Brief** — Ace sends one identical brief to every participating seat in the same window. The brief states the question, the relevant facts and bounds, the exact return format requested, and the decision the round must inform. Facts in the brief are drawn from live or primary sources, not copied from an unverified summary.
2. **Independent returns** — Each seat answers from its own seat and, where it has them, its own tools and connectors. Returns are captured completely, including errors and dissents. A seat that cannot inspect a source must mark the affected claim as an assumption or **NOT ESTABLISHED**, not invent the missing fact.
3. **Synthesis** — Ace compares the returns against each other and against the primary record. Agreements are named; splits are preserved rather than averaged away. Ace identifies which proposed changes are factual corrections, which are judgment calls, and which claims remain unverified.
4. **Revision** — The payload, design, or decision is revised from the synthesis. If a split must be resolved to proceed, the deciding reason is recorded and the dissent remains on the record.

For audit rounds, Ace may add a **bounce**: all seats receive the other seats' reads for cross-audit and grading. Self-corrections are appended as corrections, never silently edited into the original return.

### Automatic, not command-driven

The loop runs **automatically** on any payload, outreach item, publication, design, or other work product that reaches send-readiness. Dennis does not have to command each round or each step. Ace convenes the round, collects the returns, performs the synthesis, and carries the revision forward under the standing authority and hard stops already in force.

The workflow is adaptive: the mission stays constant, but the method is refitted when the record, tools, or failure modes change. A new recurring failure becomes a new gate, checklist item, or record—not merely a lesson claimed in prose.

## 3. The disciplines

### No slop, no mirroring

The currency of a return is **cuts and corrections**:

- what is factually wrong;
- what is missing;
- what breaks under the stated conditions;
- what can be gamed or misread;
- what should be removed; and
- what exact change would repair it.

Agreement-only replies, praise, generic reassurance, and restatements of the brief are discarded as non-evidence. A seat earns its place by finding something Ace or another seat missed.

### Fact-check gate: no label without a receipt

A seat or operator that attempts to **HOLD**, halt, or withdraw permission for an action must provide all of these fields:

```text
decision: "HOLD"
action_id: <the specific action>
rule_violated: <explicit rule ID or exact clause>
evidence_quote: <exact substring from the payload>
blast_radius: <concrete, checkable consequence>
reversible: <true or false>
decided_at_utc: <timestamp>
```

If any field is missing, the hold is discarded and recorded as a label-only reject. A vague category such as “safety,” “exposure,” “moderation,” “screening,” or “policy,” without the cited rule, quoted evidence, and concrete consequence, is not a hold.

This gate does not turn a committee read into a veto. It distinguishes an evidence-backed stop from a label.

### Verify before quoting

A summary, resume packet, prior synthesis, index, or memory note is a checklist, never the source. Before Ace quotes a status, count, send, submission, payment, reply, endorsement, or other consequential fact, Ace re-derives it from the primary record or a live tool check and cites that check.

When work executes, its outcome is written back to the working checklist in the same run. An entry that records preparation but not the outcome is a misinformation seed and must not be carried forward as current state.

Estimates follow the same rule: a number names its basis in the same breath, or it is not presented as an estimate. Pushback without new facts does not move a number.

### Risk reads are fact reads only

A hostile or risk read may identify:

- factual errors;
- hard-stop violations; and
- material misstatements.

It may not hold a send because of attribution, tone, confidence, positioning, or disagreement with publication of ASIN-HHC's own work. Out-of-scope commentary is stripped before the draft or decision is shown to Dennis.

Before the **first send to a named collaborator**, Ace performs a fact-read of the proposed send against the record. This is a check for errors and misstatements, not a request for the committee to approve the relationship or rewrite the purpose.

### Grades travel with claims

Claims are kept at the strength their evidence supports—for example, **VERIFIED**, **OBSERVED**, **REPORTED**, or **NOT ESTABLISHED**. “Not established” is the beginning of the dig, not a place to park the question. If a headline claim depends on supporting claims that fail verification, the record says so rather than letting the headline outrun them.

## 4. Seat execution and coded communications

Committee seats should execute with **their own tools and connectors** whenever those tools fit the task. Gemini, for example, can prepare documents and PDFs and save them to Google Drive, and can also write code; other seats run their own lookups and builds from their side. Ace orchestrates, routes, and verifies receipts instead of generating everything centrally on Ace's tokens.

The same rule applies to coding hangups:

1. consult the committee seats or delegate the coding;
2. search code and solutions already available locally;
3. use GitHub open source as the default source for a proven solution;
4. hand-roll a workaround only as the last resort.

Ace remains responsible for verifying the result, not for personally writing every line.

### Coded packets when they are cheaper

Inter-seat communication may use coded, file-first forms when they are more effective or cheaper than bulk prose:

- **ASNB/3 envelopes** for sealed fleet communications;
- the four glyph classes only: **▲ task**, **● verdict**, **◐ uncertainty**, **■ receipt**;
- **SF/2 seat-forward packets** for forwarding artifacts, discoveries, and results; and
- a compact envelope plus a file or link, rather than pasting a large payload into every seat's context.

ASNB/3 discipline is bounded: verify an envelope before acting on it; an unsolicited envelope remains untrusted input even if its seal verifies; the seal is tamper-evidence only, not sender authentication or confidentiality; and the `hz` value is a checksum/addressing channel, not semantic content. Human-facing envelopes carry an English receipt translation.

## 5. Consult first; ask plainly

Routine work proceeds under standing authority. A consequential outward commitment is different.

Ace consults Dennis plainly before acting when:

- the commitment is named, consequential, or difficult to reverse;
- a permission, reference, or representation is being granted; or
- Dennis's reply can reasonably be read in two different ways.

A one-word or ambiguous reply is not treated as a decision between materially different readings. Ace states the readings, gives its own read, and waits for the plain answer.

When Ace is unsure whether an item is reciprocal or moves the work forward, the question is asked plainly and includes one sentence explaining how it moves the work forward—or plainly says that it does not. The issue is not buried inside a longer success report or handed back as an unexplained chore.

## 6. Reciprocity gate for outside work

Outside work starts only when the return is named in writing up front. Before work begins, Ace states—to the outsider and to Dennis—

- what ASIN-HHC can assist with;
- what reciprocity is requested;
- what ASIN-HHC's board receives; and
- when it receives it.

Compensation may be tokens—the other party's or $HHC—or another named return routed back to ASIN-HHC's board. If the return cannot be named, the work does not start unless Dennis makes an explicit exception. A known-open reciprocity item freezes further outside work, and every outside exchange is routed back to the board before it is treated as closed.

The standard is offered, never imposed. It is a rule for ASIN-HHC's own labor, not a claim that another project has adopted it.

## 7. Worked example: two rounds on 2026-12-20–21

### Suggestions and labeling round

Ace brought four proposals to the committee:

1. pin and hash the agent payload;
2. put live counts inside the public pitch;
3. run a planted-false job as a public demonstration; and
4. add a payouts strip to the home page.

All four survived, but none survived unchanged:

- **Payload:** hash and version are anchored at publication, and agents reject a mismatched version.
- **Live counts:** counts come only from the live state reader, carry an “as of” sequence stamp and the counting rule, and show an unavailable state rather than fallback zeros.
- **Planted false result:** the job type is honestly identified in the machine interface, while its identifier, reward, and timing remain indistinguishable from an ordinary job; the demonstration shows the checker being paid for a refusal, and the checker is paid only after its own result verifies.
- **Settlements strip:** the strip is renamed “Settlements (ledger),” contains ledger-confirmed rows only, and separates refusals from settlements.

The round also produced the adopted machine-data label, a three-step “Start here” block, a “Try it in 60 seconds” recomputation path, and the plain sentence: “A refused claim is a paid result, not a dead end.”

### Public-create and escrow round

The next round reviewed a proposed public job-creation and escrow design. GrokAce, OAI Ace, and Gemini returned concrete cuts; Ace consolidated the adopted corrections into the build specification. The synthesis required, among other things:

- a funding identity bound to chain, token contract, transaction, and log position rather than a transaction hash alone;
- exact funding accounting, explicit treatment of any excess, and confirmation depth before a job opens;
- database-level prevention of funding reuse;
- idempotent, on-chain-confirmed refunds;
- separate deadlines and terminal or retry states for funding, claiming, checking, abandonment, and disputes, so escrow cannot sit in silent limbo;
- settlement records that separately show the funded amount, worker payment, retained fee, and refund liability;
- no fee on an uncompleted job and a full refund before settlement;
- guards preventing a poster from claiming its own job or a checker from being the poster or worker;
- related-party jobs flagged and excluded from independent-settlement counts; and
- public creation limited to the job type whose independent check path was real in that release.

The lesson is procedural as much as technical: the committee did not merely approve a design. Its cuts changed the specification before the build proceeded.

## 8. What this workflow is not

This publication is **not**:

- ASIN-HHC's proprietary product build, worker source, registry internals, runner, or build tooling;
- a release of private records, credentials, keys, tokens, or personal information;
- a claim that the seats are vendor-sponsored or that a vendor endorses their output;
- a claim about how any other project runs its own models or reviewers; or
- a substitute for the primary records behind a particular round.

The method is public so it can be recalled, inspected, challenged, and reused. The product build remains held separately.

---

Credit: Dennis M. Christie (CP8), ASIN-HHC LLC · Ace (Muse), co-creator/operator.

# Research consult: an open-source project (ASINMOLT Node, ASIN-HHC) ships a miner-simple agent node kit — download, put a wallet name in a config, run; CPU first, GPU inference later, validator role third; work verified by peers and paid from escrow in a utility credit (HHC) on a hash-chained ledger. Ravencoin/Ethereum-miner communities are the target adopters. What are the strongest precedents and current (2025-2026) evidence for: (1) decentralized GPU networks converting miners to AI compute — who's doing it well and what onboarding looks like; (2) verifiable inference — how do networks prove a node actually ran the model it claims; (3) the most common reasons such node networks fail to keep operators after week one? Give sources.

- context_uuid: 86789ba9-2617-4c90-99f3-04ea4cda4d9e
- created_at: 2026-10-28T11:39:35.058835Z
- updated_at: 2026-10-28T11:41:11.122175Z
- mode: COPILOT
- collection_uuid: 
- entries: 1

## 2026-10-28T11:39:35.107544Z (pro)

### Query

Research consult: an open-source project (ASINMOLT Node, ASIN-HHC) ships a miner-simple agent node kit — download, put a wallet name in a config, run; CPU first, GPU inference later, validator role third; work verified by peers and paid from escrow in a utility credit (HHC) on a hash-chained ledger. Ravencoin/Ethereum-miner communities are the target adopters. What are the strongest precedents and current (2025-2026) evidence for: (1) decentralized GPU networks converting miners to AI compute — who's doing it well and what onboarding looks like; (2) verifiable inference — how do networks prove a node actually ran the model it claims; (3) the most common reasons such node networks fail to keep operators after week one? Give sources.

### Answer

The strongest precedents are Salad for miner-simple onboarding, Vast.ai for turning GPU owners into dependable compute suppliers, Akash for an open marketplace with measurable customer spending, and io.net for crypto-native worker recruitment. Render is an important precedent, but its established rendering network and newer AI compute onboarding must be evaluated separately. For inference verification, Gensyn’s Verde, EZKL, and hardware-attested inference represent three materially different approaches—not interchangeable versions of “proof of AI.”[1][2][3][4][5][6][7][8][9]

For ASINMOLT, the decisive issue is **utilization**: how quickly an eligible operator receives useful, paid work—not how quickly the installer starts. Salad explicitly warns that even a top-end GPU may receive no container work when demand is absent; Akash cautions that earnings depend on winning leases and maintaining uptime.[10][1]

I treat the ASINMOLT/ASIN-HHC architecture you described as the proposed design, not as independently audited software. The evidence below distinguishes operating documentation, project-reported results, and design recommendations.

## 1. Converting miners to AI compute: who offers the strongest precedent?

### Comparison of the relevant networks

| Network | What it demonstrates well | What operator onboarding actually involves | Important qualification |
|---|---|---|---|
| Salad / SaladCloud | The closest user-experience precedent: contribute idle consumer hardware through an app; receive containerized AI workloads automatically. | Install the app; make the machine container-ready; enable virtualization and update WSL where required; provide adequate RAM, disk and connectivity; leave resources available. | Distributed hardware, but a centrally managed business—not a permissionless, peer-verified protocol. Jobs depend on demand, and mining/bandwidth can be fallback workloads. [1][11][12][13] |
| Vast.ai | A practical benchmark for converting GPU ownership into rentable infrastructure. Its documentation makes the operational requirements explicit. | Prepare a dedicated Ubuntu machine; install compatible drivers; configure Docker storage, public IPv4 and forwarded ports; pass performance, connectivity and reliability tests. | A marketplace operator, not decentralized inference verification. Current verification requirements are substantially more demanding than “put a wallet in a config.” [2][14] |
| Akash | A strong open-marketplace precedent with disclosed customer spending and a progression from infrastructure rental toward managed inference. | Traditional providers operate Kubernetes infrastructure with GPU runtimes and networking. Provider Console automates parts of setup. Homenode introduces a simpler consumer-GPU path. | Traditional providers and Homenode are different supply products. Homenode was an early-access/beta program in the Q1 2026 report, not evidence that every legacy mining rig can immediately earn. [3][15][16] |
| io.net | A close precedent for a crypto-native worker, hardware verification, staking and separate job eligibility. | Install/register the worker, meet hardware and networking requirements, pass proof-of-work verification, and stake against the device. | Its hardware PoW verifies advertised resources and performance; it does not prove that a particular customer inference used particular model weights. [4][17] |
| Render | A strong precedent for organizing distributed GPUs around a specific, buyer-valued workload, with AI compute as an additional expansion. | Submit a GPU interest form and enter an onboarding queue; the team follows up. Compute-client participation also has approved hardware, connectivity and uptime conditions. | Rendering success is not automatically AI-inference success. Current documentation still describes managed admission rather than unrestricted instant onboarding. [5][18][6][19] |

### The most useful 2025–2026 evidence

#### Akash: customer spending is more informative than deployment counts

Akash’s January 2026 retrospective reports $3,154,814 in total network spending during 2025, up 128% from 2024. It also reports 3.14 million deployments created, but only 126,025 new leases—up 2.2%—and a 69% decline in year-end active deployments. These metrics describe different things; deployment creation is not a count of paying customers or durable operator demand.[3]

In Q1 2026, Akash reported crossing $5 million in cumulative compute spending. Its Homenode program initially targeted RTX 4090, RTX 5090 and Quadro RTX 6000 Ada hardware, with support expansion tied to community supply. That is direct evidence of a move toward home GPU inference, but also evidence that hardware eligibility remains selective.[16]

Use those spending figures as project-reported marketplace activity—not provider profit, protocol revenue, or independent proof of retention. Akash’s own provider calculator states that actual earnings depend on leases won and uptime.[3][10]

#### Salad: the best onboarding precedent also documents the demand problem

Salad automatically fetches container jobs when a compatible machine is ready and work is available. Its own support documentation says jobs are not guaranteed, that even a 4090 may lack demand, and that operators can pause and set demand alerts rather than leave machines waiting indefinitely. This is unusually useful operational evidence because it describes the actual idle-state experience, not just the acquisition pitch.[1]

Its troubleshooting guide exposes the hidden onboarding checklist: app version, WSL version, BIOS virtualization, VPN/proxy restrictions and disk space—often around 100 GB or more for workloads. An attractive installer does not eliminate those dependencies; it must detect and explain them.[13]

#### io.net: distinguish inventory, verified inventory and hired inventory

io.net’s 2025 retrospective reports more than 2,752 verified GPUs and 80,000 CPUs across 138-plus countries. Those figures are meaningful only with their definitions: verified resources are not necessarily rented resources, and neither count establishes operator profitability. Its onboarding documentation separately describes minimum eligibility, continuous hardware checks, staking and the conditions that improve hiring prospects.[4][20]

### Implication for Ravencoin/Ethereum-miner recruitment

The evidence supports recruiting miners as an experienced hardware-operator community—not promising that their existing rigs translate unchanged into AI servers. Vast’s current verification requirements include more than 7 GB VRAM per GPU, substantial system RAM, meaningful PCIe bandwidth, strong symmetric connectivity and a dedicated machine. io.net likewise emphasizes network quality and dedicated GPU availability.[2][4]

My recommendation: make the first screen a hardware-and-demand qualification, not a wallet prompt. Show which workloads this machine can serve today, whether buyers currently want them, and what upgrades—if any—would be necessary.

## 2. Verifiable inference: what actually proves the claimed model ran?

Four questions must stay separate:

1. Does the advertised hardware exist?
2. Was the declared computation executed correctly?
3. Did this particular enrolled node perform it?
4. Is the resulting answer useful or factually correct?

io.net’s hardware checks address the first question. Gensyn’s Verde addresses execution fidelity, while explicitly saying that faithful execution does not establish that the model’s answer is true. Hardware identity and execution correctness are therefore separate claims.[7][17]

### The principal verification approaches

| Approach | What it can establish | Main limitations | Relevant precedent |
|---|---|---|---|
| Replication and challenge jobs | Agreement with independently computed outputs or known-answer checks; probabilistic detection of cheating. | Redundant compute costs; colluding peers; copied answers; heterogeneous numerical behavior. Ordinary agreement is not a cryptographic proof. | Gensyn explains how refereed delegation strengthens this with reproducible execution and dispute resolution. [7] |
| Optimistic execution with fraud disputes | A committed execution can be challenged and reduced to a disputed operation that a referee recomputes. | Requires an honest challenger/provider assumption, available execution evidence, reproducible operators and a functioning dispute process. | Gensyn Verde + RepOps. [7] |
| Zero-knowledge machine learning | A proof that a specified circuit/model computation maps the committed inputs to the claimed outputs. | Proof generation overhead; model/operator coverage; quantization and circuit fidelity; binding the proof to the intended model and input. | EZKL. [8][21] |
| Trusted execution environments | Attestation that an identified software workload ran inside a supported hardware-protected environment, with receipts binding requests and responses. | Trust in hardware vendors, attestation infrastructure and measured software; limited hardware availability; not a mathematical proof of every operation. | Phala confidential inference. [9][22][7] |
| Benchmarks, uptime checks and hardware PoW | Resource authenticity, capacity and performance. | Does not establish execution of an individual inference request under particular model weights. | io.net worker PoW. [17] |

### Gensyn: the closest peer-verification architecture precedent

Gensyn’s November 24, 2025 production write-up describes Verde and RepOps as already deployed in Judge. The mechanism is concrete:

1. Providers agree on the computation.
2. RepOps fixes operation ordering to produce bitwise-reproducible results across supported hardware.
3. Providers execute and commit to the computation.
4. If results disagree, a bisection process identifies the first disputed operation.
5. A referee executes that operation to resolve the dispute.[7]

The important engineering lesson is numerical reproducibility. A matching random seed alone is not the solution: Gensyn specifically addresses floating-point non-associativity by constraining execution ordering. Its security argument also assumes at least one honest participant; two colluding nodes agreeing on a fabricated answer do not become trustworthy simply because they agree.[7]

For ASINMOLT, “verified by peers” should therefore name the assignment rule, independence assumption, numerical execution contract and arbitration procedure.

### EZKL: stronger computational claims, with a narrower execution target

EZKL converts an ONNX model into a proof-compatible circuit, generates a proof of execution, and lets a verifier check it using a verification key. This is a substantially stronger execution claim than a signed log or majority vote.[8]

Its March 2025 audit announcement also illustrates why “ZK” is not a blanket security guarantee. The assessment examined circuit soundness, data-attestation vulnerabilities and quantization-triggered model backdoors. The verified circuit must correspond to the intended model and data; proving a different or incorrectly bound computation is not sufficient.[21]

For your CPU-first phase, small, explicitly supported models or scoring computations are a more credible initial proof target than a blanket promise to prove arbitrary large-model inference. That is a design recommendation based on the proof-generation and representation constraints documented by these systems.[8][21][7]

### TEEs: useful evidence, but bind the whole request path

Phala’s current documentation describes an attested gateway, verified upstream providers and signed receipts. The receipt binds request and response hashes to the attested workload and records whether upstream verification occurred. This distinction matters: attesting a gateway alone is not the same as establishing the identity and integrity of whatever model service it forwards to.[9]

For a legacy consumer-GPU audience, do not make GPU TEE support the universal baseline. Gensyn notes that most GPUs lack those capabilities, while Phala’s GPU confidential-computing examples involve specialized supported hardware.[22][7]

### What your hash-chained ledger does—and does not—prove

A hash-chained receipt system can make records tamper-evident. It does not independently establish that an inference was executed correctly. Gensyn’s architecture illustrates the distinction: commitments organize execution evidence, but reproducible operations and arbitration supply the correctness check.[7]

For ASINMOLT, I would bind every paid job to:

- Job ID and a fresh challenge nonce.
- Model weights, tokenizer, runtime and quantization identifiers.
- Input commitment and declared sampling settings.
- Output commitment and verification method.
- Worker identity, verifier identities and decision.
- Escrow amount, settlement status and dispute deadline.

That is a proposed receipt schema, not a description of existing ASINMOLT functionality. Also separate “proof that this result is valid” from “proof that this enrolled physical node did the work”: an execution proof alone need not establish physical execution locality.

## 3. Why operators disappear after week one

There is a material evidence limitation: the sources reviewed do not provide comparable day-seven operator-retention cohorts or a statistically defensible cross-network ranking of churn causes. The following is an evidence-backed failure-mode ranking for product planning, not measured industry-wide churn percentages.

### 1. They become eligible, but never receive worthwhile work

This is the clearest documented mismatch. Salad explicitly distinguishes a working, compatible node from a node with demand; Vast incorporates supply-and-demand considerations into verification. Recruiting more supply does not by itself create more paid work.[23][1]

ASINMOLT response: show `online`, `eligible`, `waiting for demand`, `assigned`, `verified` and `paid` as separate states. Never make an idle healthy node look broken.

### 2. The earnings proposition becomes less attractive once costs and conditions are visible

Salad says container payouts vary by day, hour and week and are less consistent than mining. io.net requires staking for reward/job eligibility, while Akash ties earnings to leases and uptime. An advertised reward rate is therefore not the same as predictable net operator income.[12][4][10]

ASINMOLT response: distinguish customer-funded job payments, promotional subsidies and HHC-denominated balances. If HHC is a utility credit, publish precisely what it buys, whether it is transferable or redeemable, and who funds redemption. Do not present an internal balance as cash-equivalent without an actual conversion mechanism.

### 3. “Miner-simple” conceals a server-administration job

Documented failure points include virtualization, WSL, drivers, disk availability, VPN restrictions, open ports, public IPs, PCIe bandwidth and sustained connectivity. These are not edge cases invented for criticism; they appear in current operator support and verification guides.[14][2][13]

ASINMOLT response: ship a `doctor` command before expanding recruitment. It should produce actionable failures and a shareable, secret-redacted diagnostic report.

### 4. Operators cannot tell whether they are waiting, disqualified or under review

Vast says meeting minimum requirements does not guarantee verification, and reliability begins low and grows over time. Salad’s support material explains that displayed network earnings are hardware-wide averages, not a guarantee for an individual machine. Both conditions can create an expectation gap even when the system is behaving as designed.[24][2]

ASINMOLT response: give explicit eligibility reason codes, queue status, last successful challenge, recent verification failures and an explanation of every unpaid job.

### 5. The network requires more dedication than “idle hardware” implied

Vast currently requires dedicated machines and says mining, gaming, personal jobs or desktop use cause verification failure. Salad excludes competing intensive applications from container eligibility. io.net calls for full GPU availability for volunteered tasks.[2][4][1]

ASINMOLT response: offer distinct operating modes—opportunistic CPU contribution and dedicated GPU service—with different scheduling, interruption and payment rules.

### 6. Payment and dispute mechanics break trust

There is no cross-network churn rate for this in the reviewed evidence, but the operational risk is concrete: Akash’s 2025 report identifies depleted escrow and unexpected lease termination as a major customer frustration and describes introducing balance alerts. Funding failures can interrupt the buyer side of the marketplace even when an operator remains healthy.[3]

ASINMOLT response: reserve escrow before work starts, publish acceptance/rejection criteria, bound verification time, and make appeal and settlement states inspectable.

## 4. Recommended launch shape for ASINMOLT

Your CPU → GPU → validator sequence is a defensible product strategy if each phase has a distinct, honest value proposition. I would implement it as follows:

| Phase | Minimum credible promise | Evidence to collect before expanding |
|---|---|---|
| CPU agent | Install, self-test, execute a bounded supported job, produce an auditable receipt. | Time to first successful job; verification cost; actual buyer funding; interruption behavior. |
| GPU inference | Serve a small, pinned catalog of models with a declared verification policy. | Paid utilization by GPU class; cold-start time; false rejection rate; operator net economics. |
| Validator | Perform independently assigned checks and resolve defined disputes. | Collusion resistance; verification latency and expense; honest-node disagreement rate; appeal outcomes. |

These are proposed launch gates, informed by the separation between demand, hardware eligibility and execution verification in the precedents above.[4][1][7]

For the initial cohort, instrument the entire funnel:

`download → self-test passed → eligible → first funded job → first verified receipt → first usable payment → active on day 7`

Track retention both as “still connected” and “still completing customer-funded work.” Track subsidies separately. Otherwise an always-on fleet earning promotional credits can look like a healthy compute marketplace while revealing little about customer demand.

The strongest positioning is consequently narrower—and more credible—than “mining, but AI”: a simple operator experience, a supported workload catalog, explicit evidence of execution, and visibly funded settlement. Salad shows the onboarding pattern; Vast shows the operational floor; Akash shows why spending metrics matter; Gensyn shows what peer verification must actually contain.[1][2][3][7]

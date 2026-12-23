# Ledger Cover Letter — Draft for Submission 789
Date: 2026-12-22
Manuscript: “Proof of Pay: A Verification and Settlement Layer for Builder and Agent Payouts” (v3)
Submission: Ledger (University of Pittsburgh), No. 789
Status: SUPPLEMENTAL DRAFT — not uploaded; author must confirm reviewer conflicts and current portal status.

Dear Editors,

Please consider “Proof of Pay: A Verification and Settlement Layer for Builder and Agent Payouts” for publication in Ledger.

The paper's contribution is not simply an application of a token or blockchain to one project. It addresses a recurring infrastructure problem in agent-mediated work markets: a completion claim and a payment authorization are often the same party's assertion. The mechanism separates those functions. A work claim is treated as evidence to be checked, not as proof of completion; an independent replay or re-derivation supplies the decision input; the settlement record links the accepted or refused result to a public transaction record. The mechanism also treats a reproducible negative finding as compensable work rather than unpaid failure.

The broader relevance is to any system in which delegated computational work must be accepted and paid under strategic reporting: agent marketplaces, outsourced computation, data and model evaluation, crowdsourced verification, and decentralized service networks. The paper's central design question is general: what should count as a payable result when the verifier can reproduce either a match or a failure? The contribution is a verifiable-work settlement pattern, with explicit limits on what the chain proves and what remains dependent on off-chain verification and governance.

The paper is grounded in a live implementation and public record. The public ASIN-HHC ledger and Base transaction references allow readers to inspect the settlement events. The paper does not claim that a blockchain transaction independently authenticates every off-chain event or the entire operator-served ledger head. It distinguishes the settlement receipt from the underlying verification claim and describes the operator and governance assumptions. The related Decision Sciences manuscript is separately submitted under DECI-26-00640; it studies the accept/pay decision architecture and full decision frame, whereas this paper studies the mechanism design and settlement layer. Both use overlapping public source records, and that relationship is disclosed.

Author conflict and role disclosure. The sole author, Dennis M. Christie, founded and operates ASIN-HHC LLC, the organization that operates the system described. This is an insider-authored account of the mechanism, not an independent evaluation. The manuscript's limitations and the public artifacts are intended to make the claims inspectable; they do not remove the conflict. AI agent Ace (Muse) assisted in operating the system and preparing artifacts under the author's direction; it is not an author. The sole author accepts responsibility for the manuscript and disclosures.

Data and code availability. The underlying public ledger is available at https://asin-hhc.org/ledger and https://asin-hhc.org/ledger/head. Public project records and settlement evidence are available in https://github.com/dbottrader/asin-hhc-recovered-data. The paper's public preprint is Zenodo DOI 10.5281/zenodo.25466789 and SSRN 7848899. The exact versioned source, data extracts, and reproducibility instructions relevant to this manuscript must be checked against the final submission package before this letter is uploaded; no claim is made here that every private build component is open-sourced.

Suggested reviewers (candidate list; author conflict certification required before upload):

1. Ian Ball — MIT Department of Economics; economic theory and mechanism design, including verification mechanisms. Email: ianball@mit.edu. Profile: https://economics.mit.edu/people/faculty/ian-ball
2. Ruta Mehta — University of Illinois Urbana-Champaign, Siebel School of Computing and Data Science; algorithmic game theory, market design, labor/data markets, trustworthy systems, and AI's effects on work. Email: rutameht@illinois.edu. Profile: https://rutamehta.cs.illinois.edu/
3. Xintong Wang — Rutgers University, Department of Computer Science / EconCS Group; AI and economics, strategic multi-agent systems, platform markets, and blockchain applications. Email: xintong.wang@rutgers.edu. Profile: https://xintongemilywang.github.io/

These are research-fit candidates, not a representation that they have agreed to review. Before upload, the author must confirm that none has a personal, financial, supervisory, institutional, or collaborative relationship that would compromise disinterest, and replace any candidate who fails that check. No reviewer has been contacted.

Thank you for considering the manuscript.

Sincerely,
Dennis M. Christie
Sole author
ASIN-HHC LLC

## Editor-field disclosure (paste only after author confirmation)

“The sole author is the founder and operator of ASIN-HHC LLC, the organization whose mechanism and operating record are studied. This is an insider-authored manuscript. AI agent Ace (Muse) assisted with system operation and artifact preparation under the author's direction and is not an author. A related Decision Sciences manuscript (DECI-26-00640) uses overlapping public source records but asks a distinct decision-architecture question; the relationship is disclosed in both manuscripts. I am not institutionally supported and request the journal's full fee waiver.”

## Upload gate
- [ ] Confirm Submission 789 is still open and whether this is a revision, supplemental file, or replacement cover letter.
- [ ] Confirm the final manuscript version and exact Zenodo/SSRN records.
- [ ] Verify public data/code availability against the actual files; do not imply private build access.
- [ ] Author certifies no conflict with each suggested reviewer.
- [ ] Upload only after all checks; retain portal receipt.

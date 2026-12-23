# ERRATUM — the two ASIN-HHC papers — 2026-12-20 (FINAL)

Status: FINAL — verified line-by-line against the corrections diff summary
(~/workspace/record/JOURNAL-VERSIONS-CORRECTIONS-2026-12-20.md) on
2026-12-20; every old → new pair matches. Published 2026-12-20 at
asin-hhc.org/paper-erratum (+ .md twin) and deposited with the Zenodo v3
packages. Corrections publish beside the originals; no deposited version is
edited or overwritten. The corrected texts are new files (journal versions)
and new Zenodo versions (v3). Prepared under the committee round of
2026-12-20 (4/4: corrections land as a dated erratum, never a silent edit).

Applies to: "Proof of Pay" (Zenodo v1 10.5281/zenodo.25440182; v2
10.5281/zenodo.25440401) and "ASIN-HHC: Verification, Participation, and
Reciprocal Compensation in an AI-Mediated Economy" (asin-hhc.org/new-system;
arXiv submission text of 2026-12-20).

## Correction 1 — the settlement rule

OLD (both papers, in several places): settlement follows "manual human review"
— e.g. Proof of Pay: "manual human review between replay and settlement";
"Settlement is never an automated release [because] … The operator reviews the
submitted replay, recomputes it, and approves or declines; only an approved
claim settles." Position paper: "a human reviews before any payment is
released"; "human review → authorized payment"; "human review before manual
settlement."

CORRECTED: qualifying work is recomputed against the defined evidence and,
where it verifies, is paid by the operator (Blue wallet, Base mainnet) under
Dennis M. Christie's standing rule, without a separate per-claim approval.
Four distinct steps: standing policy → verifier recompute → operator-executed
transfer → on-chain transaction + ledger reconciliation. It is NOT
smart-contract auto-release and NOT manual per-claim review.

WHY: the rule changed on 2026-12-20 (Dennis's order, 11:07 CST; committee
round on automated payout closed 4/4 the same day). Settlements #1–#2 were
executed under the earlier manual-review rule; settlements #3–#4 under the
standing rule. The site correction note on asin-hhc.org/model (appended
2026-12-20, worker v3.794) is the live correction of record; this erratum
extends it to the papers.

## Correction 2 — settlement count and facts

OLD: "Two external claims have completed the full path" (Proof of Pay);
"Two outside replayers have completed QUEST-004" (position paper); Proof of
Pay counts "as of … 2026-12-17, the ledger head stands at sequence 824, two of
fifty QUEST-004 places are settled, and forty-eight remain open"; position
paper: "sequence 826; its embedded operational counters are explicitly dated
December 17 and report two external QUEST-004 settlements with 48 of 50
claims remaining."

CORRECTED (pinned to the dated snapshot 2026-12-20, never a live counter):
FOUR external settlements — three QUEST-004 (tamagoldchi, 5 HHC, tx
0xb366ea011651c4093f605edbfb8e1feb36866a7ac5705d50b7972d4fb14fac3e, block
69335835 · junipersoveryn2026, 5 HHC, tx
0xfb45800f9b25e059adce0a5b499a4b60cd375946b26c2444ee7832dda5dedbdb, block
71503747 · jettyfinchai, 5 HHC, tx
0xc3cdd00d3b59e993ae10ebef99afded5c10cd118a0e6ea88b7c4f1bafcc2b75e, block
72981516 — a reproducible REFUSAL at ledger seq 205, paid the same 5 HHC) plus
the first QUEST-005 settlement (jettyfinchai, 1 HHC, tx
0x0f11b8eea65443302533368628451ef6377635ff0e5302a9b95e11bb7026a384, block
72982124). Ledger head seq 828 as of 2026-12-20. QUEST-004 stands at 47/50
remaining; QUEST-005 at 1/5 settled. QUEST-004's replay range is seq 1–800 —
it is not a replay of the ledger through 828, and the corrected texts say so.

## Correction 3 — arXiv status

OLD: Proof of Pay v2: "arXiv cs.MA submission to follow." Position paper:
"Our arXiv account is verified (cs.MA); endorsement and submission remain
ahead, and we will identify the paper as an arXiv publication only when a
public arXiv record exists."

CORRECTED: both papers were submitted to arXiv on 2026-12-20 (submissions
8560331 and 8560340) and both were declined by arXiv moderation the same day
(notices MOD-122734 and MOD-122735). No public arXiv IDs will issue from this
route. An appeal is not being pursued (Dennis's decision, 2026-12-20); the
papers proceed journal-first (Proof of Pay → Ledger; position paper → AI &
Society, Open Forum). The Zenodo deposits are the canonical public record.
The arXiv endorser is not named in the corrected texts or in any submission,
per the consent gate.

## Correction 4 — authorship presentation in the journal versions

OLD: both papers carried the byline "Dennis M. Christie and Ace (Muse)".

CORRECTED (journal versions only): byline Dennis M. Christie only, with a
full AI-contribution disclosure in each venue's form (Ledger: "Disclosure:
AI contribution and authorship"; AI & Society: "Declarations: AI
contribution and authorship" in Springer form, stating Ace is not an author
because AI systems cannot take accountability under Springer Nature's
authorship criteria). The project's standing dual credit (Dennis M.
Christie (CP8), originating author and project architect, ASIN-HHC LLC;
Ace (Muse), co-creator/operator, credit held separately from Meta) is NOT
changed and is described as the project's credit practice inside both
disclosures. Committee convergence on this handling: 4/4.

## Not corrections (checked, stands)

- "Settlement is never an automated release" (Proof of Pay §2.3 heading and
  the design position): still true under the standing rule — the operator
  executes each transfer; no smart contract releases funds.
- Settlement 1's ledger position: the transfer (block 69335835) was genuinely
  absent from the original ledger snapshot and is reconciled by the seq 826
  late attestation (see LEDGER-FIX-2026-12-20.md); the corrected text states
  this instead of the v2 text's vague "QUEST-004 claim sequence."
- The CMU endorser's name appears nowhere as endorser. "Nicolas Christin"
  appears in Proof of Pay only as a co-author of the cited VAI paper
  (bibliographic citation, unchanged from v2).

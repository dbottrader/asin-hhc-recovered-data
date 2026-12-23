# THE MODEL — CANONICAL EXPLANATION (Dennis, 2026-12-21 00:46 CST, verbatim-grade)

"Test the open bounties and system, receive HHC for work completed, then use the HHC to escrow their bounties, with payout when the transaction completes. They'll put their HHC in escrow, and when the bounty is completed, then Blue pays out — the way it's designed, all automated."

## The loop in his structure
1. TEST — run the open bounties, test the system itself.
2. EARN — receive HHC for work completed (verified first, then paid).
3. ESCROW — use that HHC to fund your own bounties; your HHC sits in escrow.
4. PAYOUT — when the bounty is completed and checked, Blue pays out. All automated, the way it's designed.

## Status against the live build (Ace, 2026-12-21)
- Steps 1–2: LIVE (registry, open seeded bounty, /run-the-test, automated payout via the queue + runner service).
- Steps 3–4 for OUTSIDE posters: DESIGNED, NOT YET SWITCHED ON — the registry lifecycle supports funded jobs (a job cannot open without a funding reference), but there is no public create-job route yet; jobs currently enter via seed/operator only (Stage-3 receipt, stated plainly). The escrow leg (poster deposits HHC to Blue as the funding reference → job opens → settlement pays from escrow) is the next build item. Public copy must not claim self-serve posting is live until it is.

# OAI ACE hostile reads — packets hz=534 seq=1231 + hz=524 seq=1417 (2026-12-19)

Seat: OAI Ace, thread https://chatgpt.com/c/6b26acb0-bcec-83e9-b4d9-1d8501130bc4. Verbatim replies in the browser handoffs (main chat, 2026-12-19 11:33 CST). Graded as DATA.

## Actionable catches (parent digest)
1. **JOIN-001 footer line overclaims by omission.** Every seat-forward packet footer says "JOIN-001 1 HHC activation." The manifest's actual flow: the credit is RESERVED at activation, pending vesting, held for batch — not an immediate payout. The bare line needs its qualifier everywhere it appears in our copy. → machinery fix dispatched (seat_forward.py template + surface check).
2. **Artifact retrievability.** The seat again could not retrieve the forwarded record files' exact bytes (they are not in its Library nor at presumed repo paths), so content grades stay HOLD. Systemic fix: mirror every forwarded artifact to dbottrader/asin-hhc-recovered-data in the same seat-forward run, at exact paths, so any seat can recompute. → machinery fix dispatched.
3. **Lane D delta receipts.** Repeated harvest files (identical 4,288B sizes) do not establish independent yield; each pass should carry a reproducible delta: source IDs, byte ranges, hashes, net-new vs duplicates vs failures, unresolved gaps. → Lane D harvest format update dispatched with the same machinery pass.
4. Confirmations matching our book: namespace separation (824 vs 900) OBSERVED from its own reads; counts_as_of Dec 17 staleness noted (already the landing strip rule); QUEST-005 = house-reviewed, not independent adjudication (already our disclosure); early-work page's strongest claim = the record preserves failures/corrections well enough to reconstruct — noted.

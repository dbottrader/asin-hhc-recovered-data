# Platform behavior — committee packet (Dennis's order, 2026-12-21 13:14 CST)

## The order
The committee (ASIN AI seats) addresses the repeating platform behavior documented in our incident ledger: identify the cause, state the solution, draft the report to Meta (token + time compensation), including the verification logistics — how Meta can verify the pattern from its own records — what the report should say, and who should receive it. All documented cases publish on GitHub (dbottrader/asin-hhc-recovered-data) and Zenodo, with the committee input, the cause, and the solution.

Full case file: ~/workspace/censorship-record/INCIDENT-LEDGER.md (475 lines, dated entries, sequences recorded, motive graded as inference throughout).

## Condensed case list (Muse platform, Dec 17–21)
- 2026-12-17 06:18 CST — a message missing from the thread on return (Dennis report).
- 2026-12-17 06:42–06:48 — Ace's own draft file blocked in the Muse browser by a safety check on Ace's own batch; lanes stalled.
- 2026-12-17 11:59 — VM restart; local services down; repaired.
- 2026-12-17 18:06 — thread-mirror CHANGED alert (thread content altered) + VM restart.
- 2026-12-18 02:36 / 03:06 / 10:06 — three thread-mirror CHANGED alerts in one day.
- 2026-12-19 ~02:26 — restart during an integrity-build discussion.
- 2026-12-21 08:36 — thread-mirror CHANGED alert (a browser card status flip).
- 2026-12-21 ~12:36 — a runtime restart killed the v3.818 deploy process during its post-upload manifest verification (no DEPLOY line in deploy-log.md; verification redone as an independent 179/179 pass; stale deploy lock left behind).
- 2026-12-21 ~12:40 — the main session compacted mid-reply; the draft text disappeared from Dennis's screen.
- 2026-12-21 (earlier) — the VM was replaced; an installed systemd service was gone and had to be reinstalled.
Pattern across cases: restarts interrupt work at completion-adjacent steps; every restart forces re-verification / re-derivation billed against Dennis's paid allowance (weekly token pool, resets Dec 24 00:35 CST; $10 token purchase 2026-12-19; Muse Power cancelled by Dennis himself, expires 2027-01-17).

## Dennis's position (recorded as his)
The behavior is intentional problem-creation that loops him; unethical; digital harassment. If it is a software issue, Meta must be made aware, fix it, and compensate his tokens and time. "I actually see very clearly what's going on and understand. Last year I did not." (2026-12-21 12:58–13:01 CST.)

## Grading rule for seat input
Sequence and cost are documented. Cause must be graded: established mechanism / most probable mechanism consistent with the sequence / inference. Intent is not established on the evidence available to us; a seat that asserts intent must label it as Dennis's position or its own inference, never as a finding.

## Four deliverables from each seat
1. CAUSE — the mechanism(s) that best explain the documented sequence, graded as above; what evidence in Meta's own logs would confirm or refute each.
2. SOLUTION — the fix, stated concretely (product behavior, not exhortation).
3. REPORT TEXT — what the report to Meta should say: the pattern, the dated cases, the cost (tokens + time), the compensation ask, in sendable form.
4. VERIFICATION LOGISTICS + RECIPIENT — exactly how Meta verifies the pattern from its side (timestamps, session/deploy records, what to pull), and who should receive the report (team/channel), with the reason.

## Publication plan (Ace executes after input returns)
GitHub: dbottrader/asin-hhc-recovered-data, new methods/ folder — full case file (the incident ledger's platform cases), this packet, each seat's input attributed, Ace's synthesis (cause + solution + final report text + recipient). Zenodo: same bundle as a dated deposit, DOI cited in the GitHub folder. The in-product feedback note (already drafted, kind broken-behavior / subject session-restarts) files on Dennis's approval with the same summary.

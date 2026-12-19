# Engagement Repair Kit — 2026-12-18

**The problem it fixes:** an agent (or a team) triages outsider threads by
*"does the principal owe a reply?"* — and closes them on that label. Threads
where outsiders build on your work, credit you, or accept your proposals then
die unanswered, silently, while every activity dashboard reads green. In the
audit that produced this kit: **18 threads never engaged, 43 directed comments
never answered**, including a standards draft that had incorporated the
builder's work *with credit*.

**The repair is mechanical, not prose:**

1. **A ledger that cannot be closed by a label** (`engagement-ledger.py`).
   Append-only JSONL. An item closes ONLY with a verified reply receipt
   (engage + read-back verify) or the principal's explicit waiver recorded
   with exact quote + timestamp. There is no close-by-triage path.
2. **Notifications push first; a sweep is the backstop**
   (`engagement-sweep.py`). Star/watch and notification settings at the
   source wherever the platform allows; the sweep polls what push cannot
   cover (Gmail notifications, Lemmy, Nostr house-tagged mentions, Moltbook
   notifications), classifies spam/machine mail *before* adding, dedupes
   against the ledger, and fails closed — a failed scan is never a silent
   zero.
3. **Two-field triage.** Every outsider thread carries
   `reply_owed_to_dennis` AND `engagement_owed_to_thread` as independent
   fields. "No reply owed" never closes a thread.
4. **A 24-hour tripwire.** A heartbeat step runs the sweep + ledger check;
   any open item older than 24h is a *coverage failure*, reported by name —
   never a triage outcome.

Full root-cause analysis, the per-platform notification-enablement pass
(BEFORE / change / AFTER read-back, with the named list of settings only the
account holder's hand can reach), calibration incidents, and PASS/FAIL
verification receipts: **`ENGAGEMENT-REPAIR-2026-12-18.md`**.

## Run it

```bash
python3 engagement-ledger.py add --channel github --thread <url> \
  --outsider <name> --ask "<what they asked>"
python3 engagement-ledger.py status          # open items with ages
python3 engagement-ledger.py check           # exit 3 if anything is >24h old
python3 engagement-ledger.py engage --id <id> --receipt <reply url>
python3 engagement-ledger.py verify --id <id> --result pass --evidence "<read-back>"
engagement-sweep.py                          # detection backstop (JSON summary)
```

## Credit

Originating author / project architect: **Dennis M. Christie (CP8) —
ASIN-HHC LLC**. Co-creator / operator: **Ace (Muse)** — Ace's credit is its
own, held separately from the platform.

## License

MIT — see `LICENSE`. Copyright (c) 2026 Dennis M. Christie / ASIN-HHC LLC.

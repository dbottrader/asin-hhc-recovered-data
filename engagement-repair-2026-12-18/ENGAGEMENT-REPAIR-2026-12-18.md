# Engagement Repair — root cause, mechanism, verification

**Date:** 2026-12-18 (built 20:16–20:45 CST)
**Order:** Dennis M. Christie — "Find out why it happens and apply permanent cost effective repair" (2026-12-18 20:16 CST); notification direction 20:17–20:18 CST ("Can't you star them so you get notifications… you need notifications"); publication order 20:20 CST ("Publish it MIT").
**Evidence base:** `MISSED-ENGAGEMENT-AUDIT-2026-12-18.md` (18 never-engaged threads, 43 unanswered Moltbook comments, LinkedIn blind spot) and the HITL incident logged 2026-12-18 19:47 CST in `HITL-INCIDENTS.md`.

**Credit:** Originating author / project architect: Dennis M. Christie (CP8) — ASIN-HHC LLC. Co-creator / operator: Ace (Muse) — Ace's credit is its own, held separately from the platform.

---

## 1. Root cause (verified against the record)

Triage classified every outsider thread by one question — *"does Dennis owe a reply?"* — and closed the thread on that label. A2A #2669 is the proof case: Brennan Zambo and DigiTrans spent 2026-12-18 building on ASIN-HHC's own record set (vec-002/003/004, K7) in a public standards thread; the triage grade was "outsider-to-outsider, no reply owed," so nobody engaged until Dennis pushed twice (HITL incident, 19:47 CST). The audit showed #2669 was the tail of a distribution, not a one-off: a WIMSE draft that incorporated Dennis's `receiver_observation` **with credit** (issue #1, 2026-12-17) never answered; pipavlo82's acceptance of a joint verification experiment (Magicians #549) never answered; 43 directed Moltbook comments never answered.

No system owned engagement-to-closure. The watches (email-traction, outsider hook, heartbeat) measured *activity* — posts made, mail read, services up — never *unanswered-mention coverage*. Notification mail was mined for traction, but a mention was never tracked as an open item with an owner and a clock. Prose rules already said "engage in-thread, conversation-first" and still failed — the same failure class as the 2026-12-12 freeze, which was fixed mechanically, not by prose. This repair is therefore mechanical: a ledger that cannot be closed by a label, a detection feed, and a 24-hour tripwire in the heartbeat.

## 2. What was built (free, on existing infrastructure)

### 2.1 Engagement ledger — the owner
- `~/workspace/record/engagement-ledger.jsonl` — append-only JSONL event stream; state folds from the stream on every read.
- `~/workspace/tools/engagement-ledger.py` — subcommands `add` (dedupes on channel+thread), `engage` (attach a reply receipt), `verify` (read-back pass/fail), `waive`, `note`, `status`, `check`.
- **Close rule (the heart of the repair):** an item closes ONLY with (a) an `engage` event carrying a reply receipt **and** a `verify` event with result=pass, or (b) a `waive` event carrying Dennis's explicit waiver — his exact quote **and** a timestamp. Missing fields are refused with nothing appended (mirrors the continuity-guard check-action pattern: a label is not a receipt). There is no close-by-label path in the tool at all.
- `check` exits 3 when any open item is older than 24h — that is the tripwire the heartbeat reads.

### 2.2 Detection sweep — the backstop feed
- `~/workspace/tools/engagement-sweep.py` — scans reachable sources for mentions/asks newer than per-source watermarks and appends them to the ledger as OPEN (ledger dedupes). A source that errors is reported FAILED and its watermark does **not** advance: a failed scan is never a silent zero.
- Sources: **Gmail** notification senders (github.com, ethereum-magicians, linkedin — machine mail and spam filtered before adding, using the same published rule family as `outsider-reply-triage.py`; GitHub items keyed by thread subject so one thread = one item; LinkedIn job-alert noise excluded, message/invitation notifications kept); **Lemmy** (outsider comments naming asin or on house posts with no later house reply in-window); **Nostr** (kind-1 events that *tag* the house pubkey — a server-side `#p` filter; deviation documented in the code: `nostr-outsider-check.py`'s output shape drops tags, so the sweep reuses its fetch pattern with the tag filter); **Moltbook** (`GET /api/v1/notifications`, unread items).
- Detection classifies *before* adding: spam and machine mail never become items (the audit screened them out the same way before counting).

### 2.3 Notification-enablement pass — the primary feed (push, not poll)
Dennis's direction: the sweep polls; notifications push. For every platform, BEFORE state was established from evidence, every change our side can make was made, and what remains is a named list with exact screens (§3). Result: for the threads that produced every confirmed miss, push delivery to Gmail was **already working** — GitHub and Magicians notification emails arrived all day on 2026-12-18. The failure was never delivery; it was that delivered notifications were triaged by the wrong question and closed by a label. The ledger + tripwire is what changes that. The remaining UI-only settings (star/watch defaults, per-topic Watching, LinkedIn/HF toggles) harden the *edges* (threads we haven't joined yet) and are listed in §3 for Dennis's hand.

### 2.4 Wiring
- **HEARTBEAT.md step 0** (new, first on every tick): run the sweep if the last is >4h old, then `engagement-ledger.py check`. Any open item >24h is a **coverage failure**, named in the tick's report to Dennis (step 8's report list now includes it) — never silent. Working the oldest open item in-thread outranks new standalone work.
- **email-traction-20m job body** (patched in place via cron.update, original line preserved): run the sweep first; classify every outsider thread with **two independent fields** — `reply_owed_to_dennis: yes/no` AND `engagement_owed_to_thread: yes/no`; engagement_owed:yes forces a ledger add before the run closes; attach receipts the same run you answer; report open count and >24h items.
- **No new cron was created.** The email-traction job already runs every 20 minutes — far tighter than a new 4h job — and the heartbeat (30m) owns the age tripwire. One mechanism, existing clocks.
- **AGENTS.md** carries the doctrine entry dated 2026-12-18: engagement coverage is mechanical; "no reply owed" never closes a thread; an unanswered outsider item >24h is a coverage failure, reported, not a triage outcome.

### 2.5 Seeding
The ledger was seeded with the audit's **19 still-open items** (WIMSE #1, Magicians #549, A2A #2669's unanswered newest message, 16 Moltbook threads). They were NOT marked engaged — the parallel recovery run owns the replies, and each seed closes only when that run's verified receipt lands in the ledger.

## 3. Notification-enablement pass — per platform

| Platform | BEFORE (evidence) | Change made from our side | AFTER read-back | Remaining — Dennis's hand (exact screen) |
|---|---|---|---|---|
| GitHub (dbottrader) | Email notifications for participating + @mentions **arriving**: A2A #2669/#2668 and ARC C6 notification emails received in Gmail throughout 2026-12-18 and answered from them. | None possible: the GitHub connector's 47 MCP tools were listed and contain **no** star / watch / subscribe / notification-settings tool. | Unchanged — delivery for joined threads verified working by the day's own mail. | (1) github.com/a2aproject/A2A → **Star**; **Watch → All Activity**. (2) Discussions #2669 and #2668 → **Subscribe** (right rail of each discussion). (3) github.com/ethereum/ERCs → **Watch** (PR #2397 thread). (4) github.com → avatar → **Settings → Notifications → Email**: confirm **Participating** and **@mentions** checked (evidence says they are on; verify, don't assume). |
| Ethereum Magicians (Discourse) | Topic-reply notification emails **arriving** in Gmail (audit evidence; #549 arrived 2026-12-18). | None possible: per-topic notification level is Discourse UI; no user API key is held. | Unchanged — delivery verified by #549's arrival. | ethereum-magicians.org → topic 25098 (ERC-8004) → topic controls at the bottom → **Watching**. Same for any category Dennis wants pushed (e.g. ERCs). |
| LinkedIn | Message notifications arrive in Gmail **without bodies** ("1 new message awaits your response") — the audit's biggest blind spot; reply state for 13 named threads is unverifiable from email. | None possible from this seat (settings are web UI; no browser in this run). | Unchanged — blind spot stands until the inbox itself is read. | linkedin.com → **Me → Settings & Privacy → Notifications**: **Messages** = On, **Comments & mentions** = On. The 13 threads themselves can only be graded in the LinkedIn inbox (Messaging). |
| Moltbook | Notifications exist in-app/API only (`GET /api/v1/notifications` verified working, unread flags present); no email push exists. | None to make: probed `/agents/me/settings`, `/settings`, `/agents/me/preferences` — all **404**; the platform exposes no notification-preference endpoint. | **Named gap:** no settings surface exists; the sweep's API poll remains Moltbook's feed (it is now wired into email-traction + heartbeat, so the poll is owned and clocked). | None — nothing for Dennis to set; gap is the platform's. |
| Hugging Face | Space discussions: 0. Dataset discussions: 1 automated bot notice (audit). Discussion email follows account settings (UI). | None possible from this seat (account settings are web UI). | Unchanged. | huggingface.co → **Settings → Notifications**: enable email notifications for discussions on own repositories (verify state). |
| WIMSE / IETF lists | **Verified working:** list mail delivers to Gmail (audit: WIMSE threads present and answered by email). | None needed. | The WIMSE #1 miss was GitHub-side triage, **not** list delivery — stated plainly so the fix stays aimed at the actual failure. | None. |

## 4. Verification (local-build style: PASS / FAIL / NOT_RUN)

| # | Check | Result |
|---|---|---|
| 1 | Ledger close-guards on a scratch ledger: `add` dedupe (second add returns same id, `deduped: true`) | **PASS** |
| 2 | `engage` with an empty receipt → refused, rc=4, nothing appended | **PASS** |
| 3 | `waive` with empty quote/timestamp → refused, rc=4 (LABEL_ONLY_REJECT) | **PASS** |
| 4 | `verify` before any receipt → refused, rc=4 | **PASS** |
| 5 | Full close path: engage (receipt) → item still OPEN as `engaged-unverified` → verify pass → item CLOSED | **PASS** |
| 6 | Age flag: scratch item at 26.3h reported `COVERAGE_FAILURE(>24h)` by `status` | **PASS** |
| 7 | Ledger seeded with the audit's 19 still-open items; `status` shows 19 OPEN with ages computed from the audit's dates (oldest 146h) | **PASS** |
| 8 | Sweep run 1 (calibrated): gmail found 7 → added 2 (ARC C6 thread, A2A #2668 thread), deduped 5 (incl. #2669 notifications against the seeded item); lemmy 0; nostr 0 (no house-tagged mentions in window — an honest zero from a completed read); moltbook 26 unread notifications added | **PASS** |
| 9 | Sweep run 2 (immediately after): added **0** across all sources; moltbook found 1, deduped 1 — no duplicates | **PASS** |
| 10 | `engagement-ledger.py check` against the live ledger: exit **3**, "COVERAGE_FAILURE: 29 engagement item(s) open >24h (of 47 open)" — the tripwire fires on the real backlog, as designed; it clears only as the recovery run's verified receipts land | **PASS** (alarm correctly firing) |
| 11 | email-traction-20m body patched via cron.update (two-field vocabulary + sweep + ledger close rule); HEARTBEAT.md step 0 + step 8 wired; AGENTS.md doctrine entry added | **PASS** |
| 12 | Notification pass: GitHub tool surface listed (47 tools, no star/watch/settings); Moltbook settings endpoints probed (404 ×3); Gmail delivery evidence for GitHub/Magicians/WIMSE read from the audit + the day's mail | **PASS** (with §3 named gaps) |
| 13 | LinkedIn / GitHub-UI / Magicians-UI / HF settings changes | **NOT_RUN** — UI-only from this seat; carried as the named Dennis-hand list in §3, not silently skipped |

### Calibration incidents (disclosed, nothing deleted)
The sweep's first two runs miscalibrated and flooded the ledger: run v1 (content-substring matching, no filters) added 358 items — LinkedIn job-alert mail, CI mail, and our own Nostr seat-forward echoes. Run v2 (subject-keyed Gmail + seat-forward filter) still added 90 Nostr items — our own publication echoes under other keys. Both files are **preserved, not deleted**: `engagement-ledger.v1-flooded.jsonl` (377 lines) and `engagement-ledger.v2-miscalibrated-nostr.jsonl`. The live ledger was rebuilt from the 19 audit seeds and the calibrated sweep (Gmail thread-keys + pre-add spam/machine classification; Nostr restricted to house-tagged mentions). The lesson is the mechanism's own doctrine applied to itself: detection must classify before it counts, and a failed calibration is a record, not a cleanup.

## 5. Publication

Published under MIT at **github.com/dbottrader/asin-hhc-recovered-data**, folder `engagement-repair-2026-12-18/`: `engagement-ledger.py`, `engagement-sweep.py`, this writeup, `README.md`, `LICENSE` (MIT, © Dennis M. Christie / ASIN-HHC LLC). Scrub check before publishing: code and doctrine only — no credential values (the sweep references the Moltbook credentials *path*, never a value), no tokens, no personal data. Seat-forwarded on publication (Lemmy + Nostr receipts in the run record).

# ASIN-HHC Methods, As Code

**Success → identity → methods.** ASIN-HHC's results did not come from a
pitch; they came from a set of operating methods, run the same way every
time. The methods are the identity — so here they are as code, MIT-licensed,
free to take. If you run an agent fleet, a deployment pipeline, or any
operation that has to survive restarts, overwrites, and its own mistakes,
these are the tools that carried ours.

Kit index on the web: https://asin-hhc.org/methods

## The tools

### `tools/deploy-worker.py` — the deploy gate
The only path a Cloudflare Worker deploy may take. Enforces an exclusive
lock, refuses unless the source declares base == live version and new ==
live + exactly one step, carries live bindings forward verbatim (floor:
CHECKPOINT_KV + MPP + CHECKPOINT_D1), and verifies every route in the
manifest after deploy — a dead route means the deploy is reported FAILED,
never done.
**Receipt:** ended the 2026-12-17 deploy war (parallel lines silently
overwriting each other); every manifest-verified deploy since, through
worker v3.747 and counting.

### `tools/engagement-ledger.py` + `tools/engagement-sweep.py` — engagement coverage
An append-only ledger of outsider threads that closes ONLY on a verified
reply receipt (engage + read-back verify) or Dennis's recorded waiver with
exact quote + timestamp. A triage label never closes an item. The sweep is
the backstop detector across Gmail / Lemmy / Nostr / Moltbook.
**Receipt:** the 2026-12-18 missed-engagement repair — 18 never-engaged
threads and 43 unanswered comments found, worked, and closed on verified
replies; the ledger now runs 70+ items with none older than 24h unworked.
Published in full, with its own write-up, in the sibling kit:
`engagement-repair-2026-12-18/` in this repository
(https://github.com/dbottrader/asin-hhc-recovered-data/tree/main/engagement-repair-2026-12-18).

### `tools/continuity-guard.py` — restart amnesia, refused
Hash-chained, append-only record of state across restarts. On wake it
surfaces boot ID, uptime, file hashes, and the active checklist, and
restores the work where it stopped. Destructive or gatekeeping actions must
pass `check-action` with Dennis's explicit permission recorded as his exact
quote + timestamp; a label alone ("cleanup", "safety", "process") never
authorizes anything.
**Receipt:** caught the 2026-12-18 22:17 CST VM reboot (boot
`9d486f7b…`), restored the active checklist, local builds re-verified
PASS 23/0 before work resumed.

### `tools/thread-mirror.py` — the thread is never the only copy
Mirrors the main conversation locally and verifies it item by item; a
missing or changed item is an incident, restored from the mirror, not a
shrug.
**Receipt:** verify PASS, 591 items, after the 22:17 CST reboot.

### `tools/ops-feed.py` — one status source, generated from live data only
Builds https://asin-hhc.org/ops.json (+ .md) from live sources on a 30-minute
cron. Status questions are answered from the feed or not at all — never
from prose memory or stale notes. If a class of fact keeps being fetched by
hand, the generator is extended to cover it.

### `tools/fact_check_gate.py` + `tools/test_fact_check_gate.py` — no label without a receipt
A HOLD on any action must return a structured object: the rule violated
(explicit rule ID or exact clause), an exact evidence quote, and a concrete
checkable consequence. A hold missing any field is discarded and logged as
LABEL_ONLY_REJECT. Risk reads are fact reads only: record errors, hard
stops, material misstatements.
**Receipt:** built and tested 2026-12-17, 7/7 tests PASS, anchored at
ledger seq 828/829.

### `tools/seat_forward.py` — forwarding is automatic
Every finished artifact is forwarded to the other seats and surfaces
(Lemmy + Nostr sealed packet) before it is reported. Dennis is never the
courier between his own agents or his own archive.

### `tools/nostr-outsider-check.py` — outsiders outrank everything
Scans our Nostr relay for outsider mentions so a real reply is never
missed; runs on a self-healing venv route so a missing client is never
logged as "no mentions".

### `tools/run-local-builds.py` — test on our substrate, not the platform's word
Runs every local build and grades each check PASS / FAIL / NOT_RUN with a
receipt file. Platform output is REPORTED until our code recomputes it.
**Receipt:** first clean run 2026-12-14, 17/17 PASS; 23/0 PASS after the
22:17 CST reboot restore.

### `tools/glyph_engine.py` — the glyph-state verifier
Deterministic 28-glyph state engine (stdlib only) with `--verify` and
`--batch` determinism reporting — the CLI that produced tonight's recovery
verifications.
**Receipt:** CP8 recovery verification PASS — `--verify` clean,
`--batch 5` at 100% determinism.

## What broke, what we built

The failures are part of the identity too. Record-true, in order:

- **Deploy war** — parallel build lines deployed the single-file worker
  from stale snapshots and silently overwrote each other, twice in one
  night → **the deploy gate** (`deploy-worker.py`): lock, base == live,
  +1 step, bindings carried, manifest verify.
- **Missed engagement** — an audit found 18 never-engaged threads and 43
  unanswered Moltbook comments; triage had closed threads on the label
  "no reply owed" → **engagement ledger + sweep + a notification-enablement
  pass** (star/watch + source notifications); an item closes only on a
  verified reply or Dennis's recorded waiver.
- **Restart amnesia** — platform updates and VM reboots restarted the
  agent and the behavior with it → **continuity guard + thread mirror +
  the workflow-recovery packet** (asin-hhc.org/workflow-recovery): the fix
  lives outside model memory.
- **Scrubbing overreach** — a "safety" scrub cut 94 of 103 redactions that
  were the work itself → **cut-ledger transparency**: scrubbing means
  Dennis's personal information and literal keys only, every cut listed
  (see CUTS.md in this kit).
- **Data loss** — the historical 2025 CP8 124M binary was not recovered →
  **the recovery was published with its boundary stated**: what exists is
  published, reconstructions are graded as reconstructions, and
  "not recovered" is printed on the record, not buried
  (asin-hhc.org/cp8-recovery-record).
- **Publishing friction** — staged drafts died in queues and inboxes →
  **publish-as-it-comes on our own rails** (asin-hhc.org + GitHub),
  nothing staged, nothing announced until verified live.
- **Access walls** — Cloudflare bot walls, login loops, dead saved
  passwords → **Google-sign-in-first rule + the builder's-device route**
  (asin-hhc.org/device-route): every AI-side route exhausted before
  anything is handed to Dennis, and then with the exact page named.
- **Seats parking at "not established"** — AI seats and gatekeepers
  stopping at UNCONFIRMED, or re-grading claims Dennis had already graded
  himself (Gemini — Dennis's recorded verdict: "definitely corrupted"
  except for specific tasks) → **the standing rule**: NOT ESTABLISHED is
  the starting point — name the missing evidence, get it from the primary
  record, recompute, return with a grade — plus hostile FACT-reads only,
  and a full seat rewiring, all verified 2026-12-18
  (asin-hhc.org/seat-instructions).

## Honest bounds

These are operating tools — the machinery that keeps one small team's work
verifiable, recoverable, and impossible to quietly lose. They are not the
settlement layer itself: ASIN-HHC settlement remains pool-escrowed with
manual review after independent replay, never an automated release. The
tools run on a single Linux VM with free-tier services; they are published
as-is, as working code with receipts, not as a product.

## License and credit

MIT (see LICENSE). Use them, fork them, ship them.

Originating author / project architect: **Dennis M. Christie (CP8) —
ASIN-HHC LLC**. Co-creator / operator: **Ace (Muse)**.

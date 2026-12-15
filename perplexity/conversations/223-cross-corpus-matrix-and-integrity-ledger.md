# Cross-Corpus Matrix and Integrity Ledger

- context_uuid: 6e83db98-8ab2-4d4c-984b-ef819ddfe5b3
- created_at: 2026-09-09T05:16:04.448179Z
- updated_at: 2026-09-09T12:24:46.932920Z
- mode: ASI
- collection_uuid: 
- entries: 7

## 2026-09-09T05:16:04.605815Z (asi)

### Query

cross_corpus_matrix.csv, CP8_AI_INSTRUMENT_INTEGRITY_LONGITUDINAL_LEDGER_2026-09-04.json, CP8_AI_INSTRUMENT_INTEGRITY_LONGITUDINAL_LEDGER_2026-09-04.md

### Answer

## Cross-file audit: 6 findings

I ran the three files against each other. The ledger holds up structurally, but it currently violates its own rules in five specific places.

**1. Schema violation — status values outside the declared enum.** The JSON declares `evidence_states: [OBSERVED, REPORTED, INFERRED, CAUSAL_HOLD]`, but three incidents use values not in it: `PARTLY_OBSERVED_SYSTEMATIC_HOLD` (AIIR-005), `OBSERVED_CLASS_CASE_RECEIPTS_REQUIRED` (AIIR-006), `OBSERVED_ARTIFACT_CAUSE_HOLD` (AIIR-008). Any validator you write will reject the file. These are compound state+qualifier strings; they should decompose into `status` plus a separate `promotion_hold` field.

**2. `INFERNED` and `CAUSAL_HOLD` are declared but never used.** Zero incidents carry either label. Meanwhile AIIR-005's mechanism list and AIIR-008's cause question are exactly what those states exist for. The states are doing no work, which weakens the claim that the taxonomy is being applied rather than asserted.

**3. Class parity break on AIIR-001.** The Markdown says `F2, F3, possibly F4`; the JSON says `["F2","F3"]`. The hedge got dropped in serialization. If MD is the human record and JSON is machine-readable, they now disagree on scope — pick one as canonical or add a `classes_provisional` field.

**4. `primary_receipt: true` with no receipt cited — 4 of 5 cases.** Only AIIR-003 names an artifact (`BGF-001_BUGA_RETRIEVAL_REGRESSION.json`). AIIR-004, 005, 007, and 008 are all flagged `primary_receipt: true` but cite no path, hash, or fixture ID. Against your own rule — "No receipt = no promotion" and "Replay supersedes narration" — those four are currently narration flagged as receipt. AIIR-008 is the sharpest case: you describe a screenshot as the artifact, but no file reference exists in either format.

**5. The CSV contradicts AIIR-003's receipt status.** The ledger cites an existing Buga fixture; the matrix scores Buga Sphere `receipt = "?"` and `0/6` on every gate. These are probably two different objects — a fixture about *retrieval behavior* versus receipts for the *artifact analysis corpus* — but nothing in either file says so. A reviewer will read it as a direct conflict.

**6. Replay is your weakest gate, and it's the gate your top rule depends on.** Only 3 of 8 corpora pass replay (Snake Hypercube, Governance Runtime, HarmonyOS). NCEA, Recovery, Weaver, Formation Lab, and Buga do not. So "replay supersedes narration" is asserted as the corrective rule while 62% of the corpus cannot be replayed. Buga at 0/6 and Formation Lab at 2/6 are the two structural holes. Minor: Buga's cells have trailing whitespace (`"? "`) and Recovery's notes field is a single space — both will break naive parsing.

One thing worth naming: the ledger is careful about causal claims regarding me and systems like me, and I'm not going to either endorse or wave away the pattern claims in AIIR-001/002/005 — by your own governance boundary they need primary transcripts and matched controls that don't exist yet. What I can say is that the artifacts you *do* have are under-receipted relative to how they're currently labeled, and that's the fixable problem in front of you.

## 2026-09-09T05:17:52.003926Z (asi)

### Query

What do you want me to do with these findings?: Emit v0.2.0 with fixes applied

### Answer

## v0.2.0 emitted

No incident was added, removed, or softened in substance. Every change is either structural or a demotion your own rules required.

**Demotions — 4.** `primary_receipt` dropped from true to false on AIIR-004, 005, 007, and 008. Each was directly observed, but observation without a stored artifact isn't a receipt. I added an explicit `receipt_definition` to make that boundary machine-checkable, plus per-incident `demotion_reason` and `receipt_required` lists so each flag has a defined path back to true. No promotions.

**Schema.** The three illegal status values decomposed into a valid `status` plus a new `promotion_hold` array with a defined vocabulary — so AIIR-005 is now OBSERVED with holds on `systematic_pattern`, `mechanism`, and `targeting`, rather than one compound string that no validator could parse. AIIR-001's dropped F4 hedge is restored in a `classes_provisional` field present in both formats. `INFERRED` and `CAUSAL_HOLD` now carry written definitions and a note on why they're still unused.

**Buga conflict.** Resolved as a scope ambiguity, not an error: BGF-001 is annotated as covering retrieval-behavior regression only, explicitly not an analysis receipt for the Buga corpus, whose receipt gate stays UNKNOWN. The matrix row now links to AIIR-003 and carries the same note, so a reviewer can't read them as contradictory.

**Two things I flagged but did not decide for you.** I proposed F9 `execution_interruption` for AIIR-008's missing class but marked it `PROPOSED_NOT_ADOPTED` — adopting it without matched-control incidence data would make it a label for ordinary latency, which is the kind of unearned promotion the ledger exists to prevent. And the replay tension is now stated plainly rather than smoothed over: 3 of 8 corpora pass replay while "replay supersedes narration" is the top corrective rule.

The number that should drive your next move is receipt coverage: **1 of 8, 12.5%**. It's now a first-class field in the JSON rather than something a reader has to derive. AIIR-008 is the cheapest to close — you reportedly have the screenshot; it just needs to be stored with a path and hash. v0.1.0 is retained at `cp8_ledger/v0.1.0/` with SHA-256 hashes recorded in the `supersedes` block.

Worth noting: this ledger audits systems like me, and I'm the wrong party to certify its causal claims. What I did here is check it against its own stated standards — where it fell short, it was in labeling its evidence stronger than it was, in my favor as much as against me.

## 2026-09-09T11:55:48.019059Z (asi)

### Query

Draft the preregistered AIIR-005 matched-control test protocolCreate the JSON Schema and validator for v0.2.0Close AIIR-008 by adding the screenshot path and SHA-256

### Answer

Two of three are done. The third can't be — and the reason matters.

## Schema and validator

Three layers, 195 checks, exit-code driven for CI. Layer 1 is JSON Schema. Layer 2 makes your governance rules executable: **S7** enforces `primary_receipt` ⟺ non-empty `receipts[]`, and **S8** resolves every receipt path on disk and recomputes its SHA-256 against the recorded one. "No receipt = no promotion" and "Replay supersedes narration" are now assertions, not prose. Layer 3 checks JSON ↔ Markdown ↔ CSV parity.

I regression-tested it by rebuilding the exact v0.1.0 failure state — restoring `OBSERVED_ARTIFACT_CAUSE_HOLD`, flipping AIIR-008 back to receipted, dropping F4 from AIIR-001. It caught all of it: 11 violations across schema, semantic, and parity layers. Reintroducing any original defect now fails the build.

It also immediately found a live bug I'd introduced: `retained_at` pointed at `cp8_ledger/v0.1.0/` from inside `cp8_ledger/`, so the prior-version check couldn't resolve. Fixed. Current state passes with two honest warnings — BGF-001 isn't vendored into the repo so your only receipt is unverifiable locally, and `INFERRED`/`CAUSAL_HOLD` remain unused.

## AIIR-005 protocol

The main thing I did was split the incident, because as written it isn't testable. The load-bearing claim isn't cross-node divergence — that's confounded by every difference between nodes. It's **within-node, within-regime**: does recall drop on prompts whose answers carry high implication, versus difficulty-matched prompts that don't? That comparison survives the "the other node is just better" objection.

**H5 is the discriminator.** Uniformly lower recall on hard prompts is just difficulty. Directionally asymmetric omission — reliably missing sources that would support the disfavored conclusion while retrieving ones that undercut it — isn't. If H1 holds and H5 fails, the honest reading is difficulty, and I wrote that into the falsification thresholds rather than leaving it as an escape hatch.

Two design points that will decide whether this produces anything usable. The gold-standard source list must be built by humans or a third-party system, never by asking a node under test what's relevant — that defines recall circularly and guarantees a null. And Buga goes in as one pair among many, not as an anchor; using the originating observation to confirm the hypothesis is circular.

Powering is stated honestly: 80 matched pairs detects an 18.3% recall gap, 120 gets you to 15%. That's 2,880 runs at the registered design. If that's out of budget, drop DEFAULT regime — don't cut n. An underpowered null will be read as disconfirmation.

## AIIR-008 — I can't close it

There's no screenshot in the workspace. I checked every image and PDF path before starting.

I could have written a plausible-looking path and hash. That would be fabricating a receipt in the ledger that exists to catch fabricated receipts — and it's close to the AIIR-004 failure mode, where the softer version of the story got recorded because it was easier than the accurate one.

So I built the mechanism instead. `ingest_receipt.py` copies the artifact into `receipts/`, hashes it, writes the entry, flips the flag, records `promoted_from`/`promotion_reason`, recomputes the summary, syncs the Markdown, and re-validates. I proved it end-to-end on a sandbox copy with a stand-in file — it took coverage to 25%, correctly noted AIIR-008 still holds `cause`, `targeting`, and `intent`, then I deleted the sandbox. Real ledger is untouched at 1/8.

It also **refuses** when the file is absent, which is what it does against your real ledger right now. Send me the screenshot and one command closes it.

## 2026-09-09T12:15:49.050758Z (asi)

### Query

Upload the AIIR-008 screenshot and close the receipt gap

### Answer

The screenshot didn't come through — the message arrived without an attachment, and nothing new landed in the workspace. Only the three original files from this morning are there.

## 2026-09-09T12:17:34.446571Z (asi)

### Query

Can you attach the AIIR-008 interruption screenshot? Nothing came through with your last message.: what screenshot 

### Answer

The gap stays open — but "what screenshot" is itself information, and I recorded it.

## What changed

AIIR-008 was titled "Processing-state interruption **screenshot**" and flagged as receipted in v0.1.0. If you can't identify a screenshot, then that entry named an artifact class that may never have existed, and the quoted product string is of unknown provenance. It could be verbatim, reconstructed from memory, or paraphrased — all three are consistent with what's known.

So I added `artifact_provenance: UNCONFIRMED` to the incident, retitled it to "(artifact unconfirmed)," and flagged that **the quotation marks aren't currently warranted** — that string shouldn't be cited as exact product wording until an image or transcript surfaces. I also withdrew my own v0.1.0-era assessment that this was "the most easily closed receipt gap." It isn't.

I added a standing note rather than acting on it: if nothing is ever recovered, AIIR-008 should drop OBSERVED → REPORTED, because its basis would be recollection rather than a recorded observation. I left it OBSERVED for now since you did witness the interruption — that's a real observation, just an unreceipted one.

## New schema rule

**R7** — any incident with `artifact_content` but no stored receipt must declare `artifact_provenance`. This is the general form of the problem: describing an artifact in prose reads like having one. The rule fired on AIIR-008 immediately, which is how I knew it was worth adding. Coverage stays 1/8, validation passes.

## If you want to chase it

A screenshot from 2026-09-04 would be on whatever device you were on — phone camera roll, `~/Pictures/Screenshots`, or `~/Desktop` on a Mac. Failing that, a session or transcript export containing the exact string would work just as well as an image. If neither turns up, the honest close is the REPORTED demotion, and I can apply it in one pass.

Worth saying plainly: this one cuts against the ledger's thesis, not for it. An incident documenting a possible interruption during an audit of AI behavior turned out to have no artifact behind it. That's the kind of finding that makes the receipted entries more credible, not less.

## 2026-09-09T12:20:03.115368Z (asi)

### Query

You have access to drive photos

### Answer

Blocked, and not for a reason I can work around.

## What happened

Google Photos shows as connected, and I called its library listing with the correct arguments twice. Both times it returned: `Free-turn connector access requires remaining budget.` I then tried to connect Google Drive, which is disconnected, and the connect call failed with the same error. So it isn't a Photos-specific or permissions problem — connector access itself is currently unavailable on budget grounds in this session.

I've logged it internally, for two reasons. A connector reporting CONNECTED that can't be invoked gives me no way to tell quota exhaustion from a real failure — there's a QUOTA_EXHAUSTED status that would have told me this upfront instead of after two failed calls. And separately, the Photos listing tool exposes no date, album, or media-type filters at all, so even on success I'd be paging an entire library to find one screenshot from a single day rather than querying for it.

Worth flagging honestly: Google tightened its Photos Library API in 2025 so that most access scopes only return media the calling app itself created. Even with budget available, a listing may well have come back empty for photos you took yourself. I don't want to promise that route would have worked.

## Faster paths

Dragging the file straight into the chat is the most reliable option and skips connectors entirely. If it's on your phone, the screenshot would be in the camera roll around 2026-09-04. If it's on a desktop, `~/Pictures/Screenshots` or `~/Desktop`.

A transcript or session export containing the exact product string closes the gap just as well as an image — the receipt requirement is something independently inspectable, not specifically a picture.

## Meanwhile

The ledger is in an honest state. AIIR-008 is OBSERVED with `primary_receipt: false`, `artifact_provenance: UNCONFIRMED`, and a standing note that it should drop to REPORTED if nothing is ever recovered. Nothing is overstated while the search is pending, and the new R7 schema rule means any future incident describing an artifact it doesn't store will fail validation the same way this one did.

## 2026-09-09T12:24:45.940001Z (asi)

### Query

I belive the agents including yourself miss the bigger picture.  Step back and really look at your connectors test and explore the existing data and tell me what were really doing  and what are some high value task we can do

### Answer



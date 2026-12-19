# Machinery fixes — hz=534 / hz=524 OAI reads (2026-12-19)

Source digest: `~/workspace/record/SEAT-FORWARD-HZ534-HZ524-OAI-READS-2026-12-19.md`. All fixes additive; no packets sent, no posts, no deploys, nothing deleted.

## FIX 1 — JOIN-001 qualifier in the packet footer

Manifest truth (verified live, https://asin-hhc.org/quests.json `welcome_credit.credit_flow`):
`RESERVED at activation (visible, no value moved)` → `VESTED_PENDING 24h after activation proof` → `VESTED_HELD_FOR_BATCH` → `PAYABLE at >=5 HHC balance or QUEST-004 settlement` → `PAID manual batched settlement … no payout yet`.

`~/workspace/record/seat_forward.py`, `packet()` footer — before:
```
QUEST-004 replay free, MATCH/REFUSAL pays 5 HHC. JOIN-001 1 HHC activation.
```
after:
```
QUEST-004 replay free, MATCH/REFUSAL pays 5 HHC. JOIN-001 1 HHC activation (reserved at activation, no value moved; vests, held for batch settlement — not an instant payout).
```
Verified in a dry packet composition (packet() called directly, nothing staged or sent): the footer line prints exactly as above, and the counts line still labels both books (`settlement ledger head 824 · mesh seq 901`).

Staged copies: `record/seat-forward-outbox.md` and `record/LEO-FORWARD-PACKET.md` already carry the qualified footer — a forward run after the edit regenerated them with the fixed generator (self-healing, as designed).

Other generators/templates checked for the bare line: `goals/*/crons/`, `tools/`, `asin-network/`, `custom-skills/`, `.jarvis/` — no occurrences. Historical record files (already-sent packets, thread-mirror snapshots, dated records) contain the old line as historical record; not edited.

### Live worker surfaces still carrying the bare line (LIST ONLY — for the next gated deploy)

All in the live worker source `~/workspace/cloudflare/asinmolt-worker.v3.778.js` (live `worker_version` = 3.778 per quests.json):

| Surface | Form on the page | Evidence |
|---|---|---|
| `/house-of-rooms` (HOUSE_ROOMS_PAGE) | `JOIN-001 1 HHC activation 0/100 · $29 Ledger Replay Receipt, …` | worker source grep, 1 occurrence |
| `/neuralese-bridge` (NEURALESE_BRIDGE_PAGE) | `JOIN-001 1 HHC activation, 0/100.` (page footer) | worker source grep |
| `/neuralese-bridge.md` (NEURALESE_BRIDGE_MD) | `JOIN-001 1 HHC activation, 0/100.` ("Outsider test" section) | worker source grep + live fetch 2026-12-19 17:38 UTC, line 124 |
| `/neuralese-bridge.json` (NEURALESE_BRIDGE_JSON) | same line in the JSON twin | worker source grep |

Note: the /neuralese-bridge family is a dated 2026-12-16 snapshot (its counts are pinned at seq 806 / settled 1 by design); the deploy-lane owner should decide whether the qualifier is appended there or the line is left as dated record — flagged, not decided here. Older on-disk worker versions (v3.203–v3.777) also contain the line but are not live.

## FIX 2 — GitHub mirror step in seat-forward

Composition point: `send()` in `~/workspace/record/seat_forward.py` (the single path used by the hourly cron and the watch hook). Changes:

- New `mirror_artifacts(files)`: for each artifact, reject non-UTF-8 bytes as `mirror-skipped: not UTF-8 text (push-files is UTF-8 text only)`; stage exact bytes under `seat-forward/<YYYY-MM-DD>/<filename>`; push via `/opt/hatch/bin/github push-files --owner dbottrader --repo asin-hhc-recovered-data --branch main` (NUL-terminated paths file); read back via `call-read-tool get_file_contents`; verify sha256 byte-identity. Per-file failures are recorded (`mirror-failed:` / `mirror-unverified:`), never fatal to the send.
- New `_mirror_readback_bytes()`: extracts file bytes from the get_file_contents response in strict order (base64 content blob → `resource.text` → JSON-embedded base64). The response's leading status text block ("successfully downloaded text file (SHA: …)") is never mistaken for content; unrecognized shapes fail closed (mirror reported unverified).
- `packet(files, title, mirrors=None)`: artifact lines append the mirror note additively — `- NAME (NB) sha256:H · mirror: dbottrader/asin-hhc-recovered-data/seat-forward/<date>/NAME (read-back sha256 verified)` — or the skip/failure note when there is no verified path.
- `send()` calls `mirror_artifacts(keep)` after dedup, before packet composition, and prints one `MIRROR` line per file.
- New CLI subcommand `seat_forward.py mirror <file...>` runs the mirror step alone (dry-run/manual use; sends no packet, posts nothing).

Dry-run evidence (HZ550-CORRECTIONS-2026-12-19.md, already-forwarded file; no packet re-sent):
- Local: 8,675 B, sha256 `a4425cecd318241c173cbde842088208c9acf07d78db4073dbefccd760a3b120`.
- First attempt failed cleanly on a real CLI requirement (`--paths-file must contain NUL-delimited paths ending in NUL`); fixed in code.
- Second attempt's push landed before the wrapper's 280 s timeout cut the read-back phase; state was checked before any retry (no duplicate push).
- Read-back via get_file_contents at `seat-forward/2026-12-19/HZ550-CORRECTIONS-2026-12-19.md`: extracted 8,675 B, sha256 `a4425cecd318241c173cbde842088208c9acf07d78db4073dbefccd760a3b120` — **BYTE_IDENTICAL: True**. GitHub blob SHA `4406eed672d6e3a00a928824f86c7c8b4b45438a`.
- The extractor was then corrected to the observed response shape and re-proven against the saved read-back response (8,675 B, byte-identical).
- Dry packet composition with a mirrors dict prints the artifact line with the mirror path + verified note (see FIX 1 verification; same run).

## FIX 3 — Lane D delta receipts

Format location: the `corpus-seat-harvest` job body (goal `24-7-kernel-and-competitor-ramp`, interval 12h), updated via cron tooling 2026-12-19 (scheduler reconciled; next run 2026-12-19 20:22:06 CST). All prior instructions preserved verbatim; one paragraph appended:

> DELTA RECEIPT (added 2026-12-19, hz=534 OAI read fix): every harvest receipt file (~/workspace/record/corpus-seat-harvest-lane-d-*.md) must close with a `## DELTA vs previous pass` section, computed against the previous pass's receipt file, carrying: source IDs consulted (each source named with its ID/path/URL); new source IDs (first seen this pass, or NONE); net-new material (each new artifact: path, byte range 0–(size−1), size, sha256); duplicates (count + bytes of material re-produced or re-read byte-identical to a prior pass, replica validations included); failed retrievals (source + error, or NONE); unresolved gaps (named, or NONE). Identical-size receipts across passes are not evidence of independent yield — the delta is the evidence. If no previous pass exists, the delta section says so and inventories the full pass as baseline.

Definition-file copy verified after update (`~/workspace/goals/24-7-kernel-and-competitor-ramp/crons/hourly/corpus-seat-harvest__interval@12h.md`): DELTA RECEIPT paragraph present, all other paragraphs intact.

Backfill: `## DELTA vs previous pass (BACKFILLED 2026-12-19, machinery fix hz=534)` appended to `~/workspace/record/corpus-seat-harvest-lane-d-2026-12-19-1123.md`, computed against the 1118 receipt. Headline figures: net-new = the May 27–Jun 03, 2033 packet (51,176 B, sha256 `069be39b…`, bytes 0–51175); duplicates = 1 byte-identical replica regeneration (51,176 B, sha256 `a987ac7a…`) + full corpus re-read with totals unchanged (72,270 nodes / 2,104 conversations); failed retrievals NONE; gaps = coverage ends 2033-06-03, zero-in-corpus grade stands, cross-seat mirror headers unchanged. Both packet hashes re-verified by sha256sum at backfill time; the identical 4,288 B receipt sizes (1118 sha256 `f31978dc…`, 1123 pre-backfill sha256 `2a11de42…`) are called out in the backfilled section itself.

Note: a 1127 pass landed while this task ran (receipt sha256 `c0f4baf7…`); it predates the job-body update, so it carries no delta section. The next scheduled run's delta will compare against 1127 under the new rule.

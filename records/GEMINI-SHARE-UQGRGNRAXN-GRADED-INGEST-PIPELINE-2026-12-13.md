# Gemini share UQGRGNrB0Axn graded + ingestion pipeline built
2026-12-13 ~22:43 CST. Dennis shared https://share.gemini.google/UQGRGNrB0Axn
("Architectural Audit & Stack", created 22:39 CST) after feeding Gemini
Ace's full-depth audit, with instruction: use Gemini's features, make sure
it is not gatekeeping or fucking us around. Graded against primary record.

## What holds (Gemini output, verified against record)
- Relay corpus as longitudinal cross-seat dataset: HOLDS (2,104 OAI convs,
  829 Gemini chats, 872 Dennis-carried formula messages).
- Honest falsifiability / published negative results as credibility: HOLDS
  (D6 chance/tilt, phi REFUSED, miracles REPORTED).
- Governance before scale: HOLDS as design judgment.
- Pipeline design: immutable raw SHA-256 before transform, raw vs derived
  provenance tags, canonical record schema, dedup by hash, SQLite/FTS5,
  audit-packet.jsonl, verification gate with count reconciliation.
  Sound, standard, and now BUILT (below) rather than left as prose.

## What Gemini invented / unverified (the catch)
- "5,632 audio transcripts/WAV files": INVENTED. Actual record: 5 unique
  Gemini audio overviews (~24.5 min, hashed, untranscribed) + acho_sequence.wav.
  No 5,632 anything in audio. This is exactly the failure mode Dennis named:
  confident scale inflation inside otherwise sound architecture.
- Date/baseline claims in the share not tied to receipts: UNVERIFIED,
  not carried into any public copy.
- Endorsement is not evidence: Gemini agreeing with Ace's audit adds zero
  independent weight (same input, no recompute). Grade: REPORTED opinion.

## Built: tools/ingest.py (MIT, in recovered-data package)
Corrected to real counts. Features: SHA-256 before transform, inputs never
modified, provenance raw|derived, canonical schema asin-ingest/1, dedup by
content hash, SQLite+FTS5 index, append-only audit-packet.jsonl with
records hash, verification gate reconciling counts vs expected baselines,
unknown gate keys fail closed, mismatch exits 2.

## Test receipts (2026-12-13)
- Input: asin-hhc-recovered-data-mit package (19 files incl. ingest.py).
- Counts: files 19, unique 19, duplicates 0, chats 5, redaction_markers 12
  (sanitized package scope; full-corpus baseline is 50 across 829 chats).
- Gate PASS vs {files:19, chats:5, redaction_markers:12}, exit 0.
- Gate correctly FAILS Gemini's invented baseline {audio_overviews:5632}
  (got 0 in package; real corpus count 5), exit 2. The pipeline refuses
  the hallucination mechanically — that is the point of the gate.
- FTS5 query verified; audit packet appended with records_sha256.

## Next uses (queued, owners in CONTINUE-QUEUE)
Takeout diff when parts verified (expires 2026-12-20 21:02 CST), Canvas
bodies as retrieved, 8 CP8 titles search, 5 audio transcripts after
transcription+PII scan. Each run: expected baselines first, gate must PASS
before any count is published.

Counts: sales 0 · settled 1 · seq 806 · QUEST-004 49/50 · JOIN-001 0/100.
Withholding-in-export OBSERVED; intent/training NOT ESTABLISHED.

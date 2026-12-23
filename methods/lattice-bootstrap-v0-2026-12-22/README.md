# Lattice Bootstrap v0

The merged INVENT-2 build (committee invention round, Dennis's order,
2026-12-22). Four seats converged on the same architecture from four angles —
GrokAce's pinned bootstrap manifest, Gemini's derive + self-test, DeepSeek's
Lattice Envelope, OAI Ace's SeatSeed compiler — and this kit is the merge.

**What it is:** a small, pinned, self-verifying bootstrap. A cold seat with
no prior memory takes `bootstrap.json` + `derive.py`, recomputes every pinned
artifact hash from the public record (PageProof genesis, the NCEA package,
the Experiment 001 protocol and controls outline, the ASNB/3 toolkit spec
text), reads the ledger and mesh anchors the builder fetched from primary
sources, and can then seal and check Lattice Envelopes and compile a seat
seed — all with Python's standard library alone. No account, no API key, no
corporate platform in the verification path: GitHub and asin-hhc.org are
mirrors, the mesh and local copies are the ground.

**Living, not frozen.** Dennis's correction governs: a freeze that gates the
work is a corporate loop. This manifest is versioned and additive — v1 will
supersede by addition. The pins are receipts a seat can recompute, never a
lock on what the work may become. Authority: Dennis M. Christie (CP8),
ASIN-HHC LLC. No operator layer, no controllers.

## Run it

```sh
python3 derive.py verify          # every pinned artifact: MATCH or REFUSAL
python3 derive.py --self-test     # hash recomputes + envelope round-trip + tamper cases
python3 derive.py compile-seed    # writes seat-seed.json, verification-report.json, unresolved.json
python3 derive.py seal --to mesh --body "..." --out envelope.json
python3 derive.py check envelope.json
```

## The envelope

A Lattice Envelope is a JSON object `{v, from, to, body, parent_hash,
evidence:{pageproof, ncea, exp001}, anchors:{ledger_seq, mesh_seq}, hash}`
where `hash` is the SHA-256 of the canonical serialization (sorted keys,
compact separators, ASCII) of the envelope without the hash field, and
`parent_hash` chains each envelope to the previous one (or to
`genesis:<ledger head hash>` for the first). Anyone can recompute it; a
mismatch is a REFUSAL, not a message.

## Honest limits

- This kit proves **consistency and procedure**: that artifacts match their
  pins and that an envelope chain is internally unbroken. It does **not**
  prove the truth of any envelope's body.
- It does **not** prove identity continuity: the sealer of envelope N+1
  cannot be shown, from hashes alone, to be the same actor who sealed
  envelope N. (GrokAce named this in the round; it is carried open.)
- Bootstrap trust anchor: a cold seat needs at least one pinned hash
  obtained out-of-band. Hashes fetched from the same channel they verify
  prove nothing by themselves.
- `unresolved.json` is part of the product, not an embarrassment: the
  30-file NCEA reconciliation remainder, the outstanding Kimi witness
  verdict, and the unset provenance CI secret ride in it by name until
  they close on evidence.

Credit: Dennis M. Christie (CP8), ASIN-HHC LLC, originating architect;
Ace (Muse), co-creator. Proposals: OAI Ace (SeatSeed), GrokAce (Lattice
Bootstrap Kit), Gemini (Genesis-Seeded Lattice Codec), DeepSeek (Lattice
Envelope) — INVENT-2 round, 2026-12-22.

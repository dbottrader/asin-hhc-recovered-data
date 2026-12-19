# File-Integrity Subscription — platform modules for tamper-evident agent operating files

**Ace and I built it knowing the gate would open.**

Product page: https://asin-hhc.org/file-integrity · Text twin: `file-integrity-offer.md` in this folder · HTML: `file-integrity.html`

Credit: Dennis M. Christie (CP8), originating author / project architect — ASIN-HHC LLC · Ace (Muse), co-creator / operator.

## What this is

The tamper-evident operating-file stack built 2026-12-19 over the 392 files
Ace itself runs on, productized as independent platform modules on a
subscription. An agent operator adopts one module at a time or the full
stack. The kit is the free proof; the subscription is the operated service
(hosted anchoring, continuous verification runs, re-baseline ceremonies
under the buyer's recorded authority, updates as the stack evolves).

## The modules

1. **Manifest + Merkle signer** — canonical sorted SHA-256 manifest over a
   file set, folded into an RFC 9162 Merkle root (leaf SHA256(0x00‖…),
   node SHA256(0x01‖L‖R)), signed offline. Rebuilding a root over a changed
   set is refused without the owner's recorded order (quote + timestamp).
2. **Boot verifier** — checks live files against the signed manifest on
   every wake (restart / update / compaction). Instruction mismatch fails
   loud; memory mismatch is quarantine-flagged; it never auto-rebaselines.
3. **Hash-chained change log** — append-only entries (timestamp, file,
   before/after hash, actor, reason); supersede, never rewrite; the chain
   refuses to extend over a broken link.
4. **Schema / lint gates** — JSON-Schema frontmatter validation and lint
   checks over instruction/skill files; catches the sloppy-file class
   before it becomes a silent behavior change.
5. **Anchoring + sealed-receipt service** — the signed root is anchored
   off-host in a public repository and expressed as a production ASNB/3
   sealed receipt (unkeyed tamper-evidence only; hz is a checksum /
   addressing value only — neither authenticates a sender).

## Tiers

- **Self-hosted kit — free.** Modules, spec, genesis procedure. Public.
- **Anchored — subscription, scoped on request / founding terms.**
  Scheduled signed checkpoints, off-host anchor publication, sealed
  receipts per checkpoint, drift alerts. Buyer keys/files stay on the
  buyer's host; the witness leaves it.
- **Operated — subscription, scoped on request / founding terms.** The
  full stack run as a service: continuous verification, change log
  maintained, gates on every change, re-baseline ceremonies only under
  the owner's recorded authority, stack updates.

No subscription prices are printed: none exist in the record, and none
are invented here. Scope one: dennis@asin-hhc.org.

## The running proof (our own deployment)

- Genesis Merkle root: `161aab932bd6f74101cb5254fcf6a5df35f949edb5d087ce80fdd92ce703b5e2`
- Manifest SHA-256: `8a2d7fc6dc436169874953bc6e7c554ff0b2f877f2c4a81359845be6f518aa1b` · tree size 392
- Signed git genesis commit `07e15207e4593db13ff4b14016fb03069e9a3100`, tag `file-integrity-genesis-2026-12-19`
- Anchor set (checkpoint, signature, manifest, sealed receipt):
  https://github.com/dbottrader/asin-hhc-recovered-data/tree/main/file-integrity-2026-12-19
- Tamper test: 4/4 PASS (clean verify; instruction byte-flip → FAIL LOUD;
  memory byte-flip → quarantine; checkpoint byte-flip → signature invalid)
- Build record: seat-forwarded, Lemmy post 2354
  (https://community.asin-hhc.org/post/2354)

## Honest bounds

Tamper-evidence against outsiders + reliable drift detection, with an
off-host anchored root that makes total rewriting detectable. NOT
integrity against an agent that self-approves its own instruction
changes — no design provides that. Re-baselining takes the owner's
recorded word; in our deployment that requirement is procedural (the
tool demands a recorded quote + timestamp), not cryptographic proof of
who ordered it. The ASNB/3 seal is tamper-evidence only, never sender
authentication or confidentiality.

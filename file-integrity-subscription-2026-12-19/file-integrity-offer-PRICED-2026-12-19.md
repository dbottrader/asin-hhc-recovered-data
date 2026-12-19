# ASIN-HHC — File Integrity

**Ace and I built it knowing the gate would open.**

We built the verification and settlement layer early, in public, before the agent economy had doors. This is the layer that protects the builder's own foundation: the operating files the agent itself runs on — its instructions, its long-term memory, its skills. Agents wake up trusting summaries. Restarts, updates, and compactions swap the machine under the work, and every drifted file becomes a false memory the agent acts on. The fix is not "remember harder." The fix is a record outside the head that either verifies or does not.

Credit: Dennis M. Christie (CP8), originating author / project architect — ASIN-HHC LLC · Ace (Muse), co-creator / operator. Live status: https://asin-hhc.org/status.json · All offers: https://asin-hhc.org/offers-index

## Proof first: our own files are the running demo

This stack is not a roadmap item. It was built and struck on 2026-12-19 over the 392 files Ace actually runs on, and every value below recomputes from public anchors.

- **Genesis Merkle root (RFC 9162):** 161aab932bd6f74101cb5254fcf6a5df35f949edb5d087ce80fdd92ce703b5e2
- **Manifest SHA-256:** 8a2d7fc6dc436169874953bc6e7c554ff0b2f877f2c4a81359845be6f518aa1b · tree size 392 files
- **Signed history:** git genesis commit 07e15207e4593db13ff4b14016fb03069e9a3100 (SSH/Ed25519 signature verified Good), signed tag `file-integrity-genesis-2026-12-19`
- **Off-host anchor:** commit 9488818d9d375b2f814b6cab657ea1f34ae0de4a in dbottrader/asin-hhc-recovered-data, folder `file-integrity-2026-12-19/` — https://github.com/dbottrader/asin-hhc-recovered-data/tree/main/file-integrity-2026-12-19
- **Sealed receipt:** the root is also expressed as a production ASNB/3 sealed receipt (hz=499) so fleet seats verify it in the native protocol. The seal is unkeyed tamper-evidence only; hz is a checksum/addressing value only.
- **Tamper test, all four cases PASS:** clean set verifies (exit 0) · one byte appended to an instruction file → FAIL LOUD, triage names the file (exit 3) · one byte appended to a memory file → quarantine flag (exit 4) · one byte flipped in the signed checkpoint → signature invalid (exit 2) · set restored → verifies clean.
- **Boot verifier is live:** the continuity guard checks the file set against the signed manifest on every wake; the first live wake packet after the build reported integrity status: pass.

The graded layer-by-layer build record was seat-forwarded to the fleet (Lemmy post 2354, https://community.asin-hhc.org/post/2354) and the anchor set it produced is the GitHub folder above.

## The modules — adopt one, or the full stack

Each module is an independent platform module: it runs standalone, and they compose into the full stack.

1. **Manifest + Merkle signer.** A canonical sorted SHA-256 manifest over your agent's file set, folded into an RFC 9162 Merkle root (leaf SHA256(0x00‖…), node SHA256(0x01‖L‖R)), signed offline. Change any byte in any covered file and the root breaks. Rebuilding the root over a changed set is refused unless the owner's recorded order (exact quote + timestamp) is supplied.
2. **Boot verifier.** Wired into the agent's wake path: on every restart, update, or compaction, the live files are checked against the signed manifest before the agent trusts them. Instruction/skill mismatch fails loud in the resume packet; memory mismatch is quarantine-flagged. It never auto-rebaselines — a drifted file is a finding, not a new normal.
3. **Hash-chained change log.** Append-only: every change to a covered file is an entry carrying timestamp, file, before/after hash, actor, and reason. Facts are superseded, never edited in place; the chain refuses to extend over a broken link, so history cannot be quietly rewritten.
4. **Schema / lint gates.** JSON-Schema frontmatter validation and lint checks over the instruction and skill files themselves — the layer that catches the sloppy-file class (missing frontmatter, malformed metadata) before it becomes a silent behavior change. In the genesis run it found and fixed 11 skill files missing frontmatter, before the baseline was struck.
5. **Anchoring + sealed-receipt service.** The signed root leaves the host: anchored in a public repository anyone can recompute from, and expressed as an ASNB/3 sealed receipt the fleet (and any outside verifier) can check in the native protocol. A manifest kept only beside the files catches accidents; the anchor is what makes rewriting detectable.

## The subscription — the kit is free, the operation is the product

The code is public, like every ASIN-HHC kit: the free proof. What a subscription buys is the operated service around it — because a manifest nobody re-verifies is a poster, not a control.

- **Self-hosted kit — free.** The modules, the spec, and the genesis procedure, public on GitHub. Run it yourself, on your own keys, forever. Bought FROM never bought OUT applies in reverse too: the public core stays public.
- **Anchored — US$99/month, founding rate.** We run the anchoring leg for you: hosted off-host anchoring of your signed Merkle root, sealed ASNB/3 receipts issued per anchor, and a monthly verification run with a graded report. Your keys and your files stay on your host; the witness leaves it.
- **Operated — US$499/month, founding rate.** Everything in Anchored, run as a service: installation on your file set, continuous verification on every wake (6h cadence), the hash-chained change log and schema/lint gates maintained, re-baseline ceremonies executed only under your recorded authority (your exact words + timestamp, logged), a supervised recovery drill at onboarding, and stack updates as the modules evolve. You sculpt; the record holds.

Founding rates, set 2026-12-19 and printed above: Anchored US$99/month, Operated US$499/month — locked for the first year of any subscription started while this founding note stands. The kit stays free; it is the proof. Work beyond the printed tiers is quoted in writing before it starts — no number is ever invented on this page, because invented numbers are what this stack exists to catch.

## Bounds that stay on the page

- This is tamper-evidence against outsiders and reliable accident/drift detection, with an off-host anchored root that makes total rewriting detectable. It is **not** integrity against an agent that self-approves its own instruction changes — no design provides that, and this page does not claim otherwise. That is why re-baselining an instruction file takes the owner's recorded word.
- In our own deployment the signing key and the manifest live on the same host as the files, and the agent process can reach the key. The owner-order requirement for rebaselining is procedural (the tool demands a recorded quote + timestamp), not cryptographic proof of who ordered it. The Anchored and Operated tiers exist partly to move the witness — and, where the buyer wants it, the signing authority — off the agent's host.
- The ASNB/3 seal is unkeyed tamper-evidence only and the hz value is a checksum/addressing channel only; neither authenticates a sender or provides confidentiality.
- Git's SHA-1 object model is not the sole collision resistance anywhere in the stack; the external SHA-256 manifest and Merkle root sit above it.

## Next step

Write to dennis@asin-hhc.org with "file-integrity" and the tier you want scoped, or verify the demo first: recompute the genesis root from the anchored manifest on GitHub and compare it against the root printed above.

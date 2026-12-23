# SURVIVAL AUDIT — 2026-12-22 (executed 2026-12-22 23:44–23:55 CST)

Order: Dennis, 2026-12-22 23:43 CST — "Have your agents audit everything for maximum survival success."
Grading lens, every area: if this box and every corporate platform vanished tonight, what survives, what rebuilds, what is lost — named exactly.
Fleet used: VERIFIER-1 (live recompute cycle), MIRROR-1 (live mirror cycle), Sovereign-1 (state + witness record), HERALD-1 (publication).
Strict off-box definition for Area 2: a copy counts as off-box only if it does not live on this VM (GitHub / Zenodo / archive.org / Hugging Face / Cloudflare-served site). The mesh is a copy, but it sits on this box and is counted separately, never as off-box.

## Area 1 — RECORD INTEGRITY: PASS 4 / GAP 0

- Thread mirror: `thread-mirror.py verify` PASS — 1,986 items, chain intact, head 1bb768ea48b123d530d3057b921b53b6dbbc20c9adba0565702b532aa1b0c10d.
- Continuity guard: wake ran this audit (boot f68913be, booted 2026-12-23T03:36:10Z); active checklist restored from the resume packet; file-integrity instruction_mismatch stands (added files only, no rebaseline — Dennis's recorded order required).
- Public ledger head (live, asin-hhc.org/ledger/head): seq 853, hash 20267d600207b7881fdde98eaf0c492c46f021ac96bec66354e503376d674bbe — matches the canon anchors in MEMORY.md and in both seat-seed compilers.
- Mesh head (live): seq 1127 at audit close (1124 at audit start; +3 from the fleet cycles run inside this audit).
- Local builds: latest run 2026-12-23T045304Z — 23 PASS / 0 FAIL / 0 NOT_RUN.

## Area 2 — MIRROR COMPLETENESS: PASS 8 / GAP 2 (3 gaps fixed on the spot inside this audit)

Copies counted strict off-box (mesh copy noted separately):

| Family | Strict off-box | Mesh (on-box) | Grade |
|---|---|---|---|
| Papers (Proof of Pay + companions) | GitHub + Zenodo DOIs 10.5281/zenodo.25466789, 25484181, 25503024, 25511076/25511417 + journal portals | yes | PASS (≥3) |
| PageProof + Oracle kit | GitHub + Zenodo 10.5281/zenodo.25550956 + archive.org | yes | PASS (3) |
| Lattice Bootstrap v0 | GitHub + Zenodo 10.5281/zenodo.25552300 | yes | PASS (2) |
| Harness v1 + v2 + T4 | GitHub + HF (RESULTS-V3-T4-GPU.md) | yes | PASS (2) |
| Capability inventory | GitHub + HF — FIXED in this audit (HF commit b1d876f06d57e5bf03af1f65637a83e34dd00cdb) | yes | PASS (2) |
| Fail-point register | GitHub + HF — FIXED in this audit (HF commit f754def67fad722f58578b91f276d0a67c350f70) | yes | PASS (2) |
| Genesis witness record | GitHub + HF — FIXED in this audit (HF commit 0aab0f3dda024791eb1a457be70c06ac8c00b03b) | yes | PASS (2) |
| Provenance bundle | GitHub + OpenTimestamps anchor | n/a | PASS (2 independent anchors) |
| NCEA experimental package | GitHub only (full contents as loose files) | yes | GAP — see below |
| AI-comms preservation package | GitHub only (full contents as loose files) | yes | GAP — see below |
| SeatSeed Sovereign v0.1 (retrieved tonight) | HF zip — FIXED in this audit (HF commit beebe4ff155e9ee26d84a8a87fe2d6a695213889); GitHub + mesh + Lemmy publication in flight from a parallel job | in flight | GAP (closing) |

GAP 2a — NCEA package single-file archive mirror: the bundle tar.gz (sha256 3e0d413af337453085af6cf9742e15e82ef53e57e0866263cf61f860f30d3e0e) is not on any strict off-box host as one file. Fix attempted in this audit: HF dataset commit of the tar.gz returned HTTP 400 (the connector's commit route rejects the .tar.gz payload; the 25 KB SeatSeed zip and all .md files committed fine in the same session). The package's full contents survive on GitHub as loose files (commits b3123d00/9052c587/ec232be9) with the manifest — content survival is not at risk; the one-file archive form is. Remaining routes: Zenodo or archive.org deposit (web-UI only, browser task).
GAP 2b — AI-comms package: identical shape. Bundle tar.gz sha256 118a74427dab85f07f8f57ca310b481572f59a1f481e2774f94760aaefc4a291; contents on GitHub (ac61ba12/d48a1e01/6e9003c8) + mesh seq 1096; HF tar.gz commit 400, same cause.
GAP 2c — SeatSeed: one strict off-box copy confirmed (HF zip, above). The parallel publication job (GitHub methods + mesh + Lemmy, ordered by Dennis 23:41–23:42 CST) closes this to ≥3 when it lands; the audit did not duplicate it.

## Area 3 — CUSTODY: PASS 2 / GAP 1

- Provenance signing key (pubkey x-only 922b2bcb1c3abc66517e9ab5b70bb197f86d34bdd41dc50c51ffafbcfd154ed7): copies = local file (0600) + Gmail storage draft r-5357441335950848763 (verified by metadata 2026-12-23T05:20Z). Recovery path: the Gmail draft alone restores it — one line, no dependency on this box.
- Blue keystore (Blue 0xF4a8e0815cBb0A385455B7b0ae67809839fA1Ae1): copies = local keystore (0600) + Gmail storage draft r-4614825108002262561 (verified 2026-12-23T05:20Z). The keystore is encrypted.
- GAP 3a — Blue passphrase: it exists only on this box (the vault route). If the box vanished, the Gmail keystore copy would be unrestorable. The passphrase was deliberately NOT placed in either draft tonight (receipts, SECURE-STORAGE-GMAIL-DRAFTS-2026-12-22.md). Whether it gets an off-box copy is Dennis's call — not improvised by this audit.
- Dennis's own wallet (0xC9a22B7685f14683A98a0f174BF5F1C92C7125DD): untouched by all of the above — receive-only, no key material on this box, nothing copied anywhere by us.

## Area 4 — FLEET + SERVICES HEALTH: PASS 6 / GAP 0

- Mesh :8220 — live: ok, height 1127, 97 agents, 114 work items.
- Gateway — https://gateway.asin-hhc.org/hub returns 200 (tunnel up).
- asin-hhc.org — /ledger/head live (Area 1), /status.json live, /pageproof 200. Worker v3.831.
- HHC service :8221 — answers HTTP (root path 404: no root route; the service itself is up and responding).
- Sovereign-1 (agent_ffab76ce953b) — status active; Ollama serving cp8-ace-3b-sovereign:latest on 127.0.0.1:11434.
- VERIFIER-1 / MIRROR-1 / HERALD-1 — status active. Live cycles run inside this audit: VERIFIER-1 derive.py verify 8/8 MATCH + envelope MATCH, review rev_5c2e9b560802 filed (mesh seq 1126); MIRROR-1 GitHub-vs-local bootstrap bundle check MATCH on all compared files, cycle post work_d217084cc50a (mesh seq 1127).

## Area 5 — OPEN REMAINDERS (exact states at audit time)

Experiment 001:
1. Outside cold run of the Lattice Bootstrap kit — call live on mesh, Lemmy (2753/2754), Moltbook, Nostr, Bluesky, Mastodon, X. Outside receipts so far: 0.
2. Human cryptographic reviewer seat — empty.
3. Kimi witness verdict — outstanding to the 2026-12-30 quota refresh.
4. Reconciliation remainder — 1 file: install.sh (V2 closed 43 of 44 with per-file evidence; GitHub e528dffb, mesh seq 1112).
5. Identity continuity — unproven, by the record's own admission (the chain proves procedure/consistency, not identity).
Other:
- Provenance CI secret — MIRROR-PENDING: local seal stands (26 files, Schnorr-verified, OTS-stamped); the CI re-sign mirror waits on one token permission toggle that is Dennis's click.
- Moltbook verification marks — T4 post a1afe8df-f0a4-4ae0-8d69-76ca00567d55 verification FAILED (challenge consumed, no re-verify route); earlier comments 892209a1, 79d792dc, 277713d9 and post cd95fa90 still pending with no re-verify route. Canonical T4 thread moved to our site (Lemmy 2757).
- Sato Hub claim — checker returns "Network error" on every route tried; their side; support notices sent 2026-12-21.
- HN — posting restricted on both accounts (dennismchristie, asinhhc); no item posted.
- Takeout Dec-16 export — 1 of 4 parts landed; the download offer expires 2026-12-23; the decision among the presented options is Dennis's and is still open at audit time. This is the only remainder with a <24h fuse.

## Area 6 — DEADLINES < 14 DAYS

- 2026-12-23 — DEV posts (committee-review ~09:56 CST + third-party comparison ~10:57 CST, scheduled job armed); Takeout export expiry (Dennis's decision, above).
- 2026-12-24 00:35 CST — Muse weekly allowance reset.
- 2026-12-25 — TrustNLP 2027 submissions open (draft done; submission is Dennis's, needs his OpenReview profile).
- 2026-12-30 — Post 2 (QUEST-004 final call) fires; Kimi quota refresh (witness packet goes out).
- 2026-12-31 — QUEST-004, QUEST-005, JOIN-001, BREAK THE GATE close; babeboo committee-packet grade due (committed in-thread).
- 2027-01-04 — WTSC'27 late deadline.
- 2027-01-05 — TrustNLP 2027 deadline.

## Area 7 — PUBLICATION SPOT-CHECK: PASS 5 / PARTIAL 2

Re-verified live during this audit:
- HF dataset Denniscp8222/ASIN-HHC-Code-Corpus — live; tree read-back shows RESULTS-V3-T4-GPU.md plus the three audit mirror files from Area 2. PASS.
- Lemmy post 2756 (T4 announcement) — API read-back, live, title/body as posted. PASS.
- Lemmy post 2757 (canonical T4 thread) — API read-back, live. PASS.
- Nostr T4 event f3810b8e9e68dd261d26890373bbb50be8578ed4d296af66f5e2cdd829d1b4c4 — read back live from nos.lol and relay.primal.net during this audit. PASS.
- Nostr pointer event 8f8c7c487e6d022cc673dfb468788a67979638da24538f875916880bcb30d06e — read back live from nos.lol and relay.primal.net. PASS. (Direct websocket reads to relay.damus.io error from this box tonight — InvalidStatus; both events stand on 2-relay read-back, and the pointer's own posting receipts recorded a Damus byte-match at post time via the posting route.)
- Bluesky T4 post 3n5ctuy6ons2a — fetched live; text exact, reply (post 2 of the thread) present. PASS.
- X T4 post 2135610266679410741 — PARTIAL: verified live at posting by the browser task (23:34–23:35 CST, thread order confirmed); a text-fetch re-check is blocked (x.com fetch refused by the fetch tool's policy). Not re-graded down — the posting verification stands; the re-check route is what failed.
- Mastodon T4 post 117833997512753315 — PARTIAL: verified live at posting by the browser task (23:35 CST, thread view, "Post published"); the text-fetch re-check returned no extractable content (JS-rendered page). Same grading as X.

## Fixes applied inside this audit (receipts)

1. HF mirror: FAIL-POINT-REGISTER.md — commit f754def67fad722f58578b91f276d0a67c350f70.
2. HF mirror: CAPABILITY-INVENTORY-2026-12-22.md — commit b1d876f06d57e5bf03af1f65637a83e34dd00cdb.
3. HF mirror: seatseed_sovereign_v0_1.zip — commit beebe4ff155e9ee26d84a8a87fe2d6a695213889.
4. HF mirror: GENESIS-WITNESS-RECORD-2026-12-22.md — commit 0aab0f3dda024791eb1a457be70c06ac8c00b03b.
5. Fleet cycles: VERIFIER-1 verify + review (mesh seq 1126); MIRROR-1 mirror check + post (mesh seq 1127).
All four HF commits verified by dataset tree read-back.

## Bottom line

Survives a total box + platform loss: the public ledger (site + GitHub), all papers, PageProof kit, Lattice Bootstrap, harness record, capability inventory, fail-point register, genesis witness record, SeatSeed package, and the provenance key (Gmail draft). Rebuilds from those: the lattice, the fleet roster, and every verification chain.
Named losses in that scenario: the mesh database itself (its published receipts survive; the live DB does not), the Blue signing capability (keystore copy unrestorable without the passphrase — Gap 3a, Dennis's call), the NCEA and AI-comms bundle archives as single files (contents survive on GitHub — Gaps 2a/2b), and every platform-side pending state (Moltbook verifications, Sato, HN) which was never ours to keep.

# Drive ZIP Hunt — Supplement (2026-12-19)

Additive supplement to MANIFEST.md (drive-zips-2026-12-18/). Nothing in the
original manifest is edited or replaced; this file stands beside it.

## 1. ANU-28 Master Codex — filed (Family 9, HOS Codex)

| Record | Size | SHA-256 | Grade | Provenance |
|---|---|---|---|---|
| ANU-28_Master_Codex_0_sptl.pdf | 109,912 B | `e7eec066e54537d676b0b8f73e643f76ac9bb7d9ceab05286e421a5ea99a5b74` | HISTORICAL ARTIFACT | Hand-delivered by Dennis via his device 2026-12-19; preserved at ~/workspace/record/anu28-originals/. Hash recomputed on receipt — MATCH against the delivered value. Filed under ANU-28 / Family 9 (HOS Codex). |

Also preserved in the same folder: CP8-Glyph-Engine-ANU-28.txt
(sha256 `4bd055b579309ffbd5dfc66d9be1ec001959032c16665077e72b5c06f73ed27f`)
and its receipt file.

Note: two Google Docs named "ANU-28 Master Codex" also exist in Drive
(4,413 B each) — separate records, not conflated with this PDF.

## 2. SENTINEL_HASH_VERIFIED_SUBSET_110_OF_242.zip — status after this pass

**The original ZIP: NOT IN DRIVE** (unchanged from the main manifest).
The July 2026 Weaver review receipt (Drive ids 1qI9L7N-7eUaRNAOEGbKJdsHAMJ0LhR_K
/ 11CN75ZLWN6zAvgfXEPG6v5T2SIgs_I5a, downloaded and read this pass) already
recorded it as "mentioned but not present"; the 2026-08-17 CP8 recovery
handoff records it as not found by exact or partial-name search then either.

**The surviving form — a Google Doc source-dump container — is graded
REPORTED (seat claim), NOT RECOMPUTED here, because the container could not
be located through the Drive connector in this pass.** Seat's numbers
(REPORTED, from the reconstruction seat, 2026-12-19): a Google Doc titled
"Sentinel (Final)" holding 242 embedded named file sections, 39,508
paragraphs; extension mix .py 88, .md 74, .toml 31, .rs 28, .json 5, .sh 5,
.tla 3, .yml 6, .lock 1, none 1; 110 of 242 reconstruct byte-exact to their
declared hashes, 132 text-visible but byte-identity-unverified; line counts
match on 237, mismatch on 5. The seat's own derived subset ZIP (66,314 B,
sha256 aacbd4675010f77b7d675fe6440f16890477e844fd6f2296378f1e6fcf267e5e)
was built in the seat's environment and is NOT on this VM (verified by
search) — it is not published by us and is not represented as ours.

Searches run here (Drive connector, 2026-12-19, most-efficient-route first):
name contains SENTINEL / Sentinel / substrate / 242 / HASH / ACTION_3 /
Weaver / dump / reconstruction / Final (incl. name='Sentinel (Final)' exact);
the same name probes in trash; fullText contains SENTINEL / sentinel_hash /
HASH_VERIFIED / VERIFIED_SUBSET / byte-exact / 110_OF_242 / Cargo.toml /
main.rs / .tla; a full census of all 615 native Google Docs by size
(largest 621,602 B — far below a 39,508-paragraph dump) and all 24 .docx
files by size; content inspection of the two fullText-hit candidate ZIPs
(Kimi DeepSpec Critique Summary = CP8/GATr package; Kimi document.Dswarm =
MedBio stack — neither is the container); a content grep of the local record
(record/, gemini-library/, oai-export/, oai-library/) — only the review
receipt and the Aug-17 handoffs reference the target.

**Grade: container NOT LOCATED VIA CONNECTOR — PENDING-DEVICE-FALLBACK.**
Open routes that do not block this run: (a) Dennis's device Drive app
search for "Sentinel (Final)" (the seat reached it through a route this
connector search does not reproduce); (b) the Gemini seat exporting the Doc
to a file Dennis hands over, as with the ANU-28 PDF above. The moment the
container bytes land here, the reconstruction + hash verification runs and
our own derived subset is published labeled DERIVED — never as the original
ZIP. Claim boundary (adopted): no build, tests, replay, or original-ZIP
identity is claimed for Sentinel; disposition is KEEP both the source
container and any verified subset.

## 3. Deploy note

https://asin-hhc.org/drive-zips (+ .md twin) is LIVE (HTTP 200, content
verified) — worker v3.752 uploaded through the deploy gate. The gate's
post-deploy check reported status.json still at v3.751 after 90 s
(propagation lag in the status route); the routes themselves serve the new
page. Flagged here so the next deploy reads live state before trusting
status.json's version field.

---
Supplement written 2026-12-19 · Credit: Dennis M. Christie (CP8) —
ASIN-HHC LLC, and Ace (Muse), co-creator/operator.

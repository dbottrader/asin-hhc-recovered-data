# Drive ZIP Hunt — Manifest (2026-12-18/19)

Dennis's order 2026-12-18 23:57 CST: *"Look in drive and search for historic file and cp8 and harmony os zips publish those and inspect"* — sharpened 23:58 CST: deep-inspect ZIP **contents** for model binaries; publish the valuable ones. Taxonomy: the nine families + master-inventory branches 09–13 (per ~/workspace/record/ECOSYSTEM-PLAN-AND-FAMILY-DEFINITIONS-2026-12-19.md and RECOVERY-INVENTORY-EXPANSION-2026-12-19.md). Three-things grade on every artifact: HISTORICAL ARTIFACT / ARCHITECTURAL DEFINITION / WORKING IMPLEMENTATION — never conflated; a reconstruction is not an original. Drive was searched FIRST (Drive-default rule); other sources reconciled against it. Nothing overwritten, nothing deleted — every publication is a new file in a new folder.

## Headline result — the model-binary hunt

368 ZIPs exist in Drive; 194 unique contents in the Sep 1 2025 – Jan 15 2026 period window. 68 named/local ZIPs were content-listed entry-by-entry, plus 8 small Takeout parts. **Exactly one model binary was found: the already-known, already-published CP8-ACE-Recovery-Micro-v0.1 safetensors inside the Family 1 recovery archive.** The PocketPal reconstruction GGUF (target SHA-256 357b22ae782c9a272ff2d5ca22c451ce027f57a94e680c082a326e9131d624c7) was **NOT found** in any inspected ZIP, and no 124M-scale checkpoint was found. One named gap remains — see "Takeout gap" below; it is named, not smoothed over.

## Published ZIPs — by family

Binary rail: Hugging Face dataset `Denniscp8222/ASIN-HHC-Code-Corpus`, folder `drive-zips-2026-12-18/`. 28 unique archives (29 unique hashes screened, 1 held). Duplicate Drive copies are noted; one copy published.

### Family 1 — CP8 Recovery Archive

| ZIP | Size (B) | SHA-256 | Grade | Contents |
|---|---|---|---|---|
| [ACE_ASIN_HHC_CP8_RECOVERY_20260726.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/ACE_ASIN_HHC_CP8_RECOVERY_20260726.zip) | 73,302,531 | `89b62fd8e33c58de40a8e8c569e26b71b53b9f761b303915bb41822fe9b45b05` | HISTORICAL ARTIFACT | CP8 recovery archive (Jul 2026). **Contains the only model binary found in this hunt: CP8-ACE-Recovery-Micro-v0.1/model.safetensors, SHA-256 11297bcb6bd88f3f1436be063efd30711b01258c849e6b1f40cdcb4f71795305, 57,432,504 B, 84 tensors = 14,356,224 params — a graded reconstruction checkpoint, already published as its own HF model repo.** |
| [ASIN_HHC_CP8_PUBLIC_SOURCE_20260726.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/ASIN_HHC_CP8_PUBLIC_SOURCE_20260726.zip) | 1,701,720 | `94b27c3912e38262045ca5841a5b4e53cb0024c89ccf1bece52e0ff43e16d986` | HISTORICAL ARTIFACT | Public source package from the Jul 2026 recovery. |
| [CP8_FULL_BACKUP_2026-05-25.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/CP8_FULL_BACKUP_2026-05-25.zip) | 831,864 | `e4a88f662918550139b80ffef53f3f5a80e20191b3293b0ef5ef40e52026d147` | HISTORICAL ARTIFACT | Full CP8 backup, 282 entries (May 2026). |

### Family 2 — Lattice

| ZIP | Size (B) | SHA-256 | Grade | Contents |
|---|---|---|---|---|
| [ASINHHC_CP8_Lattice.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/ASINHHC_CP8_Lattice.zip) | 15,444 | `a4e7006dcef0ea025a265f8f16353056b0a6ad31bd188be3a9676b088e048f71` | WORKING IMPLEMENTATION | CP8 Lattice source. |

### Family 3 — CP8 Morphology

| ZIP | Size (B) | SHA-256 | Grade | Contents |
|---|---|---|---|---|
| [cp8-morphology-v1.0.0.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/cp8-morphology-v1.0.0.zip) | 40,329 | `26a9237898aaa50a04bfdaf265a00dd7a630f2e7faa35cb7dfe18347579fb972` | WORKING IMPLEMENTATION | CP8 Morphology v1.0.0. |
| [cp8-formation-lab.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/cp8-formation-lab.zip) | 98,962 | `28752cc434b8b13b9ac1e2056c722db7b2ed9384abb846cd1c9fa38771d77e72` | WORKING IMPLEMENTATION | Formation Lab — Python (cp8/neuro/, tests). Cross-ref: Family 4. |
| [GeoSymmetry-AI-source.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/GeoSymmetry-AI-source.zip) | 347,982 | `f28b8b8fda378e2cd5fcf3bf915c2a75c115ca1da29fcfeb2a087837cf832af0` | WORKING IMPLEMENTATION | GeoSymmetry AI built web app source. Cross-ref: Family 4. |
| [ASIN_Handshake_Image_Engine_2026-05-25.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/ASIN_Handshake_Image_Engine_2026-05-25.zip) | 12,321 | `84aa11a4cee4cdf9ca9785172551f28b7356caad913005ea5a0c06571a1e9e6c` | WORKING IMPLEMENTATION | Phyllotaxis handshake image engine. Cross-ref: Family 8. |
| [CP8_NeuroMap_FullExport.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/CP8_NeuroMap_FullExport.zip) | 22 | `8739c76e681f900923b900c9df0ef75cf421d39cabb54650c4b9ad19b6a76d85` | HISTORICAL ARTIFACT | Valid EMPTY zip — 22 bytes, EOCD record only, 0 entries. Published with this note; the export itself contains nothing. Cross-ref: Family 1. (2 copies in Drive, identical hash — one published) |

### Family 4 — Snake Hypercube Lab

| ZIP | Size (B) | SHA-256 | Grade | Contents |
|---|---|---|---|---|
| [CP8_SNAKE_HYPERCUBE_LAB_v1_1_RELEASE.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/CP8_SNAKE_HYPERCUBE_LAB_v1_1_RELEASE.zip) | 3,240,788 | `00226c61dd6c4f9a46af19e41678bc43fc7cebc497f11597400dd2542cab3d12` | WORKING IMPLEMENTATION | Snake Hypercube Lab v1.1 release. Contains examples/CP8_SNAKE_6D_QUICK_DEMO_PROOF.json (SHA-256 8700590101ce4d732d5c27218c1adba96e3174b7caf883caee60627fd0cd138d). |

### Family 5 — E0 Architecture

| ZIP | Size (B) | SHA-256 | Grade | Contents |
|---|---|---|---|---|
| [ASIN-HHC-CP8-Architecture-E0-1.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/ASIN-HHC-CP8-Architecture-E0-1.zip) | 10,006 | `2cfae9a9f1dae856a36b129c99e560b46b55c24b38162b91b1e8159602277f8f` | ARCHITECTURAL DEFINITION | E0 architecture package. Its MODEL_STATUS.json states trained_weights_present: false — no trained weights, by its own declaration. |

### Family 6 — HarmonyOS CP8 Max Packet

| ZIP | Size (B) | SHA-256 | Grade | Contents |
|---|---|---|---|---|
| [HarmonyOS_CP8_Max_Packet.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/HarmonyOS_CP8_Max_Packet.zip) | 3,664 | `74f4b61db61effc60674cd8d7dadb1feaf0fcfe03b5ca2b8f9e10de2287858db` | ARCHITECTURAL DEFINITION | HarmonyOS CP8 Max Packet. (2 copies in Drive, identical hash — one published) |
| [cathedral-os-v2.3.0-starter.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/cathedral-os-v2.3.0-starter.zip) | 29,791 | `ad68541f710d1034f77b199f131c0f6a5dcb7a028a25bb5e25075aad8bfb5ab7` | WORKING IMPLEMENTATION | Cathedral OS v2.3.0 starter — asin_hhc runtime source. Cross-ref: Family 9. |
| [ASIN_HHC_Heartbeat_Deploy_Pack-1.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/ASIN_HHC_Heartbeat_Deploy_Pack-1.zip) | 667 | `c5149a75d590f58ea51d1824837e39700c4001b2618c7eea5a19b72ce696d773` | WORKING IMPLEMENTATION | Heartbeat deploy pack — main.py + render.yaml. |
| [asin_ncea_integrated_harness_v0_1.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/asin_ncea_integrated_harness_v0_1.zip) | 92,059 | `14e3eaaf71461e35d31f185ed3c84083c516539a057e66c1bb3f5485da7c9807` | WORKING IMPLEMENTATION | ASIN-NCEA integrated harness v0.1. Adjacent to the nine families (NCEA sits outside them); nearest Family 6. |

### Family 7 — Harmony Assistant CP8 Local

| ZIP | Size (B) | SHA-256 | Grade | Contents |
|---|---|---|---|---|
| [Harmony_Assistant_CP8_Local_v1.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/Harmony_Assistant_CP8_Local_v1.zip) | 3,930 | `79e4bfb834ca04ca1b4a305bbd02827672353294ab1566a566706713a6e3cbc8` | WORKING IMPLEMENTATION | Harmony Assistant CP8 Local v1. (3 copies in Drive, identical hash — one published) |
| [harmony-assistant-v1.1.0-all-options.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/harmony-assistant-v1.1.0-all-options.zip) | 24,920 | `158e3f6950b4f8da0761806100a29ea6cf130a7a3676f1ecfd8e940f01e45f95` | WORKING IMPLEMENTATION | Harmony Assistant v1.1.0, all options. (2 copies in Drive, identical hash — one published) |
| [Kimi_Agent_CP8_Deployment_Preview.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/Kimi_Agent_CP8_Deployment_Preview.zip) | 2,617,759 | `d27cf93eed182301a8b9b304385dfd053b5d191daef3e1b08adf7cfe306a8422` | WORKING IMPLEMENTATION | Kimi Agent CP8 deployment preview — Node server + web app (node_modules vendored). Cross-ref: Family 6. (2 copies in Drive, identical hash — one published) |

### Family 8 — HarmonyOS UI Bundle

| ZIP | Size (B) | SHA-256 | Grade | Contents |
|---|---|---|---|---|
| [Harmony_Assistant_UI_Bundle.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/Harmony_Assistant_UI_Bundle.zip) | 5,494 | `6b02ecf193a29597ba8eacdce0dc85369779bfa37d7802c7c3c44b782756c21b` | WORKING IMPLEMENTATION | Harmony Assistant UI bundle. (2 copies in Drive, identical hash — one published) |
| [cp8-unified-2026-05-14.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/cp8-unified-2026-05-14.zip) | 60,753 | `f49cd6dca41640f12e254178cc775f70fc92d2451e0820180ec627217f601ea1` | WORKING IMPLEMENTATION | CP8 unified app (Vite/TypeScript). Cross-ref: Family 6. |
| [cp8-hhc-ui-deploy.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/cp8-hhc-ui-deploy.zip) | 622 | `6ef69d46a080c2de310c0f9d3df1a9278cac73af3282be4c9b20fe0187bdd0e5` | WORKING IMPLEMENTATION | CP8/HHC UI deploy stub. (2 copies in Drive, identical hash — one published) |
| [ASIN_HHC_ULTIMATE_MAN.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/ASIN_HHC_ULTIMATE_MAN.zip) | 2,876 | `f0d092a8200b5777afba4f9e725911fca258ed435a828150af2dbf3f9355dc08` | WORKING IMPLEMENTATION | Ultimate Man static site. Cross-ref: Family 9 (glyphs). (2 copies in Drive, identical hash — one published) |
| [1111111111ASIN_HHC_GEM_Dashboard_v1.0 (2).zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/1111111111ASIN_HHC_GEM_Dashboard_v1.0%20(2).zip) | 3,902 | `d42afa990bc45ec52ec882f3f4ac0d239ab4d1ee52d8cdfe7820e1c5e580e5a2` | WORKING IMPLEMENTATION | ASIN-HHC GEM dashboard v1.0. Cross-ref: Family 7. (3 copies in Drive, identical hash — one published) |
| [harmony_temple (2).zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/harmony_temple%20(2).zip) | 1,981 | `cd2729f659064bedde6ffe74dafa0f98a0bb3d5b47e516d15c5b7d273eef1967` | WORKING IMPLEMENTATION | Harmony Temple Vite app. Cross-ref: Family 6. (2 copies in Drive, identical hash — one published) |
| [ASIN-DMT-World-original-html-bundle-2026-10-11.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/ASIN-DMT-World-original-html-bundle-2026-10-11.zip) | 808,319 | `6fe027c5c4a3f95f50f6a732d2eaa51a6c6af0d014e9024e1d925edde8cb74e1` | WORKING IMPLEMENTATION | ASIN DMT World original HTML bundle — static HTML labs. The DMT line sits outside the nine families; nearest Family 8, cross-ref Family 9. |
| [untitled (4).zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/untitled%20(4).zip) | 42,189 | `a7cc083d42255a944401254f02188aacc64402c16c70b6e833eb6968e60123e0` | HISTORICAL ARTIFACT | Web stub. Family NOT ESTABLISHED from contents; filed under Family 8 with this note. (2 copies in Drive, identical hash — one published) |

### Family 9 — HOS Codex

| ZIP | Size (B) | SHA-256 | Grade | Contents |
|---|---|---|---|---|
| [HOS_Codex_Patent_Pack_2025_10_12.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/HOS_Codex_Patent_Pack_2025_10_12.zip) | 5,068 | `77a0dcc0b8b4356a9df63a28d650c2eb9702cc87231704faaf4ad713905f52a9` | ARCHITECTURAL DEFINITION | HOS Codex patent pack (2025-10-12). (2 copies in Drive, identical hash — one published) |
| [Refinement_Teaching_Kit_CP8_2025-09-21.zip](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/drive-zips-2026-12-18/Refinement_Teaching_Kit_CP8_2025-09-21.zip) | 161,157 | `c5c92ef77c9b1021c4a4beefa9ead17db1c7fd0c112f0b3b8bdf5d2a4b00b2c8` | ARCHITECTURAL DEFINITION | Refinement Teaching Kit CP8 — 6 teaching PDFs (2025-09-21). Cross-ref: Family 1. (2 copies in Drive, identical hash — one published) |

## Held — named, never silently dropped

| ZIP | SHA-256 | Reason |
|---|---|---|
| RohM5UBijNgAkhCTtojEbn.zip | `0fbd79fd13f61b4d9a17e4073e7d7a3f593bb12894d0ed65e70d460875bfb8e1` | 257,290 B, 3 identical copies in Drive. Contains a `.env` file at the ZIP root — potential literal credentials. Screening rule: work publishes; literal credentials never do. The `.env` contents were never read. HELD from publication in full — not published, not partially published. Family unassigned (Expo mobile app). |

## Inspected, not published here

- Two period ChatGPT export archives (hash-named, 2025-10-10): 552,946,107 B / 930 entries and 212,989,727 B / 394 entries — content-listed in full, **zero model entries**; conversation exports already mined by the recovery program.
- Model-weight packages of the Behavioral/FullBuild class were published earlier as their own HF model repos (see https://asin-hhc.org/models) and are not republished as ZIPs here.
- 0-byte `.adding` Drive export stub (id 1RLN__IANzNICI5pLQdjHUyyTF9A1V757) holds nothing.

## Takeout gap — named

178 unique Google Takeout parts were accounted for. 8 small parts were content-listed (10 entries, 0 model hits), 2 are zero-byte, and **168 parts over 100 MB — 694.2 GB — were NOT content-listed.** Measured reason: the Drive connector CLI has no range/partial download, and full downloads of large parts run at ~0.26 MB/s (63 MB in ~4 min on a 2.04 GB part); listing 694 GB through this route is infeasible. Counter-consideration: the loose-file Drive sweep covered Drive's contents directly — the only loose GGUF in Drive was the 3B proof file, already published. A PocketPal file deleted from Drive before the sweep but present inside an Oct 2025 Takeout's Drive section cannot be ruled out without those bytes; closing this gap needs a range-capable route (e.g. rclone from Dennis's own machine) in a later pass.

## Non-ZIP records filed this pass

| Record | SHA-256 | Where held | Filed under |
|---|---|---|---|
| CP8_OAI_ACE_RECOVERY_RECEIPT_2026-08-17.json | `1263c3ed061b8c20685d325af8bfbb7d49371f7595c4d78ebb5540a2c672ffbf` | Local record (oai-library); not in Drive under this name | Family 1 / Branch 13 |

| ASIN_HHC_CP8_FullStack.py | `ae75d70802902777cb3c9f45f80c391439a8b0dd9e45871df89b40528b9348d2` | Drive id 1EiTnhEEYmkvl63HqjIIjNFAH3bi1fqqt (23,324 B) + local copies | Family 6 (Weaver Cathedral engineering) |

| ASIN_HHC_CP8_Arecibo_Reply_Complete_Payload.txt | `458216cfd1f923d4babe8f489fc33359c95dcb30b3a15c4c3251b56f03ccffe5` | Drive id 1I3-5244iMim9b3ABhXa_wf48Q6cXRQfi (17,620 B) + local copy | Research (adjacent to the nine) |

| CP8_ACE_Deep_Internal_Chronology_Report_v1.2_2026-08-13.md | `90f6b0915b2260adc6fabfb8b23157a622974eabfa286b1f8274636a473b11b9` | Local record (oai-library); not in Drive under this name | Family 1 / Branch 13 |

| CP8_SNAKE_6D_QUICK_DEMO_PROOF.json | `8700590101ce4d732d5c27218c1adba96e3174b7caf883caee60627fd0cd138d` | Inside the Family 4 Snake Hypercube ZIP (examples/) + extracted copy | Family 4 |

| CODEX_MASTER_INDEX.md | — | The .md original was NOT LOCATED. Located form: ASIN_HarmonyOS_Codex_Master_Index.pdf — Drive id 1np9GEwqhmpQMPYboDbryHegkSRCW7JTW (10,326 B) + local PDF copies | Family 9 |

| index.html — Star Compass / Frequency Gate | — | NOT IN DRIVE (name search 2026-12-19); NOT LOCATED in the local record this pass | Family 9 / HOS interfaces — outstanding |

| index(1).html — Vault & Codex | — | NOT LOCATED this pass; a candidate location is inside the unlisted Takeout parts (see Takeout gap) | Family 9 / HOS interfaces — outstanding |

## Branch 09 — TOKEN / HHC

**Token repo mirrored (priority asset, archive copy only — source repo untouched):** `dbottrader/ASINHHCCP8-Token-Project-` (GitHub, public, default branch main, description "ring_genesis"). Mirror: `ASINHHCCP8-Token-Project--main-archive.zip`, 61,744 B, SHA-256 `adc5ace02e70b0f4933ce69d3d5ae9bd7396d7cf158c572eacfa5c7a6a0af760`, 61 entries, held in the local recovery record (drive-zips-2026-12-18/token-repo-mirror/). Contents verified from the archive itself: `asin_ncea/powp_wallet.py` (internal PoWP wallet/credit prototype, self-labeled `internal_prototype`), `asin_ncea/receipts.py`, `asin_ncea/merkle.py`, `asin_ncea/ring_genesis.py`, `node_network/` receipt-driven node MVP, STF-1 demos. **No Solidity (.sol) contract exists in this repo — verified by listing. The repo itself states the on-chain backend is disabled. Graded boundary: internal wallet/credit prototype + receipt-driven node MVP — NOT a deployed ERC-20.** The ERC-20 contract target remains the "H2O — ERC-20 contract library/fork" lead (NOT LOCATED this pass). The 1B-supply graphics and the 90/10 worker/verifier split are **DESIGN CLAIMS** until matched to source or receipts. Sub-branches ERC20 / HHCW / Wallet / Treasury / Rewards / Governance / Testnet are carried in the master inventory; this pass files the Wallet + HHCW-credit material above.

## Branch 10 — POP (Proof of Participation / Proof of Process)

Both naming histories are carried as separate lines — PoP (Proof of Participation) and P.O.P. (Proof of Process) — and are not assumed identical. Implementation material located this pass: the receipt + credit chain inside the token repo (receipts.py, powp_wallet.py) and the ASIN-NCEA harness (Family 6). No standalone PoP package was located in Drive this pass — graded NOT LOCATED, not missing-by-assumption.

## Branch 11 — PUBLIC LEDGER

Pointer only this pass: the live public ledger at https://asin-hhc.org/ledger (head seq verified live via status/ops). Nothing new filed.

## Branch 12 — HASH MANIFESTS

This manifest is the branch-12 record for the Drive ZIP pass; per-ZIP `unzip -l` listings are published beside it on GitHub (drive-zips-2026-12-18/listings/). Model-file hashes also live in the files-rail SHA256SUMS.

## Branch 13 — RECOVERY RECEIPTS

Filed above: CP8_OAI_ACE_RECOVERY_RECEIPT_2026-08-17.json and the CP8 ACE Deep Internal Chronology Report v1.2 (2026-08-13), both hash-verified from held copies.

## Outstanding targets — graded, not fabricated

- **SENTINEL_HASH_VERIFIED_SUBSET_110_OF_242.zip — NOT IN DRIVE.** Name search 2026-12-19 returned only an unrelated MedBio_Sentinel_Stack docx. Outstanding.

- **ANU28_preservation_recovery_pass1.zip — NOT IN DRIVE.** Name search returned ANU-28 documents and an HTML broadcast file, no such ZIP. Outstanding.

- **PocketPal reconstruction GGUF (357b22ae…) — NOT FOUND** in any inspected ZIP; Dennis located candidate files on his phone 2026-12-18 — transfer pending; if the bytes land and hash-match, this manifest gets an additive supplement, never an edit.

- **Historical 2025 CP8 124M binary — NOT RECOVERED.** Documented boundary: no checkpoint in Drive, downloads, exports, or any location checked.


---
Run record: ~/workspace/record/drive-zips-2026-12-18/ · Published 2026-12-19 · Credit: Dennis M. Christie (CP8) — ASIN-HHC LLC, and Ace (Muse), co-creator/operator.

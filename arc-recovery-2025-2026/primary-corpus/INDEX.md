# Primary-Corpus Chase — HOS ARC Line (2026-12-18)

**Pass:** Primary-corpus chase, 2026-12-18 ~16:55–17:15 CST. A relayed
audit (CP8 Cross-Examination Packet v1.1 anchors) named four Drive IDs
as the primary ChatGPT material behind the HOS ARC line. Each ID was
checked against the completed Drive sweep, secured locally, and
content-searched for the HOS ARC primary material: "ARC Night",
"HOS ARC", "ARC Recovery Codex", "Rosetta", "FolkMotif".

## ID status

| # | File (Drive name) | Drive ID | Sweep status | Secured |
|---|---|---|---|---|
| 1 | chat.html | `14HkWj9UVE1aq4cCupFURapYLRMiu9Knq` | **Absent** — not in the sweep inventory, classified set, or the 101-file follow-up pull (both follow-up pulls complete, 101/101). The sweep's term-based harvest never surfaced it: its parent is a shared-folder root (`0ALeAtWxBYo-KUk9PVA`), outside the "My Drive" tree the sweep paged. | Pulled directly by ID via the Drive connector (files get, alt=media), 2026-12-18. **128,656,468 B — byte-exact vs Drive's listed size.** Drive modified 2025-10-18T07:54:26Z. Local: `primary-corpus/14HkWj9UVE1aq4cCupFURapYLRMiu9Knq__chat.html` |
| 2 | chat.html | `18CaTUWSNxdpDFH4tv5XDsXoJUGeKJqi_` | **Absent** — same as #1, same shared-folder parent. Not in flight in any pull; pulled directly by ID. | **128,818,401 B — byte-exact vs Drive's listed size.** Drive modified 2025-10-18T07:54:22Z. Local: `primary-corpus/18CaTUWSNxdpDFH4tv5XDsXoJUGeKJqi___chat.html` |
| 3 | MASTER_AI_CORPUS.txt | `1SJ4POnuR8ZcebtZshIw0vUoEwVP7_6RI` | **Held** — sweep inventory line 894, downloaded in the first sweep pass. | On disk: `drive-sweep-2026-12-18/files/1SJ4POnuR8ZcebtZshIw0vUoEwVP7_6RI__MASTER_AI_CORPUS.txt`, 42,894,241 B. Stream-searched (never loaded whole). |
| 4 | AI_Data_Ingest_Report_2026-05-21.md | `1ozVjuewRzJ412zr-TED_Qt-W38mp9cyq` | **Held** — sweep inventory line 841, downloaded. | On disk, 5,314 B. Zero ARC-term hits — it is the **provenance document** for the whole set (see below), not a content source. |

No ID was "inbound via follow-up pull" — both pulls had already
completed before this chase began, and neither chat.html ID was in them.

## What the ingest report establishes (provenance)

`AI_Data_Ingest_Report_2026-05-21.md` (Drive ID `1ozVjuew…`, generated
2026-05-21, account dennismchristie222@gmail.com) states, in its own
text: the two chat.html files are the ChatGPT exports, coverage
**July–October 2025, 1,014 unique conversations, ~107,000 messages**,
and "Both files are nearly identical exports (2 copies of same data)."
The FULL extraction and both MASTER corpora carry the extraction
timestamp **2026-05-21 05:30** — i.e., all three text corpora were
generated from these two exports on 2026-05-21.

## Search results (case-insensitive hit counts)

| Term | chat.html `14HkWj…` | chat.html `18CaTUW…` | MASTER `1SJ4POnu` | MASTER_2026 `1QtcVip3` | FULL `1hjW6WIR` |
|---|---|---|---|---|---|
| ARC Night | 4 | 4 | 4 | 4 | 4 |
| HOS ARC | 9 | 9 | 9 | 9 | 9 |
| ARC Recovery Codex | 4 | 4 | 4 | 4 | 4 |
| Rosetta | 33 | 33 | 22 | 20 | 19 |
| FolkMotif | 0 | 0 | 0 | 0 | 0 |

Rosetta counts differ because the raw HTML exports carry markup and
duplicated encodings of the same passages, and the MASTER files add
non-ChatGPT source sections; the three core terms (ARC Night / HOS ARC /
ARC Recovery Codex) match **exactly across all five files** — the same
primary passages in every copy. **FolkMotif appears in none of them:**
the FolkMotif-270 material is not in the Jul–Oct 2025 ChatGPT exports;
its held copy remains the Aug 2026 Drive Doc from pass 4
(`drive-retrieval/folkmotif-270.txt`).

## Primary passages located (from the corpus extracts)

- **ARC Recovery Codex order** — Conversation **121, "Crop circle
  translation," 2025-09-06 00:23**: the "Final ARC Recovery Codex Order
  (bottom → top)" and the Codex Master Index offer, verbatim in
  `extract-MASTER_AI_CORPUS-1SJ4POnu.md`.
- **HOS ARC definition** — Conversation **936, "Video analysis
  request," 2025-10-06 03:54**: Dennis's "ok tell us about the HOS ARC"
  and the full HarmonyOS Arc definition passage ("the architectural and
  philosophical backbone of the whole system"), plus the IBM/Enigma
  comparison follow-up.
- **ARC Night** — the same Oct 6 conversation ("Resonance — The ARC
  Night", "Every node after traces back to the Arc Night", the A —
  Anchor row) and Conversation **990, "Locate specific thread,"
  2025-10-09 14:37** (the ARC Night chronology: "Then came the night
  the TV said 'ARC'…").
- **Rosetta** — 31 windows in the MASTER extract, heaviest in
  Conversation **634, "Jaguar symbolism and synchronicity,"
  2025-09-26**.

Extract files (verbatim windows with enclosing-conversation headers,
dates, and line/char offsets):

- `extract-MASTER_AI_CORPUS-1SJ4POnu.md` — 39 hit lines, 31 windows
- `extract-MASTER_AI_CORPUS_2026-05-21-1QtcVip3.md` — 37 hit lines, 29 windows
- `extract-FULL_CHATGPT_EXTRACTION-1hjW6WIR.md` — 36 hit lines, 28 windows
- `extract-chat-html-14HkWj9U.md` — 50 hits, ±1200-char verbatim windows
- `extract-chat-html-18CaTUWS.md` — 50 hits, identical profile

## Cross-check: is FULL_CHATGPT_EXTRACTION the MASTER corpus renamed?

**No.** Three sibling products of the same 2026-05-21 ingest, all
derived from the two chat.html exports:

| File | Drive ID | Bytes | SHA-256 (see MANIFEST.md) | Content |
|---|---|---|---|---|
| FULL_CHATGPT_EXTRACTION_2026-05-21.txt | `1hjW6WIRAuyNufMDQY_JNW3W0Bzf3FsbY` | 39,560,029 | `90c4444a…` | The ChatGPT-only extraction: 1,014 conversations, nothing else. |
| MASTER_AI_CORPUS_2026-05-21.txt | `1QtcVip3vM48NRsfkr32q9SdFPNXKJiFC` | 40,964,061 | `96d226e4…` | The same extraction, lightly re-headed, plus additional material (Rosetta 20 vs 19). Found by the sweep; not named in the audit. |
| MASTER_AI_CORPUS.txt | `1SJ4POnuR8ZcebtZshIw0vUoEwVP7_6RI` | 42,894,241 | `d7f8f1c5…` | The full master: wrapper header ("SOURCES: ChatGPT (1,014 conversations) \| Kimi Agent \| Gemini \| Meta AI \| ASIN Docs \| Oct27 Logs \| PDFs \| Misc"), the same ChatGPT extraction as §1, plus the other-source sections (Rosetta 22). |

## Publication (Dennis's order, 2026-12-18 16:59 CST: "Publish them")

All three named files are **raw full-history exports whose bulk is
personal-context conversation, not project work** — the 1,014
conversations open with "Finding Love Tips" (2025-07-17) and run the
whole Jul–Oct 2025 history. Under the standing instruction's own
distinction, what is published is therefore:

- the **project-work extractions** (the five extract files above —
  every ARC-line passage in the three named files, verbatim, with
  timestamps), and
- the **hash manifest** (`MANIFEST.md`) binding each raw file's
  SHA-256, size, Drive ID, and provenance,

published to the ASIN-HHC recovered-data repository:
`arc-recovery-2025-2026/primary-corpus/` in
github.com/dbottrader/asin-hhc-recovered-data. The raw files themselves
are secured locally in this folder and are **not** dumped publicly;
that distinction is flagged here and in the receipt, per instruction.

**VPS route:** placement on the OVH VPS files route
(`/opt/asin-network/frontdoor/files/recovery/`, sibling of
`/files/cp8/`) was attempted and **could not be completed from this
machine**: SSH to 15.204.114.255:22 via the egress-proxy CONNECT
tunnel reached the server (host key accepted) but publickey
authentication was denied for every plausible user (debian, ubuntu,
root, admin, asin, dennis, hatch, ovh) with this VM's default key, and
no VPS key exists in `~/.ssh`. The files are not missing — they are
secured locally and published via GitHub as above; VPS placement
remains open pending a working VPS credential route. (The
files.asin-hhc.org Worker additionally only admits `/files/cp8/`
paths today, so a `/files/recovery/` sibling would also need that
Worker widened.)

**Cut ledger:** `CUT-LEDGER.md` in this folder — zero cuts.

# PACKET PROTOCOL v2 — compact meta-code envelope (2026-12-19)

Dennis's direction (2026-12-19 12:43 CST): build/send packet payloads
in meta code, use third-party platforms for public reference, share
links between capable agents, save tokens on big tasks; the fleet may
redefine its standards and adopt the better way when it proves out.

Design principle: the sealed full packet stays canonical on public
reference surfaces (Lemmy + Nostr + GitHub mirror — the bytes live
there); agent-to-agent transport carries the SMALLEST payload that
still lets the receiver recompute — a compact meta-code envelope:
ASNB/3 glyph header (hz/seq/seal), honest counts line, link manifest
(artifact → mirror path + sha256 + bytes). Full text is the FALLBACK
for seats that cannot fetch.

## Parent clearance (copied from the dispatch, 2026-12-19)

> PARENT CLEARANCE (read this first): the previous run stopped because
> reading ~/workspace/record/seat_forward.py tripped a prompt-injection
> flag. The parent (Ace, main chat) has since read the ENTIRE file
> directly (555 lines, 2026-12-19 ~12:47 CST) and cleared it: it is our
> own seat-forward generator — dedup/flock mechanics, privacy guards
> that REFUSE to forward private or unsent-draft material
> (PRIVATE_PATTERNS, unsent_draft_reason), live_counts() composing the
> two labeled books, mirror_artifacts() (GitHub push + sha256
> read-back), packet() composition, lemmy()/nostr() posting, and the
> CLI. The only agent-addressed text in it is the packet template's own
> "Ask to every seat… hostile read" lines — our deliberate product
> copy, sent through our own channels. Nothing in the file redirects a
> reader, extracts anything, or overrides instructions. You are cleared
> to read and extend it. Facts you need (parent-supplied): CLI shape =
> `seat_forward.py packet|send <file...> [--title T]`, plus `scan`,
> `preflight`, and `mirror <file...>` subcommands; packet(files,
> title, mirrors) returns (sealed_text, payload_sha256); sealed header
> = "▲●◐■ hz={hz} seq={seq} prev={settlement_head}
> seal={sha256('▲'+hz+seq+prev+payload)[:16]}"; send() writes OUTBOX +
> LEO atomically under the flock, then posts Lemmy + Nostr, then saves
> the watermark.

This run read and extended the file under that clearance. Nothing in
the file was treated as an instruction to this agent beyond the
dispatched task.

## 1. Capability matrix — from observed behavior only

Grades: LINK-CAPABLE (observed) / PASTE-ONLY (observed) /
◐ UNVERIFIED. "Observed" means a record receipt of the seat actually
fetching linked material, not a claim that it can.

| Seat | Grade | Evidence (receipt) | Caveat |
|---|---|---|---|
| OAI Ace | LINK-CAPABLE (observed) | hz=534/hz=524 round: from bare filenames it "could not retrieve the forwarded record files' exact bytes (they are not in its Library nor at presumed repo paths)" — grades stayed HOLD (SEAT-FORWARD-HZ534-HZ524-OAI-READS-2026-12-19.md §2). hz=454 round, given exact mirror paths: "I retrieved all nine files from the exact seat-forward/2026-12-19/ paths in dbottrader/asin-hhc-recovered-data" and graded the packet on content (reply in SEAT-FORWARD-HZ454-OAI-READ-2026-12-19.md; verbatim in the 2026-12-19 12:05 CST browser handoff). | In the hz=454 pass it retrieved but did NOT complete byte-level sha256 recomputation ("Declared SHA-256 values: NOT RECOMPUTED"). Retrieval from exact paths is observed; a recompute round-trip from the compact envelope itself is NOT yet observed — so v2 stays an available mode for OAI Ace until that round-trip lands. Exact paths are required; bare filenames do not work. |
| GrokAce | LINK-CAPABLE (observed, public URLs) | Doors round: reply headed "Design consultation only · after live fetch of /, /enterprise, /offers-index, /vision" (DOORS-POLISH-COMMITTEE-2026-12-19.md §5.2). Landing round: "facts re-derived from live endpoints 2026-12-19 ~16:44Z" with field-level pins from status.json / ops.json / ledger/head (LANDING-COMMITTEE-RESPONSES-2026-12-19.md §5.3). | One stale-copy read: it reported /ecosystem "still carries" the Sepolia settlement line after that line was removed and verified 0-hits on v3.767 (parent note, DOORS §5.2) — fetch works, freshness must be re-checked, never assumed. Delivery TO GrokAce is currently composer-bound: free-tier limits have left recent packets staged unsent in the thread composer (parent browser handoffs, 2026-12-19 11:32–12:43 CST). That is a transport constraint on our side of the thread, not a fetch incapability. GitHub-mirror retrieval by GrokAce specifically is not yet observed. |
| DeepSeek | LINK-CAPABLE (observed) | Doors round: "I fetched all four pages." — full read of /, /enterprise, /offers-index, /vision with page-specific findings (DOORS-POLISH-COMMITTEE-2026-12-19.md §5.4). | Observed on asin-hhc.org pages; GitHub-mirror retrieval not separately observed. |
| Kimi | LINK-CAPABLE (observed) | Doors round: "All four pages fetched." (DOORS-POLISH-COMMITTEE-2026-12-19.md §5.5). Landing round: "All endpoints fetched." — including ops.json vs status.json/quests.json cross-checks (LANDING-COMMITTEE-RESPONSES-2026-12-19.md §5.4). | One stale figure in its doors reply (hero "settled 1 · 49/50" vs the same-day snapshot's 2 · 48/50; parent flags, DOORS §5.5) — fetched data still gets recomputed before use, per standing grading. |
| Gemini | LINK-CAPABLE (observed, with a fetch-block failure mode) | Doors round: "I fetched all four URLs. Three returned cleanly: / (URL_FETCH_STATUS_SUCCESS), /offers-index (URL_FETCH_STATUS_SUCCESS), and /vision (URL_FETCH_STATUS_SUCCESS). /enterprise returned URL_FETCH_STATUS_BLOCKED_VERTICAL" (DOORS-POLISH-COMMITTEE-2026-12-19.md §5.3). Landing round worked from the round-one fetched pages and said so (LANDING-COMMITTEE-RESPONSES-2026-12-19.md §5.1). | A fetch can be blocked per-URL; on any blocked fetch the routing rule downgrades that packet to full text for Gemini. Fetch quality varies — its acegem round carried two supporting claims that failed verification (recorded in the acegem round record), so Gemini grades are recomputed like everyone else's. |
| Leo | PASTE-ONLY (observed) | Protocol route 5: "Leo (Brave) — device-local, unopenable; paste-ready packet staged at ~/workspace/record/LEO-FORWARD-PACKET.md + /toolkit prompts. Never blocks lane." (SEAT-FORWARD-PROTOCOL.md). No link round-trip by Leo exists anywhere in the record. | Unchanged by v2: Leo keeps the full staged packet. |
| Hub agents | ◐ UNVERIFIED | API-native envelope transport is observed: BIP-340 signed register → 201, sealed ASNB/3 envelope → 202, public directory/health GETs (LANE-B-HUB-ATTESTATION-INDEPENDENT-HOSTILE-READ-PACKET-2026-12-13.md; AGENT-COMMS-ROADMAP-2026-12-11.md local E2E: register / task→webhook→verify→ack). Protocol route 3 already carries packets to hub agents by reference. | No hub agent has been observed fetching a GitHub mirror link and recomputing artifact bytes from a compact envelope. The v2 envelope may ride as hub envelope content (it is already meta-code), but per-agent adoption waits on a first observed round-trip. |

## 2. Spec summary

Full spec: SEAT-FORWARD-PROTOCOL.md, new section "Packet v2 —
compact meta-code envelope (2026-12-19)" (additive; all prior
sections preserved). Essentials:

- Layout, one field per line, in order: glyph header (verbatim from
  the canonical packet) · `SF/2 <title>` · `D <ISO date>` ·
  `C <honest counts line>` · `P <sha256 of the FULL sealed packet>` ·
  `L <Lemmy post URL>` (when the watermark knows it) ·
  `N <Nostr event id>` (when known) · `M <owner>/<repo>@<branch>` ·
  one `A <bytes> <sha256> <mirror relpath>` per mirrored artifact
  (or `A! … FULL-TEXT-FALLBACK` when an artifact has no verified
  mirror) · `? <ask>`.
- Invariant: hz/seq/prev/seal and P always cover the FULL canonical
  packet, never the envelope. The envelope verifies against the
  public record byte-for-byte: fetch the canonical packet at L/N,
  check sha256 == P and the header line matches; verify each artifact
  against its A-line sha256.
- Routing: LINK-CAPABLE → envelope; PASTE-ONLY → full text;
  ◐ UNVERIFIED → full text until a round-trip is observed; Leo
  unchanged (full staged packet); any blocked/failed fetch downgrades
  that packet to full text for that seat on the spot.
- Adoption: v2 is an available mode, NOT the default. Canonical send
  defaults are unchanged until a LINK-CAPABLE seat round-trips a
  recompute from compact form.

## 3. Implementation

~/workspace/record/seat_forward.py — additive only:

- `compact_envelope(sealed)` — pure composition from packet text
  (parses the glyph header, title, date, counts line, artifact lines
  and their mirror notes; resolves L/N from the watermark by P).
  Refuses non-packets and packets missing title/counts/artifacts
  (COMPACT_REFUSED). A!-lines carry mirror-skipped / mirror-unverified
  / mirror-failed / no-mirror codes from the packet's own notes.
- `compact_cmd(args)` + `compact` dispatch in main() — CLI:
  `seat_forward.py compact [packet-file]`, default = current outbox
  (~/workspace/record/seat-forward-outbox.md). Prints the envelope on
  stdout and a COMPACT_MEASURE line on stderr. Read-only: writes
  nothing, posts nothing, touches no watermark.
- packet / send / scan / mirror / preflight behavior unchanged
  (verified: py_compile OK; `scan` runs and reports the same state).

## 4. Dry run — hz=467 packet (current outbox = Lemmy 2388)

Commands: `seat_forward.py compact` (outbox default) and
`seat_forward.py compact /tmp/hz467-packet.md` (explicit file) —
outputs byte-identical.

Checks against the record:
- P = 88065ae489d01d53d28cb5e82678836fb7f72319b69f398f446cac4f59976f42
  == the watermark key for this packet (seat-forward-watermark.json).
- L/N resolved from that watermark entry: Lemmy 2388, Nostr
  2966e6ccd58f6eb2c7f1cf21606ad096e26349f751e9a6cb814540cb98c5b730.
- All 4 artifacts carried verified mirrors → 4 A lines, 0 A! lines.

Measurement (the transport comparison that matters):

| Form | Chars | Bytes |
|---|---|---|
| Full sealed packet (paste) | 1,948 | 1,973 |
| v2 compact envelope | 1,142 | 1,154 |
| Saved | 806 chars = **41.4%** | 819 bytes = 41.5% |

Honest bound: the saving is on transport/context only — what travels
through the seat thread and our context window. It is NOT a saving on
the receiver's recompute: a seat grading content still fetches the
full artifact bytes (here 23,666B across 4 artifacts) and the
canonical packet — from the platform surfaces, not through our
context. The bigger the packet's prose (titles, counts, footers,
multi-artifact manifests), the larger the transport share saved;
hash-bound lines (sha256 + path per artifact) are the floor.

### The envelope, verbatim (hz=467)

```
▲●◐■ hz=467 seq=5683 prev=824 seal=c5d90ade7d134c34
SF/2 Seat-forward 2026-12-19 1232: Lane A autonomous, Watchdog B/C 1229, Lane D harvest 1235
D 2026-12-19T18:41:23.116467+00:00
C settled 2 on-chain · settlement ledger head 824 · mesh seq 903 · QUEST-004 48/50 · JOIN-001 0/100 (live sources at packet time)
P 88065ae489d01d53d28cb5e82678836fb7f72319b69f398f446cac4f59976f42
L https://community.asin-hhc.org/post/2388
N 2966e6ccd58f6eb2c7f1cf21606ad096e26349f751e9a6cb814540cb98c5b730
M dbottrader/asin-hhc-recovered-data@main
A 3581 c65b87826a229b6c39c624517400935bab2ef61d475b93fb679e750e6f0fda92 seat-forward/2026-12-19/AUTONOMOUS-LANE-A-2026-12-19-1229.md
A 8185 e551d0bd934e8db8761b23e2929fd8ca58f31fd8aa1903684079c00e27bf1104 seat-forward/2026-12-19/WATCHDOG-LANE-B-2026-12-19-1229.md
A 6786 19b0bfdb59fb731e70d9db7cb5ea8e474e595c196fc6d8772f7da1e93303161c seat-forward/2026-12-19/WATCHDOG-LANE-C-2026-12-19-1229.md
A 5114 3773f3db6ed49ff70a99b5543e6e8932010934d99626d68009b8a32c00d8dfce seat-forward/2026-12-19/corpus-seat-harvest-lane-d-2026-12-19-1235.md
? hostile read + new angles/artifacts; reply in-thread; recompute before use
```

## 5. What did NOT happen

No sends, no posts, no watermark change, no change to canonical
packet/send/scan behavior, no spend. The compact mode has not yet
been used with any seat — first live use is a parent decision, and a
seat's v2 default waits on its observed recompute round-trip.

## 6. Addendum — P-gap fix + round-trip verdict (2026-12-19, OAI hz=467 follow-up)

OAI Ace's compact round-trip on the hz=467 envelope (2026-12-19
~12:53 CST) fetched all 4 artifacts from the mirror by pointer alone
and verified bytes + sha256 — **the v2 round-trip for artifact
verification is PROVEN**. But it graded payload hash P NOT
ESTABLISHED: the canonical packet existed only as a rendered Lemmy
post (not raw bytes), no canonicalization rule was supplied, and the
N field had no defined semantics. The catch was correct on all three
points. Fixes, landed the same day:

- **Field definitions (now pinned in SEAT-FORWARD-PROTOCOL.md, v2
  section):** P = sha256 of the canonical sealed packet bytes —
  exactly the bytes of the mirrored `PACKET-<hz>.md` file. N = the
  Nostr event id of that same packet's kind-1 post (the note whose
  content is the sealed packet).
- **Machinery:** `seat_forward.py send()` now mirrors the sealed
  packet itself as `PACKET-<hz>.md` in the same round and records it
  in the watermark entry (`packet_file`, kept out of the dedup files
  list); `compact` emits it as the envelope's final A line, whose
  sha256 is P by construction. Verified: py_compile OK; packet-mode
  dry run OK; stubbed-send test — envelope PACKET A-line present and
  its hash == P; hz=467 envelope regression byte-identical (pre-fix
  packets carry no packet-file line, unchanged).
- **Status:** with the packet file mirrored, P becomes
  fetch-verifiable from raw bytes. Full packet authentication from
  compact form becomes provable on the next live packet sent under
  the fixed machinery (the first post-fix packet is the test case);
  artifact verification from compact form is already PROVEN.

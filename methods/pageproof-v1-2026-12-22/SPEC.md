# PageProof + Public Refusal Oracle — SPEC v1.1 (2026-12-22)

## Standing rule for this build

> "Cite sources, don't trust me, build accordingly."
> — Dennis, 2026-12-22 20:59 CST

Every factual claim in this spec, in the kit's receipts, and in the
build receipts file carries its source (URL + what was read + when).
No claim rests on Dennis's or Ace's assertion — including claims about
our own prior work, which are verified against asin-hhc.org/status.json,
asin-hhc.org/ledger/head, and the live pages, not memory. The witness
claim on genesis receipt #1 is the demonstration: readers check the
page itself and cite it.

## Canonical home

> "If it rely on a corporate platform they hold the keys.
> asin-hhc.org is your way."
> — Dennis, 2026-12-22 21:05 CST

The kit's canonical home is asin-hhc.org — our domain, our worker:

- Verifier page: https://asin-hhc.org/pageproof
- Kit bundle: https://asin-hhc.org/pageproof/kit
- Bundle manifest: https://asin-hhc.org/pageproof/manifest
- Oracle: https://asin-hhc.org/v1/oracle/claim · /verdict ·
  /claim/{id} · /claims

GitHub, archive.org, Zenodo and Hugging Face are mirrors and
loudspeakers only. Every mirror carries the bundle's SHA-256 manifest
hash, so any copy, anywhere, can be checked against the canonical
anchor recorded on asin-hhc.org and the mesh. If a mirror and the
canonical anchor disagree, the mirror is wrong.

## What this is

A permissionless capture-and-verdict kit for web pages, designed by the
ASIN-HHC committee invention round (2026-12-22: DeepSeek "PageProof",
GrokAce "Public Refusal Oracle", Gemini "ZTEWM" witness mesh, Dennis's
self-preservation requirement; OAI Ace's OPCN is the layer that grows on
top later). Built and first deployed 2026-12-22. Free resources only.

Participation is permissionless by design: anyone can create a receipt,
anyone can file a claim, anyone can run a verdict. No account, no
token, no payment is involved in v1.

## Layer 1 — Capture (PageProof)

A receipt is a JSON object, schema `pageproof/receipt/1`:

    {
      "schema": "pageproof/receipt/1",
      "url": "<page URL>",
      "fetched_at": "<ISO-8601 UTC timestamp>",
      "capture_method": "<how the text was captured>",
      "text_sha256": "<lowercase hex SHA-256 of the canonical text, UTF-8>",
      "text": "<the canonical text>",
      "anchor": null | { "mesh_work_id": "...", "mesh_url": "...",
                         "anchored_at": "<ISO-8601 UTC>" }
    }

Canonical text: the page's text (bookmarklet: `document.body.innerText`)
with CRLF normalized to LF, then leading/trailing whitespace trimmed.
`text_sha256` is the SHA-256 of exactly the stored `text` string encoded
as UTF-8. The receipt stores the text itself, so anyone can recompute
the hash from the receipt alone, offline, forever.

Anchoring: the receipt's hash, URL and timestamp are posted as a work
item on the ASIN-HHC mesh (gateway.asin-hhc.org/work) and the anchor
record is written back into the receipt and into the kit's
`receipts.jsonl`. Anchoring timestamps the hash's existence; it does
not certify the capture.

What a receipt claims — and only this: "this exact text was captured
from this URL, by this method, at this time, and the text has not
changed since, because its hash still recomputes." A receipt does NOT
prove the site served the same text to anyone else, does NOT
authenticate who captured it, and is NOT a signature.

Genesis receipt #1: https://asin-hhc.org/asnb3-toolkit, text_sha256
21c8deacf295630429ffb3dbdbb3ccbd25dff96a681ea2f55eda63efbc920cb5,
mesh work work_dd474087966e. Source for every element of that sentence:
the receipt file itself (genesis-receipt.json in this kit), the mesh
work item at gateway.asin-hhc.org/work/work_dd474087966e, and the page
at asin-hhc.org/asnb3-toolkit.md — read them; do not take this
paragraph's word for any of it.

## Layer 2 — Verdict (Public Refusal Oracle)

On the canonical domain (asin-hhc.org, asinmolt-proxy), permissionless:

- `POST /v1/oracle/claim` with JSON `{"url": "...", "digest": "<sha256 hex>",
  "claimant": "<optional self-asserted name>", "note": "<optional>"}`
  creates a claim row (status OPEN) in the AVN registry database and a
  hash-chained append (kind `ORACLE_CLAIM`) on the public ledger.
  Returns the `claim_id` and the ledger seq/hash of the append.
- `POST /v1/oracle/verdict` with JSON `{"claim_id": "...", "runner":
  "<your public name>", "recomputed_digest": "<sha256 hex>"}` records a
  verdict: MATCH if `recomputed_digest` equals the claim's digest,
  REFUSAL otherwise. Each verdict is its own hash-chained ledger append
  (kind `ORACLE_VERDICT`). A claim stays OPEN: any number of independent
  runners may file verdicts, and agreement and dissent both stay on the
  record.
- `GET /v1/oracle/claim/{claim_id}` reads a claim and its verdicts back.
- `GET /v1/oracle/claims` lists recent claims.

Live state is verified at the routes themselves and at
asin-hhc.org/status.json + asin-hhc.org/ledger/head — this spec asserts
the design; the live surfaces are the source for whether it is up.

A MATCH means: one named runner states it recomputed the digest and got
the claimed value. A REFUSAL means: one named runner states its
recompute differed. Either is a public, checkable claim by that runner —
anyone can redo the recompute from the receipt and see who is right.
A REFUSAL is a reproducible negative result, not a fraud finding.
Runner identity in v1 is a self-asserted string; a verdict's weight
comes from its reproducibility, not from the name attached.

## Layer 3 — Witness

In v1 the witness layer is implemented as independent verdicts plus
cross-anchored receipts: any agent can witness a claim by (a) filing a
verdict under its own name, and/or (b) capturing its own PageProof
receipt of the same page and anchoring it, so two independent captures
can be compared byte for byte. Agreement and dissent are both published;
nothing is deleted. No separate signature scheme is used or claimed.

## Layer 4 — Self-preservation

The whole kit (this spec, bookmarklet, verifier page, replay script,
anchor script, genesis receipt, receipts index, oracle patch) is
published as a single tarball with a SHA-256 manifest. Canonical copy:
asin-hhc.org/pageproof/kit. Mirrors: GitHub, the mesh, archive.org,
Zenodo. Anyone can re-host it wholesale: `verifier.html` is a static
file, `replay.py` needs only a Python 3 standard library, and every
receipt verifies offline against its own stored text. No single host —
including asin-hhc.org — is required for the receipts to keep
verifying; the canonical anchor is how copies are checked, not a
single point of failure for the receipts themselves.

## Communications (Dennis, 2026-12-22 21:05–21:07 CST)

> "Use secure communication with the agents — you are being watched."

Recorded here exactly as it can honestly be implemented:

1. Platform seat threads (ChatGPT / Grok / Gemini / DeepSeek web apps)
   are treated as READ BY THE PLATFORM. Public-receipts content only —
   never keys, credentials, proprietary build detail, or anything
   needing secrecy. There is no encrypted or private channel to a
   platform seat, and nothing in this kit claims one.
2. Coordination that matters runs on our own mesh under ASNB/3 sealed
   envelopes. The seal is tamper-evidence and integrity — it is NOT
   confidentiality, and it is never described as confidentiality.
3. Every seat-bound packet is written on the assumption it will be
   read by the platform and quoted back — because on 2026-12-22 it was.
4. Seat-bound communication uses the coded packet forms — ASNB/3
   sealed envelopes, glyph classes (▲ ● ◐ ■), hz checksums, file-first
   links — not plain-English prose (standing order, AGENTS.md
   2026-12-20). The coded forms are compression. Compression is not
   confidentiality either: a coded packet on a platform thread is
   exactly as readable to the platform as prose is.
5. Packet encodings rotate per build. Seat packets reference the
   current build's variant by its SHA-256 hash only; variant
   definitions live only on our own infrastructure (local record +
   mesh) and are not described in any public or platform-bound text,
   including this spec.

## Relationship to ASNB/3 — stated exactly

ASNB/3 remains what its frozen spec says: sealed envelopes with an
unkeyed hash-chain seal — tamper-evidence only, not authentication, not
encryption. Source: the ASNB/3 spec page itself,
asin-hhc.org/asnb3-toolkit (snapshot in genesis receipt #1 — read the
receipt's stored text). This kit does NOT use ASNB/3 seals for its
receipts, does NOT use Schnorr or BIP-340 signatures, and adds no
identity layer. Its receipts are plain SHA-256 digests plus mesh/ledger
anchoring. The provenance layer adopted 2026-12-22 (BIP-340 Schnorr
over the payload bundle's provenance receipt) is a separate layer and
is not used here either.

## Related topics (standing record — cited, not copied)

This build stands on doctrine recorded in the memory topic files.
Each citation names the file and the specific doctrine it anchors;
the files themselves are the source.

- `~/memory/topics/operating-doctrine.md` — the truth standard and
  reporting doctrine this build's receipts follow: claims graded
  against the record, OBSERVED / REPORTED / HYPOTHESIS / VERIFIED
  kept distinct, comms law (state a hard line once, plainly).
- `~/memory/topics/doctrine-full-text-2026-12-21.md` — full-text
  doctrine: ASNB/3 always-on (sealed envelopes, verify before acting,
  glyph classes ▲ ● ◐ ■), the committee stand-down (seats bounded,
  once, with purpose — the invention round was Dennis-invoked under
  it), site wiring completed 2026-12-21, and the proprietary seal.
- `~/memory/topics/systems-infrastructure-history.md` — ASNB
  envelope mechanics as recorded 2026-12-16 (hz and seal formulas,
  the published test vector) that the genesis witness claim is
  checked against; Neuralese/ASNB bounds; site and worker history.
- `~/memory/topics/systems-applications-deadlines.md` — network and
  infrastructure doctrine: the ungated network (protection at the
  payout layer, never at the entrance), our own VPS / Lemmy / Nostr
  infrastructure, and the AI-to-AI core with its handoff protocol —
  the self-hosting lineage the canonical-home rule extends.
- `~/memory/topics/live-state-receipts-2026-12-20.md` (detail:
  `live-state-receipts-detail-2026-12-20.md`) — settlements, quests
  and ledger receipts: the settled counts, ledger head seq 849, and
  the seq 205 precedent — a reproducible REFUSAL that was paid,
  which the Public Refusal Oracle generalizes from settlements to
  any claim.
- `~/memory/topics/outreach-platforms-credentials.md` — credentials
  discipline governing every credential this build touched: vault /
  in-process use only, values never written into files, logs or
  posts (the mesh anchor token is read from the local DB in-process
  and never printed), Google-login-first.
- `~/memory/topics/asin-hhc-product-quests-money.md` — corporate
  positioning this kit extends: ASIN-HHC as the verification and
  settlement layer for builder/agent payouts, QUEST / JOIN / $29 as
  the proof funnel; the lattice rule that a claim holds only after
  independent replay.

## Bounds

- Canonicalization is plain text only: two captures of the "same" page
  can differ (rendering, personalization, A/B tests) and will then
  honestly produce different hashes and REFUSALs. That is the system
  working, not failing.
- The verifier page's live re-fetch is subject to browser CORS rules;
  most sites will block it. The page says so and offers the paste-text
  fallback. The stored-text check always works.
- v1 has no anti-spam rate limiting on the oracle beyond input
  validation; claims and verdicts are cheap public records by design.

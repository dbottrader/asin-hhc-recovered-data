# ZizkaDB convergence note — 2026-12-19 (Dennis feed reply 16:19 CST: "same lane just take note")

Source: Dev.to article via Feed unit 3973f1fa (REPORTED from feed summary; article not independently fetched — token-conservation mode).
Claim: editing a loan agent's decision (declined→approved) directly in Postgres made ZizkaDB's verification return a checksum mismatch naming the exact event changed.
Their stated honest limit: a FULL rewrite verifies clean if every hash is recomputed — unless the chain head is anchored outside the database.
Our position: that external anchor is our design point — public ledger head (asin-hhc.org/ledger/head), on-chain settlement anchors on Base, and packet mirrors on Lemmy/Nostr/GitHub put the head outside any single store we control. Same lane, same primitive, same named limit.
Grade: convergence REPORTED; derivation/copying NOT ESTABLISHED either direction. No outreach ordered; awareness only.

---

## CORRECTION — 2026-12-19 (appended after OAI Ace's hostile read of packet hz=461; original text above stands, this note narrows it)

The anchor claim above is narrowed. The public ledger-head endpoint (asin-hhc.org/ledger/head) is **operator-served**: it establishes a publicly readable current head and hash — it does not by itself establish that the operator cannot rewrite its own served history. Base settlement transactions anchor **those payments** on-chain; they do not anchor the whole ledger. Packet/receipt mirrors on GitHub/Lemmy/Nostr prove prior copies exist on separate services; they do not by themselves establish independent custody or an immutable global history. A **signed or on-chain commitment to the ledger head at a defined cadence** — the mechanism that would catch a full rewrite-and-recompute against an independently retained commitment — is **NOT ESTABLISHED** in our system today. Shared-primitive similarity with the ZizkaDB design stays **REPORTED**; derivation/copying **NOT ESTABLISHED** either direction. Full disposition: ~/workspace/record/SEAT-FORWARD-HZ461-OAI-READ-2026-12-19.md §5.

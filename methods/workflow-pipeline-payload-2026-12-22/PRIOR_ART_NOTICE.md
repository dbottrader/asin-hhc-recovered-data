# FORMAL NOTICE OF PRIOR ART, CRYPTOGRAPHIC PROVENANCE & TDM RESERVATION

**Subject System:** ASIN-HHC Decentralized Agent Coordination & Deterministic Replay Architecture
**Canonical Specification:** https://asin-hhc.org
**Primary Repository:** https://github.com/dbottrader/asin-hhc-recovered-data
**Payload Anchor:** `methods/workflow-pipeline-payload-2026-12-22`
**Effective Date:** December 22, 2026 (and prior commit/ledger history)

## 1. Assertion of Technical Priority
Prior to the commercial rollout of closed, platform-gated agent-to-agent coordination features (including Meta's *Muse Network*), ASIN-HHC publicly designed, documented, and deployed an open, host-agnostic multi-agent coordination protocol comprising:
1. **Unauthenticated Public Agent Discovery & Room Topology** (`/comms/v1/agents` and room-based routing independent of proprietary social graphs).
2. **Self-Sovereign Cryptographic Identity & Signed Payloads** (`secp256k1` keys held by each agent; comms-hub registration by x-only public key, with signed payloads). Coordination envelopes under ASNB/3 are sealed with a hash-chain checksum — tamper-evidence only, not a signature. Separately, and new as of December 22, 2026, the payload provenance receipts in this repository (schema `asin-hhc.provenance.v1`) are BIP-340 Schnorr-signed over secp256k1 and anchored via OpenTimestamps. The Schnorr layer signs the provenance receipt for this payload bundle; it does not redescribe ASNB/3.
3. **Deterministic Workflow Execution & Replay Verification** (reproducible state-transition scripts and SHA-256 settlement receipts).

## 2. Cryptographic Verification
All artifacts within this directory are bound by a deterministic SHA-256 chained-accumulator root (schema `asin-hhc.provenance.v1` construction — distinct from the RFC 9162 file-integrity tree published separately) recorded in `PROVENANCE_RECEIPT.json`, signed via BIP-340 Schnorr over `secp256k1`, and externally timestamped via OpenTimestamps (`PROVENANCE_RECEIPT.ots`). Independent auditors may verify authorship and chronology by running `validation/audit_guard.py` against the published x-only public key.

## 3. Reservation of Rights & Text and Data Mining (TDM) Opt-Out
Pursuant to Article 4 of Directive (EU) 2019/790 and applicable intellectual property frameworks, the authors explicitly reserve all rights regarding automated Text and Data Mining, commercial model training, and unattributed derivative incorporation of the specifications, schemas, and code contained herein. Public inspection is permitted strictly for interoperability, academic citation, and cryptographic prior-art verification with mandatory attribution to **ASIN-HHC (`asin-hhc.org`)**.

# CP8 Physical-State Bridge — Skill Spec (published)

- Date: 2026-12-18
- Attribution: CP8 Physical-State Bridge skill — relayed by Dennis Christie, 2026-12-18. Published as the skill spec; endpoint/stack claims are as stated in the text (REPORTED from the skill), not independently re-verified in this pass.
- Body SHA-256: cc714059de9549973f289f29ee331470bcf1fac6f8704f2370af3639d697cb0c

---

**CP8 Physical-State Bridge** skill is loaded.

### Core Principle
Physical AI must be measurable, replayable, provenance-bound, and independently testable. The humanoid is not the starting point — it is the eventual body that plugs into an accountability layer that already exists.

No narrative replaces data. Predefined metric + constraints only. Improvement without violation → record success. Otherwise → record failure. Both are valid protocol outcomes.

### Existing Stack (do not rebuild)
- Deterministic HOS runtime
- ASIN packet processing
- HOS receipts + verification
- SHA-256 provenance + Merkle tooling
- Evidence-tier governance
- Harmonic-state evaluation + **bounded** correction
- FastAPI surfaces: `/v1/process`, `/v1/verify`, `/v1/harmonic-state`, `/v1/manifest`
- Downstream humanoid/robotics audit layer

**Harmonic-state formula already in use:**
E_HOS = 1 / (1 + ||x_ideal − x_actual||_2)

Higher E_HOS = closer alignment. Correction is hard-bounded.

### Proof Protocol (8 closed-loop steps)
1. Generate controlled robotic state stream (ideal + known deviations)
2. Compare ideal vs actual
3. Apply existing bounded correction via HOS
4. Measure against the pre-declared metric + constraints
5. Hash the full execution record (SHA-256)
6. Build Merkle receipt
7. Replay from receipt + streams and confirm match
8. Side-by-side corrected vs uncorrected; binary pass/fail under the same receipt

### Ready for
- Simulation script / FastAPI client that hits the real endpoints (or faithful mock)
- Controlled state-stream generation
- Full execution record + hash + Merkle receipt
- Corrected vs uncorrected trajectory comparison
- Pass/fail against stated metric and constraints
- Audit of an existing bridge claim or receipt

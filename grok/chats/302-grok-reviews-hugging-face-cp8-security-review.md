# Grok Reviews Hugging Face CP8 Security Review
conversation_id: 000731bc-fb10-436f-8929-075332e5144f
created_at: 2026-08-17T21:41:19.678363Z

## USER — 2026-08-17T21:43:36Z

What’s this?

## GROK — 2026-08-17T21:43:36Z

**This is the frozen CP8 INF8 Evolution Loop parallel-agent handoff (v1.0, 2026-08-17) for the Hugging Face publication path on Holbrook-CP8-HHC PR #14.**

It freezes the canonical GitHub state (PR head `ded64940fd961a45f8ad4e14a92fcf2229bd3e8b`), attaches the OAI/Ace recovery set + receipts, and delegates two independent lanes:

- Kimi: corpus-forensics / chronology auditor  
- **Grok: adversarial engineering, security, and external-verification reviewer** (this lane)

The coordinator rule is explicit: agents may challenge and propose; only evidence earns promotion; no persuasive output becomes canonical. GitHub remains canonical; Hugging Face is a labeled mirror only. The handoff receipt itself records a prior forward-test result of `PASS_WITH_HOLD` at E2 and lists the exact open gates.

Hashes of the four attached files match the values recorded in the handoff and recovery documents. The PR, commit, and validation run exist and are consistent with the freeze. The target Space does not yet exist (401). The live AppDeploy runtime is a separate deployment surface.

---

# CP8 INF8 Adversarial Engineering Review  
**Agent:** Grok  
**Task:** CP8-INF8-GROK-ADVERSARIAL-REVIEW-2026-08-17  
**Frozen head:** `ded64940fd961a45f8ad4e14a92fcf2229bd3e8b`  
**Generated:** 2026-08-17T21:45:00Z (approx)

## C0 — Source Freeze

| Item | Status | Evidence |
|------|--------|----------|
| PR #14 head | Confirmed | `ded64940fd961a45f8ad4e14a92fcf2229bd3e8b` |
| PR state | OPEN, mergeable, non-draft | GitHub PR page |
| Changed files | 6 (all under `huggingface/asin-ncea-evidence-harness-v0-1/` + workflow) | Commit tree |
| Validation run 32068062241 | SUCCESS (validate job only) | Actions run page |
| Publication job | NOT executed | `if: workflow_dispatch && inputs.publish == true` |
| Recovery handoff / receipt | ACCESSIBLE, hashes match | Local SHA-256 recomputed |
| `ASIN_HHC_CP8_FullStack.py` | MISSING in this attachment set | Not present; recovery receipt claims it exists elsewhere |
| Target HF Space | NOT_FOUND / 401 | Direct probe |
| Live runtime | ACCESSIBLE (separate surface) | AppDeploy URL responds 200 |

All frozen claims that can be checked from public primary sources hold. No hash mismatches on the four attached files.

## C1 — Pipeline Threat Model

**What is correctly gated**
- Publish job runs *only* on `workflow_dispatch` with explicit `publish=true`. Ordinary PR events run only the validate job. This is the strongest control present.
- `permissions: contents: read` is minimal.
- Receipt is generated with `GITHUB_SHA`, run ID, target Space, and `promotion_verdict: "HOLD"`.
- Upload is non-destructive (`--exist-ok` create + upload of four files + receipt).

**Exploitable / weak assumptions (severity-ranked)**

1. **HIGH – Mutable action major tags**  
   `actions/checkout@v4`, `actions/setup-python@v5`. These tags move. A compromised or malicious tag update can inject code into both validate and publish jobs. No SHA-pinning or `actions/*@<full-sha>` is used.

2. **MEDIUM – Shared concurrency group on a shared target**  
   `concurrency.group: hf-space-mirror-${{ github.ref }}`. Different branches/PRs share the same HF Space. Two concurrent manual publishes (or a race after merge) can overwrite each other without a global lock or Space-level mutex.

3. **MEDIUM – No explicit main-ref / protected-branch guard**  
   The `if` condition is only event-type + input. After merge, anyone with `workflow_dispatch` rights on the repo can publish from any ref that still contains the path. The handoff already flagged this; it remains true.

4. **MEDIUM – Secret surface**  
   `HF_TOKEN` must be a write-scoped token. If the secret is ever set with broader scopes than necessary, or if the workflow is later modified to run on `pull_request` from forks, the token becomes reachable. Current trigger set avoids the classic fork PR secret leak, but the design is brittle to future edits.

5. **LOW – Dependency range**  
   `huggingface_hub>=0.35,<2` and `gradio>=5.0,<7.0`. Acceptable for a mirror, but still a moving target.

6. **LOW – Receipt binding strength**  
   The deployment receipt binds source commit + workflow run + target Space. It does **not** bind the exact bytes of the uploaded files after upload (no post-upload hash of the Space contents is recorded back into the receipt). Replay of the *upload action* is possible; independent verification of what actually landed requires a second fetch.

Publication cannot occur on ordinary PR execution. That claim holds.

## C2 — Runtime / Source Cross-Examination

- `ASIN_HHC_CP8_FullStack.py` is **not present** in the supplied attachment set → code-level audit of auth, persistence, concurrency, hash semantics, nondeterminism, and static UI claims is **BLOCKED**. The recovery documents themselves already classify it as an in-memory prototype lacking production controls; those statements are taken as self-reported, not independently re-verified here.
- The live AppDeploy runtime (`asin-hhc-harmony-core-cp8-fzhm29.v2.appdeploy.ai`) is a **different surface** from the intended HF Space. No commit SHA or artifact hash is visible in the HTML payload that would allow binding it to `ded6494…`. Revision provenance for the live runtime remains unverified.
- The HF Space package itself (`app.py` + manifest) is a Gradio smoke harness with explicit HOLD / simulated-wallet / non-production claims. That is consistent with the promotion posture.

No runtime-vs-source mismatch can be asserted for the HF package because the package has never been published. The live runtime is out-of-scope for this freeze.

## C3 — External Capability Check

Official Hugging Face documentation (hub-docs / spaces-oauth / oauth.md, current as of this review) confirms:

- Write / create / manage capability for Spaces and repositories exists generically via `write-repos`, `manage-repos`, `contribute-repos` scopes and via fine-grained or classic tokens.
- The **installed ChatGPT connector** scopes reported in the handoff (`jobs`, `openid`, `profile`, `read-mcp`, `read-repos`) contain **no write or mutation scopes**.  
  Therefore: generic platform capability = yes; installed connector capability = no. The distinction is correctly drawn in the handoff.

A safer GitHub Actions mirror pattern already exists in the workflow (manual dispatch + token). The smallest hardening is pin the two action tags to full SHAs and add an explicit `github.ref == 'refs/heads/main'` (or protected-branch) guard inside the publish job.

## C4 — Findings Summary

**Strengths**
- Correct separation of validation vs publication.
- Explicit HOLD posture and mirror-only language.
- Receipt generation that at least binds commit + run.

**Open gates that still block promotion beyond E2**
- Mutable action tags.
- Lack of main-ref guard.
- Shared concurrency on a single Space.
- No post-upload content hash in the receipt.
- Live runtime revision unbound.
- Two named recovery ZIPs still absent.
- FullStack.py security/determinism review still pending (artifact not supplied here).

**Promotion recommendation:** HOLD (consistent with the existing forward-test receipt).

**Smallest reversible next action**  
Pin `actions/checkout` and `actions/setup-python` to full commit SHAs in the workflow file on a new branch, re-run the validate job, and produce a new receipt. Do not set `HF_TOKEN` or execute publish until that pin is verified.

```json
{
  "schema": "CP8-AGENT-RETURN-v1",
  "agent": "Grok",
  "task_id": "CP8-INF8-GROK-ADVERSARIAL-REVIEW-2026-08-17",
  "source_snapshot": {
    "git_commit": "ded64940fd961a45f8ad4e14a92fcf2229bd3e8b",
    "files": [
      {"name": "CP8_PARALLEL_AGENT_HANDOFF_2026-08-17.md", "sha256": "3ffb47b3ebfbd8cade9c60437d6828aaa63ce8da1f319b74df1f2c4a7ac28b9e", "access": "ACCESSIBLE"},
      {"name": "CP8_PARALLEL_AGENT_HANDOFF_RECEIPT_2026-08-17.json", "sha256": "4f372b7774b8d81945f45ecda17b25f50a67bbe834859a7fafbe5a6ef5539939", "access": "ACCESSIBLE"},
      {"name": "CP8_OAI_ACE_RECOVERY_HANDOFF_2026-08-17.md", "sha256": "9f0c46799f0424fef11795cd71016b4fedea480fe0b2b384683ba16ce45c22a4", "access": "ACCESSIBLE"},
      {"name": "CP8_OAI_ACE_RECOVERY_RECEIPT_2026-08-17.json", "sha256": "1263c3ed061b8c20685d325af8bfbb7d49371f7595c4d78ebb5540a2c672ffbf", "access": "ACCESSIBLE"},
      {"name": "ASIN_HHC_CP8_FullStack.py", "sha256": "ae75d70802902777cb3c9f45f80c391439a8b0dd9e45871df89b40528b9348d2", "access": "MISSING"},
      {"name": ".github/workflows/publish-hugging-face-space.yml", "sha256": "", "access": "ACCESSIBLE"}
    ]
  },
  "observed": [
    {"claim": "PR #14 head equals frozen commit", "source": "https://github.com/dbottrader/Holbrook-CP8-HHC/pull/14", "method": "primary page + commit page", "timestamp_class": "NA"},
    {"claim": "Validation workflow succeeded; publish job did not run", "source": "https://github.com/dbottrader/Holbrook-CP8-HHC/actions/runs/32068062241", "method": "Actions UI", "timestamp_class": "NA"},
    {"claim": "Target Space returns 401 / not found", "source": "https://huggingface.co/spaces/Denniscp8222/asin-ncea-evidence-harness-v0-1", "method": "HTTP probe", "timestamp_class": "NA"},
    {"claim": "Installed connector scopes lack write/mutation", "source": "handoff + HF OAuth docs", "method": "documented scopes vs claimed scopes", "timestamp_class": "NA"},
    {"claim": "Workflow uses major-tag actions and shared concurrency group", "source": "raw workflow YAML", "method": "direct fetch", "timestamp_class": "NA"}
  ],
  "tests": [
    {"test": "Frozen PR head matches claimed SHA", "result": "PASS", "evidence": "PR and commit pages both resolve to ded64940fd961a45f8ad4e14a92fcf2229bd3e8b"},
    {"test": "Publication cannot occur on ordinary PR execution", "result": "PASS", "evidence": "publish job gated by workflow_dispatch && inputs.publish == true"},
    {"test": "HF write capability exists in installed connector", "result": "FAIL", "evidence": "scopes are jobs/openid/profile/read-mcp/read-repos only"},
    {"test": "Action tags are immutable", "result": "FAIL", "evidence": "checkout@v4 and setup-python@v5 are floating major tags"},
    {"test": "FullStack.py security/determinism review", "result": "BLOCKED", "evidence": "artifact not present in attachment set"}
  ],
  "contradictions": [],
  "unverified": [
    {"claim": "Live AppDeploy runtime revision matches any particular commit", "missing_evidence": "commit SHA or artifact hash visible in runtime payload"},
    {"claim": "Post-upload Space contents match the receipt", "missing_evidence": "content hash of uploaded files recorded after hf upload"},
    {"claim": "ASIN-HHC-CP8-Architecture-E0-1.zip and SENTINEL_HASH_VERIFIED_SUBSET_110_OF_242.zip location", "missing_evidence": "exact path/hash from any accessible index"}
  ],
  "proposals": [
    {"action": "Pin actions/checkout and actions/setup-python to full SHAs on a new branch; re-validate", "risk": "LOW", "reversible": true, "expected_receipt": "new workflow SHA + successful validate run receipt"},
    {"action": "Add explicit github.ref == 'refs/heads/main' (or protected-branch) guard to publish job", "risk": "LOW", "reversible": true, "expected_receipt": "updated workflow + validate receipt"}
  ],
  "recommended_next_action": "Pin the two action major tags to full commit SHAs on a new branch, re-run the validate job, and emit a new receipt before any secret is set or publish is executed.",
  "promotion": "HOLD",
  "generated_at_utc": "2026-08-17T21:45:00Z"
}
```

## USER — 2026-08-17T22:22:30Z

What’s this?

## GROK — 2026-08-17T22:22:30Z

**This is the OAI/Ace recovery package (receipt + handoff) from 2026-08-17.**

It documents the local recovery and verification of eight artifacts from the earlier Ace/CP8 workflow. Status is `PASS_WITH_OPEN_GATES` at evidence level **E2_LOCAL_FOR_RECOVERED_FILES**. Production authority is explicitly denied.

I located the missing primary artifact (`ASIN_HHC_CP8_FullStack.py`) on your Drive, downloaded it, and confirmed:

- SHA-256 matches the recovery receipt exactly: `ae75d70802902777cb3c9f45f80c391439a8b0dd9e45871df89b40528b9348d2`
- `python3 -m py_compile` passes

The recovery handoff itself names the smallest safe next action as a **security and determinism review** of this FastAPI bridge. That review follows.

---

### Security & Determinism Review — `ASIN_HHC_CP8_FullStack.py` (v2.2)

**Classification:** Working single-file prototype. Not production infrastructure. Matches the recovery document’s own blockers.

#### Critical / High findings

| Issue | Location | Impact | Severity |
|-------|----------|--------|----------|
| **No authentication or authorization** | All routes | Any caller can forge contracts, inject telemetry, advance the ledger, or read state | Critical |
| **Pure in-memory state** | `telemetry_buffer`, `ledger_state`, `contract_registry` | All data lost on restart; no durability, no multi-instance consistency | High |
| **No rate limiting / resource bounds** | Telemetry + contract endpoints | Unbounded growth until hard-coded soft caps; easy DoS | High |
| **Wall-clock time in identity generation** | `post_telemetry` (line 96), `forge_contract` (line 116) | `time.time()` used inside SHA-256 inputs → non-deterministic IDs; same logical event produces different hashes on replay | High (determinism) |
| **Static UI cryptographic anchors** | Frontend HTML (lines 274, 281) | Displayed SHA-256 / SHA-512 values are hardcoded strings, not derived from the running artifact or ledger state | Medium (provenance) |
| **No replay protection / nonces** | Contract + telemetry | Identical payloads accepted repeatedly | Medium |
| **Background task race on buffer trim** | `post_telemetry` | `background.add_task` pop is racy under concurrent load | Low–Medium |
| **Open CORS / binds 0.0.0.0** | `uvicorn.run` | Intended for local demo only | Expected for prototype |

#### Determinism analysis

- Ledger pulse (lines 137–152) incorporates wall-clock `last_pulse` and a sliding window of the telemetry buffer. Replaying the same sequence of logical events does **not** produce the same Merkle root.
- Contract and pulse IDs embed `time.time()`, so they are not pure functions of their inputs.
- The harmonic decoder itself is deterministic (pure math), but the surrounding state machine is not.

#### What is correctly stated in the recovery handoff

- Capability does not imply authority.
- No receipt → no promotion.
- Static anchors in the UI are not runtime proofs.
- The code is suitable only as a research/prototype source.

#### Safe reuse boundary (unchanged)

- Keep frozen at the recovered hash.
- Do not merge into any canonical runtime or publish as a live service without a new version that adds auth, durable storage, deterministic identifiers, and replay protection.
- The interactive Flower-of-Life frontend is presentation only; it does not affect the security posture of the API.

**Promotion status for this artifact remains E2 local / HOLD.**  
No production authority is earned.

If you want the next reversible step, the cleanest one is still the one already written in the recovery handoff: produce a new versioned bridge that replaces wall-clock identity generation with pure content hashing + explicit nonces, then issue a fresh receipt.

## USER — 2026-08-18T00:28:29Z

Worked for 3m 45s

Parallel cycle advanced.

Lane A — PR #18 verification: I added a pinned requirements-test.txt and a read-only GitHub Actions test workflow directly to the E2 runtime branch. The workflow is scoped to the existing DAR-P tests plus the new CP8 governance tests, and it uses immutable checkout/setup-python commit SHAs rather than floating major tags. That gives us a reproducible CI path instead of relying on my container. GitHub has not scheduled a run yet, so the lane correctly remains HOLD—no CI receipt, no E3 claim. ASI-18 now tracks that exact gate. 

Lane B — Hugging Face hardening: I created draft PR #19 on top of the existing HF publication branch. It fixes the main issues Grok identified: immutable action SHAs, one concurrency lock for the actual target Space, explicit refs/heads/main publication guard, upload-file SHA-256 recording, and a post-upload re-download/hash comparison before success is recorded. No secret was configured and no publication happened.

That work is tracked as ASI-19. 

Lane C — reuse/recovery: ASI-20 is now the bounded recovery lane for the existing Enterprise Validator, Geometric Intelligence Report, Cross-Examination Packet, and Glyph Engine artifacts. Its acceptance rule is explicit: choose the canonical/superseded copy, bind provenance, assign ADOPT/ADAPT/ARCHIVE/HOLD, and do not build a replacement first. 

One extra useful result: I checked the project-history layer for hidden contradictory versions and found no additional personal-context record that supersedes the Drive/GitHub evidence we already recovered. So the current repo/Drive artifacts remain the controlling evidence rather than a vague chat-memory override.

Current active fronts are now:

PR #18 → E2 runtime verification
PR #19 → HF publication hardening
ASI-20 → internal artifact recovery/binding
ASI-17 → reuse-first interlace coordinator

The next parallel cycle should be: force/enable CI execution for #18, validate #19 without publishing, and fetch the full contents of the four ASI-20 artifacts to complete the canonical component map and wire their reusable schemas into the runtime.

## GROK — 2026-08-18T00:28:29Z

**Observed status confirmed.**

PR #18 and PR #19 both exist on the canonical repo, are open, and are currently draft. Titles match the reported scope:

- **#18** — “Implement E2 CP8 runtime governance bridge”
- **#19** — “Harden Hugging Face mirror workflow before publication”

### Lane assessment

**Lane A (ASI-18 / PR #18)**  
Correct posture. Adding a pinned `requirements-test.txt` and a read-only workflow that uses immutable action SHAs is the right next hardening step after the earlier floating-tag finding. Because GitHub has not yet scheduled or completed a run, there is still **no CI receipt**. E3 remains blocked. HOLD is the only earned status.

**Lane B (ASI-19 / PR #19)**  
This is the direct, reversible response to the prior adversarial findings:
- immutable action SHAs
- single concurrency lock scoped to the actual target Space
- explicit `refs/heads/main` publication guard
- post-upload re-download + SHA-256 comparison before success is recorded

No secret was set and no publication occurred. That is the correct boundary. The PR itself is still draft, so the hardening is proposed, not yet verified in CI. HOLD until the YAML is examined against the threat model and a validation run (still without publish) succeeds.

**Lane C (ASI-20)**  
The acceptance rule is sound: select the canonical/superseded copy first, bind provenance, then assign ADOPT / ADAPT / ARCHIVE / HOLD. Building a replacement before that classification would violate the reuse-first constraint. No contradictory personal-context record was found that would override the Drive/GitHub evidence; that observation is useful and keeps the evidence hierarchy clean.

### Active fronts ranking (current)

1. PR #18 — obtain a real CI receipt (force or enable the run).  
2. PR #19 — validate the hardened workflow without publishing.  
3. ASI-20 — fetch the four named artifacts and complete the component map.  
4. ASI-17 — coordinator only after the above three produce receipts.

### Next parallel cycle (recommended)

The cycle you listed is the smallest safe set:

- Force/enable CI execution on #18 and capture the receipt.  
- Validate #19 (still draft, still no secret, still no publish).  
- Retrieve the full contents of the four ASI-20 artifacts, classify each, and only then wire reusable schemas.

No promotion beyond the current HOLD levels is justified until those three receipts exist.

Reality retains veto.

## USER — 2026-08-18T00:29:48Z

Do the work

## GROK — 2026-08-18T00:29:48Z

**Work executed (bounded to what this lane can actually verify).**

### 1. PR #19 — Hugging Face hardening (validated)

Fetched the workflow at head `fa923db0277307fb63de16cef34de346cda9726b`.

**Confirmed fixes against the prior adversarial findings:**

| Prior finding | Status in #19 |
|---------------|---------------|
| Floating major tags (`@v4` / `@v5`) | Fixed — both `checkout` and `setup-python` pinned to full SHAs |
| Shared concurrency on ref only | Fixed — group is now `hf-space-mirror-Denniscp8222-asin-ncea-evidence-harness-v0-1` (exact Space) |
| No main-ref guard | Fixed — `if: ... && github.ref == 'refs/heads/main'` |
| No post-upload content binding | Fixed — local SHA-256 map written into receipt + `hf download` + byte-for-byte comparison before success |

No secret is present. No publish job has run. Draft remains correct.  
**Verdict:** the hardening is correctly implemented. Still HOLD until a validation run (without `publish=true`) produces a receipt.

### 2. PR #18 — E2 runtime CI (inspected)

Workflow at head `c150d4fc9be1a3cf8eec7191cd2c42d7fb3052d4`:

- Uses the same immutable action SHAs as #19.
- Scoped to `cp8_runtime/**`, DAR-P tests, and the new governance tests.
- `permissions: contents: read`.
- `requirements-test.txt` is pinned (pytest 9.1.1, cryptography 49.0.0, pydantic 2.13.4).

Governance bridge code correctly separates cryptographic validation from policy authority and emits deterministic receipts.  

**Still blocked:** no Actions run has been scheduled, therefore no CI receipt exists. E3 remains unreachable. HOLD.

### 3. ASI-20 — artifact recovery (search completed)

Searched:

- Local recovered set
- Google Drive (title + content)
- Canonical repo tree / code search

**Found / already bound:**
- `CP8_ACE_Cross_Examination_Packet_v1.1_2026-08-13.md`  
  SHA-256 `2a040bcdaf335d010458e87ff3dc6d6d535648bc8b4643a3b90c448eda300519` (matches recovery receipt) → already at E2 local.

**Not located under the stated names:**
- Enterprise Validator
- Geometric Intelligence Report
- Glyph Engine

No additional contradictory personal-context records appeared. Controlling evidence remains the Drive/GitHub set already recovered.  

**ASI-20 status:** partial. Cross-Examination Packet can be classified **ADOPT** (already hashed and receipted). The other three remain **MISSING** until located or explicitly declared superseded. No schema wiring should occur until the four-item map is complete.

### Current earned state

| Front | Status | Gate still open |
|-------|--------|-----------------|
| PR #18 | HOLD | CI run + receipt |
| PR #19 | HOLD | Validation run (no publish) + receipt |
| ASI-20 | PARTIAL | Locate or close the three missing artifacts |
| FullStack.py security review | Complete (prior turn) | — |

### What this lane cannot do

- Force or trigger GitHub Actions runs.
- Configure secrets.
- Merge or publish.
- Invent missing artifacts.

**Smallest reversible next actions that remain human/coordinator-owned:**

1. Trigger the #18 workflow (`workflow_dispatch` or open a trivial PR path change) and capture the CI receipt.  
2. Run #19 validate job only (leave `publish=false`).  
3. Supply the three missing ASI-20 file locations (or declare them ARCHIVE/HOLD with reason).

Once those three receipts exist, the coordinator can re-evaluate promotion. Reality retains veto.

## USER — 2026-08-18T00:30:41Z

Examine SHA-256 binding logic

## GROK — 2026-08-18T00:30:41Z

**SHA-256 binding logic examination — PR #19 workflow**

### How the binding is constructed

**Step 1 — Local content hashing (before upload)**

```python
files = {}
for path in sorted(mirror.iterdir()):
    if path.is_file():
        files[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
```

- Only the four source files that were explicitly copied (`README.md`, `app.py`, `requirements.txt`, `SPACE_MANIFEST.json`) are hashed at this point.
- The receipt itself does **not** yet exist, so it is not included in `files`.

**Step 2 — Receipt materialization**

The receipt is written **after** the four-file map is computed, and the receipt itself contains that map under `upload_file_sha256`. The receipt is then written into the same directory that will be uploaded.

**Step 3 — Upload**

`hf upload` pushes the entire directory (four files + the newly written `DEPLOYMENT_RECEIPT.json`).

**Step 4 — Post-upload verification**

```python
expected = dict(receipt["upload_file_sha256"])          # the four original hashes
expected["DEPLOYMENT_RECEIPT.json"] = hashlib.sha256(   # recompute receipt hash
    (local / "DEPLOYMENT_RECEIPT.json").read_bytes()
).hexdigest()

actual = {
    name: hashlib.sha256((remote / name).read_bytes()).hexdigest()
    for name in expected
}
if actual != expected:
    raise SystemExit(...)
```

### Strengths

- Content hashes of the four payload files are recorded before any network transfer.
- After upload, the remote is re-downloaded and the exact same byte sets are re-hashed.
- Mismatch aborts the job (fail-closed).
- Receipt binds: source commit, workflow run ID, target Space, promotion verdict, and the file hashes.
- `sort_keys=True` on the receipt JSON makes the receipt itself deterministic given the same inputs.

### Weaknesses / remaining gaps

1. **Receipt hash is computed only after the fact and only locally**  
   The four-file map is sealed inside the receipt, but the hash of the receipt itself is added to `expected` only in the verification step. It is never written back into a second receipt or recorded as an immutable output of the workflow. A later observer who only has the GitHub Actions log sees the printed `remote_content_sha256`, but that value is not itself sealed into an artifact that can be independently replayed from the source commit alone.

2. **No Merkle root or single root hash**  
   The binding is a flat name→SHA-256 map. There is no tree hash that would detect an extra file appearing on the remote or a missing file that was not in the original `files` dict.

3. **`hf download` may pull more than what was just uploaded**  
   If the Space already contained other files from a previous run, `hf download` will retrieve them. The verification only checks the names that exist in `expected`. Extra remote files are silently ignored. The binding therefore proves “the four files + receipt match,” not “the Space contains only these files.”

4. **Race window**  
   Between `hf upload` and `hf download` another concurrent process (or a manual edit on the Space) could alter content. The concurrency group mitigates this for the workflow itself, but does not lock the Space against external actors who hold a write token.

5. **No binding of the Hugging Face commit SHA**  
   The receipt records the GitHub source commit and the workflow run, but does not capture the commit SHA that Hugging Face assigned to the upload. Independent verification later requires trusting that the Space head still matches the recorded hashes.

### Binding strength assessment

| Property | Achieved? |
|----------|-----------|
| Source commit → uploaded bytes | Yes (via GITHUB_SHA + local hashes) |
| Uploaded bytes ↔ remote bytes at verification time | Yes (re-download + compare) |
| Receipt is self-describing and deterministic | Yes |
| Tamper detection after the workflow ends | Partial (hashes are known, but not locked to an HF commit) |
| Detection of extra remote files | No |
| Single root hash for the entire mirror | No |

**Verdict:**  
The binding is a clear improvement over the previous version (which had none). It is sufficient for a HOLD-level mirror receipt and for detecting accidental corruption or incomplete upload. It is **not** yet a strong, long-term provenance seal that would survive later mutation of the Space or allow fully independent offline replay without trusting the Actions log.

### Smallest reversible hardening still available

1. After successful verification, write a second receipt (or append to the first) that includes the final `remote_content_sha256` map and the HF Space revision/commit if the CLI exposes it.  
2. Optionally compute a Merkle root over the sorted name→hash pairs and record that single root.  
3. Fail if the remote directory contains any file not present in `expected`.

These three changes remain low-risk and can be added on a new branch without touching secrets or triggering publication.

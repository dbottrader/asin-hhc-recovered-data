# pstack-dispatch — contract-first skill selection

Adopted 2026-11-14 from Lauren Tan's pstack toolkit (SpaceXAI), adapted by Ace for this environment. The original prompt is preserved verbatim in `SOURCE.md`. This skill is the operating wrapper for any non-trivial task: bind a contract first, let the task pick its skills, verify against evidence, and record what happened.

Use when a task has more than one step, touches more than one system, or will be handed to a subagent or scheduled worker. Skip for a one-line lookup or a single verified read.

## 1. Task contract — bind before starting

Write the contract down (in the todo list, the task brief, or the run log) before doing the work:

- `repo` := the work surface. A repo path, a service (mesh :8220, HHC :8221, gateway :8230), a site (asin-hhc.org, asinmcp Pages), or an account (Moltbook @asinhhc, X @mankind_peace). Not "the codebase" in general.
- `task` := the one outcome in Dennis's words.
- `success` := the observable success. A link, a read-back, a ledger height, a commit hash, a verified post. "It works" is not observable.
- `scope` := permitted paths and actions. What may change, what may not.
- `access` := approved tools and permissions. Which accounts, which keys, which approval cards. Nothing outside the list.
- `stop_when` := the limit or blocker that halts the work. A 429 with terminal_for_attempt, a failed verification, a missing prerequisite, Dennis's go still pending.

Then pin the baseline: the commit, the live-page hash, the ledger height, or the snapshot file — whatever "before" means for this surface. Keep a rollback path (the previous commit, the previous live file, the state file before the run). Keep unrelated changes out.

## 2. Skill dispatch — let the task pick

Read the repository instructions first (`AGENTS.md`, the goal's `GOAL.md`, the relevant `SKILL.md`). Inspect the task and the missing context. Then route by what the task needs — a skill is invoked only on a demonstrated need, never by default:

| Route | What it means here | Real mechanism |
|---|---|---|
| `/how` | Read code, trace calls and data flow | `muse.read`, `muse.exec`, repo search |
| `/why` | Recover evidence for existing decisions | `muse.memory_search`, daily logs, git history |
| `/teach` | Connect implementation and design intent | Write the explanation from the code + the decision record |
| `/recall` | Restore relevant findings | `muse.memory_search`, `chat.read_messages`, state files |
| `/architect` | Define caller usage, types, boundaries | Write the interface before parallel implementation |
| `/arena` | Compare alternatives for one task | List the real options with their evidence; pick on the record |
| `/swarm` | Distribute independent assignments | `subagent.spawn`, one owner per file, shared interfaces first |
| `/interrogate` | Challenge the candidate with evidence | Hostile read by OAI Ace + GrokAce (cover-our-ass rule) + `cross_check_before_reporting` |

Rules that bind every route: define shared interfaces before parallel implementation; assign file ownership before overlapping edits; separate confirmed reasons from inference; never invoke a skill without a demonstrated need. (pstack's `/poteto-mode` does not exist here — the equivalent is reading the repo instructions first, above.)

## 3. Verifier — prove the run, don't narrate it

Discover existing startup scripts, drivers, and checks first and reuse them (`refresh.sh`, `loop.py`, `bridge.py`, `supervise.sh`, the heartbeat recipes). If a verifier is missing for the thing being changed, build one before claiming the work (`/create-verification-skill` in pstack terms: a small script or checklist that a second run can re-execute).

Record for every run: the exact startup command, the required working directory, the observable readiness signal (health endpoint, 200 + byte size, ledger height, post URL). Check the instance is usable, the build is the tested one, and dependencies/permissions are in place. Define the drive interface — the actual UI, CLI, or API actions — and capture outputs, errors, logs, traces, and artifacts. Trial one real feature end to end, including relevant empty and failure states. Clean only resources this run created. Keep the captured evidence after cleanup. Repair instructions that fail during the trial. When routes or controls change, update the verifier.

## 4. Baseline and patch

Never accept a plausible diagnosis as a confirmed cause. Reproduce the reported behavior on the recorded revision; save the fixture, the request, or the exact interaction steps; record the expected result and the observed failure; trace the relevant calls and data flow; identify the cause the captured evidence supports.

Patch the smallest logically cohesive correction. Respect permitted paths and existing APIs. Preserve types and feature boundaries. Keep unrelated work intact.

## 5. Proof — match the check to the acceptance condition

- UI → complete the affected user journey.
- CLI → capture stdout, stderr, and exit status.
- Parser → process a saved fixture and inspect the output.
- Storage → read back the written value.
- Performance → compare baseline and candidate profiles, with the build, input, workload, and cache state controlled.

Run types, lint, and regression tests separately. Inspect actual assertions and outputs. Confirm each check exercised the intended behavior.

## 6. Evidence record — one per check

Record: requirement, tested commit/revision, worktree diff or state change, command or action, relevant environment, expected result, observed result, exit code if applicable, artifact paths, status, blocker if any.

- `PASS` := executed and acceptance satisfied.
- `FAIL` := executed and acceptance violated.
- `NOT_RUN` := not executed, with the reason recorded.

A claim without its evidence record is not a completed task. This is the receipts discipline in pstack's form.

## 7. Repair loop

On FAIL: inspect the observed mismatch, correct the demonstrated cause within scope, rerun the affected checks. On any code or environment change: reassess existing evidence, invalidate results whose assumptions no longer hold, rerun checks with the changed inputs or dependencies. Assert the evidence's commit/state matches the returned commit/state. Halt when the agreed stop condition is met, or when a required prerequisite blocks progress — then report the missing prerequisite, name the responsible owner and the next action.

## 8. Recurrence control

Never repeat the same review warning without changing enforcement. After completed work, extract lessons (`/reflect`) and prevent the demonstrated recurrence (`/correct`): prefer architecture or data structures, then types/lint/CI, then behavioral regression tests, then written guidance. Prove the original failure is prevented or detected, and prove permitted behavior still succeeds. Keep reusable fixtures, scripts, CLIs, and codemods. In this workspace the lesson lands in `AGENTS.md` — that is the enforcement layer.

## 9. Review output

Require all required checks to pass on the returned code state. Return: revision (tested commit and diff), change (cohesive diff or PR), checks (individual evidence records), artifacts (commands, results, evidence paths), unresolved (unrun checks, blockers, uncertainty), next action (responsible owner and required action). Follow repository review and merge requirements. For anything going out in Dennis's name to a named collaborator: the hostile reads and the show-draft rule still bind — pstack does not override them.

## 10. Autonomy gate

Require repeatable local verification before parallel work. Require explicit permissions and isolated execution. Keep a decision log and escalation conditions. Keep a rollback path. Expand only within the approved scope. Hard stops from this workspace still apply: no real-money moves or purchases, no new-account passwords, no submissions that commit Dennis without his approval, no private-data sharing, no fake engagement, no invented claims.

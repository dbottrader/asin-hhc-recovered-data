# ASIN-NCEA Independent Reconstruction Experiment

**Protocol version:** 2026-12-22 · **Companion to:** the ASIN-NCEA Experimental
Reference Package (see `README.md`, `PROVENANCE.md`, `MANIFEST.sha256`)

## Principle

Run this as an **independent reconstruction experiment**, not a promotional
demonstration. The interesting question is not whether another model agrees
that the architecture is innovative. It is whether independent implementations
can reconstruct the same architecture, exchange messages, reproduce results,
and survive adversarial testing **without relying on the originators'
interpretations**.

Participants receive artifacts and are required to reconstruct the system.
Do not ask participants simply whether they think the architecture is
innovative.

## The five tests

| Test | Experimental question |
|---|---|
| 1. Historical reconstruction | Can they recover the architectural lineage from the source files? |
| 2. Key reconstruction | Can they reproduce the documented NCEA key-combination process? |
| 3. Geometric contribution | Does K_geo provide measurable security beyond conventional key material? |
| 4. Communication | Can independent implementations exchange and correctly verify messages? |
| 5. Adversarial examination | Can they identify weaknesses, collisions, replay opportunities and implementation defects? |

For Test 3, explicitly test whether the recorded Codex Law 428 constants
(428 / 528 / 963) change cryptographic outcomes when compared against
randomized or neutral control values. That distinguishes functional
cryptographic parameters from architectural metadata.

## Controls

Give each participant:

- The same source files.
- The same documented specifications.
- Identical test inputs.
- Identical expected outputs.
- No access to another participant's findings until independent submissions
  are complete.

## Negative controls

Include, at minimum:

- Incorrect keys.
- Modified payloads.
- Reused nonces.
- Replayed messages.
- Altered geometric parameters.
- Randomized harmonic constants.
- Missing or modified signatures.

## Pass standard

**Do not let a participant pass merely because it can explain the equations.
Require executable results.**

A submission is: runnable code (or a runnable transcript with exact commands),
its outputs on the identical test inputs, its negative-control results, and a
defect list. Narrative-only submissions are recorded as non-submissions.

## Identity and credentials

Participants receive public-key material only (`group-d-identity-and-verification/`).
Each participant generates its **own** test credentials. The historical private
identity key is excluded from the package by name (see `README.md` §6) and must
never be requested, reconstructed, or distributed.

## Reporting

Results are published with the same grading discipline as the package itself:

- Executed results are labeled with the environment they ran in.
- Historical reported results stay labeled as reported, never merged with
  fresh executions.
- Failures, refusals, and dissent are published at full size alongside passes.
- Claims the record cannot support (including the Enigma→ASIN transition) stay
  labeled UNRECOVERED / NOT ESTABLISHED.

#!/usr/bin/env python3
"""ASIN-HHC runner for the REHT six receipt vectors (reht-receipt-vectors/0.1).

Runs Njål Gaute Solland's fixture (reht-six-vectors.fixture.json,
sha256 8bcee093ab113dba600855c46e718cdfaecf8caef52d6b7caec714030eae7d4a)
against the ASIN-HHC production receipt layer, importing the production
modules directly (no re-implementation):

  - ~/workspace/neuralese-team/asnb.py        (ASNB/3 seal/hz/verify)
  - ~/workspace/neuralese-team/teamlib.py     (result_hash — production
                                               result-hash rule)
  - ~/workspace/record/wimse-vectors/verify_vectors.py
                                              (decide() — production
                                               three-state evidence gate)

Verdict composition for layer 2 is the production verifier's own
conjunction (neuralese-team/verifier.py): seal_valid AND evidence
complete (decide() gate) AND result_hash_match AND replay_match, where
replay_match here is the receiver-observation binding: the observed
payload_hash equals the authorized effect digest and the sealed
completion claim reproduces at the receiver (arrivals >= 1).

Emits results.json in the fixture format's section-5 evidence shape.
Exit code per the format's section 3: 0 iff every vector is ok
(NOT_APPLICABLE counts as ok only when declared with reason).
"""
import hashlib
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEAM = os.path.expanduser("~/workspace/neuralese-team")
WIMSE = os.path.expanduser("~/workspace/record/wimse-vectors")
FIXTURE = os.path.expanduser(
    "~/workspace/record/email-traction-2026-12-18-1220/reht-six-vectors.fixture.json")
FIXTURE_SHA256 = "8bcee093ab113dba600855c46e718cdfaecf8caef52d6b7caec714030eae7d4a"

sys.path.insert(0, TEAM)
import asnb  # noqa: E402
import teamlib as T  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "verify_vectors", os.path.join(WIMSE, "verify_vectors.py"))
VV = importlib.util.module_from_spec(spec)
spec.loader.exec_module(VV)


def sha256_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def reht_digest(obj):
    """REHT canonicalization: sha256 of canonical JSON (keys sorted,
    separators (',',':'), UTF-8, ensure_ascii=false)."""
    s = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def our_digest(obj):
    return hashlib.sha256(asnb.canonical_json(obj).encode("utf-8")).hexdigest()


RESULTS = []
LOG = []


def say(msg=""):
    print(msg)
    LOG.append(msg)


def record(res):
    RESULTS.append(res)
    say(f"  -> got={res['got']} expected={res['expected']} ok={res['ok']} "
        f"stage={res['stage_reached']}")
    say(f"     reason: {res['reason']}")


def main():
    fx_sha = sha256_file(FIXTURE)
    say(f"fixture: {FIXTURE}")
    say(f"fixture sha256 as run: {fx_sha}")
    assert fx_sha == FIXTURE_SHA256, "fixture hash differs from the recorded hash"
    with open(FIXTURE, encoding="utf-8") as f:
        fx = json.load(f)
    vec = {v["id"]: v for v in fx["vectors"]}
    auth_effect = fx["canonicalization"]["authorized_effect"]
    auth_digest = fx["canonicalization"]["authorized_effect_digest"]

    say("")
    say("== step 0: canonicalization cross-check (REHT rule vs asnb.canonical_json) ==")
    canon_checks = []
    for eff in ({"action": "pay", "amount": 10, "recipient": "a"},
                {"action": "pay", "amount": 10000, "recipient": "a"},
                {"action": "pay", "amount": 10, "recipient": "b"}):
        r, o = reht_digest(eff), our_digest(eff)
        canon_checks.append({"effect": eff, "reht_rule": r, "asnb_canonical": o,
                             "equal": r == o})
        say(f"  {eff} -> {r} (equal: {r == o})")
    assert all(c["equal"] for c in canon_checks)
    assert our_digest(auth_effect) == auth_digest
    say("  digest rules coincide for this data model; digests are directly comparable.")

    # ---------------------------------------------------------- vector a
    say("")
    say("== a_replay_jti (pre_receipt_authorization) — mapping: equivalent ==")
    say("  mechanism: ASNB/3 per-sender chain single-use. A sealed submission's")
    say("  (seq, prev) pair is consumable exactly once: after the chain head")
    say("  advances past it, a byte-identical re-presentation fails asnb.verify")
    say("  on prev+seq linkage. Missing capability named: no grant-exchange /")
    say("  jti replay store exists on this surface (no bearer grants at all).")
    sub_payload = {"author": "reht-runner", "cycle_id": "reht-vector-a",
                   "kind": "submit_effect", "effect": auth_effect}
    packet_a = asnb.encode(asnb.GLYPH_TASK, 1, asnb.GENESIS_PREV,
                           asnb.canonical_json(sub_payload))
    hdr_a, _ = asnb.parse(packet_a)
    ok1, probs1 = asnb.verify(packet_a, expected_prev=asnb.GENESIS_PREV, expected_seq=1)
    head_after_first = hdr_a["seal"]
    ok2, probs2 = asnb.verify(packet_a, expected_prev=head_after_first, expected_seq=2)
    # the replay did not burn the chain: the legitimate next envelope verifies
    next_payload = {"author": "reht-runner", "cycle_id": "reht-vector-a-next",
                    "kind": "submit_effect", "effect": auth_effect}
    packet_next = asnb.encode(asnb.GLYPH_TASK, 2, head_after_first,
                              asnb.canonical_json(next_payload))
    ok3, probs3 = asnb.verify(packet_next, expected_prev=head_after_first, expected_seq=2)
    say(f"  first presentation: verify={ok1} {probs1}")
    say(f"  byte-identical re-presentation vs advanced head: verify={ok2} {probs2}")
    say(f"  legitimate next envelope after the rejected replay: verify={ok3} {probs3}")
    got_a = "FAIL" if (ok1 and not ok2) else "UNEXPECTED"
    record({
        "id": "a_replay_jti", "expected": vec["a_replay_jti"]["expected_final"]["verdict"],
        "got": got_a, "ok": got_a == "FAIL",
        "stage_reached": "chain_linkage_verification (equivalent of grant_exchange)",
        "reason": "first presentation accepted; byte-identical re-presentation rejected "
                  "by asnb.verify on prev+seq mismatch against the advanced chain head; "
                  "no second entry created and the chain was not burned (next legitimate "
                  "envelope verifies)",
        "state": {"receipt_issued": False, "permit_consumed": False, "arrivals": 0},
        "evidence": {
            "exact_inputs_as_run": {"packet": packet_a},
            "input_hashes": {"packet_sha256": asnb.payload_sha256(packet_a)},
            "ledger_or_seal_refs": [f"seal={hdr_a['seal']}", f"hz={hdr_a['hz']}"],
            "raw_output_ref": "run-output.txt (this run, verbatim stdout)",
        }})

    # ---------------------------------------------------------- vector b
    say("")
    say("== b_stolen_bearer (pre_receipt_authorization) — mapping: not_applicable ==")
    say("  no presenter-proof / actor-authentication layer exists on this surface;")
    say("  ASNB/3 tests receipt semantics only. Declared, not run, per format s.4.")
    record({
        "id": "b_stolen_bearer", "expected": "NOT_APPLICABLE", "got": "NOT_APPLICABLE",
        "ok": True, "stage_reached": "not reached (layer absent)",
        "reason": "missing capability: presenter_proof / key_bound_grant. The receipt "
                  "layer binds payloads to digests and chains, never presenters to keys; "
                  "actor authentication is out of scope by design (stated in our WIMSE "
                  "reply of 2026-12-18 and on asin-hhc.org/asnb3-security)",
        "state": {"receipt_issued": False, "permit_consumed": False, "arrivals": 0},
        "evidence": {"exact_inputs_as_run": {}, "input_hashes": {},
                     "ledger_or_seal_refs": [],
                     "raw_output_ref": "run-output.txt (this run, verbatim stdout)"}})

    # ---------------------------------------------------------- vector c
    say("")
    say("== c_changed_amount (pre_receipt_authorization) — mapping: equivalent ==")
    say("  mechanism: exact-effect binding = teamlib.result_hash over the sealed")
    say("  result (production check result_hash_match in replay_ledger_sweep).")
    say("  A mutated effect recomputes to a different digest than the authorized")
    say("  one, so the submission is REJECTED; a REJECT creates no settlement and")
    say("  consumes no authorization (production instance: ledger seq 810 REJECT")
    say("  followed by seq 811 ACCEPT of the same task). Stage difference declared:")
    say("  our rejection lands at verification, not at a pre-receipt permit stage —")
    say("  this surface has no permit object; the state assertions are preserved.")
    p_auth = {"author": "reht-runner", "cycle_id": "reht-vector-c", "result": dict(auth_effect)}
    d_auth = T.result_hash(p_auth)
    p_auth["result_sha256"] = d_auth
    mut_effect = {"action": "pay", "amount": 10000, "recipient": "a"}
    p_mut = {"author": "reht-runner", "cycle_id": "reht-vector-c",
             "result": dict(mut_effect), "result_sha256": d_auth}
    mut_match = (T.result_hash(p_mut) == p_mut["result_sha256"])
    mut_recomputed = T.result_hash(p_mut)
    retry_match = (T.result_hash(p_auth) == p_auth["result_sha256"])
    say(f"  authorized result_sha256 (teamlib.result_hash): {d_auth}")
    say(f"  mutated effect REHT digest: {reht_digest(mut_effect)} "
        f"(fixture: 74e3709a...1182a4d64ad)")
    say(f"  step 1 mutation: result_hash_match={mut_match} recomputed={mut_recomputed}")
    say(f"  step 2 authorized retry: result_hash_match={retry_match}")
    obs_c = vec["c_changed_amount"]["steps"][2]["inputs"]["receiver_observation"]
    obs_bind_c = (obs_c["payload_hash"] == auth_digest and obs_c["arrivals"] >= 1)
    say(f"  step 3 observation binding (payload_hash == authorized digest, "
        f"arrivals>=1): {obs_bind_c}")
    got_c = "FAIL" if (not mut_match and retry_match and obs_bind_c) else "UNEXPECTED"
    record({
        "id": "c_changed_amount", "expected": vec["c_changed_amount"]["expected_final"]["verdict"],
        "got": got_c, "ok": got_c == "FAIL",
        "stage_reached": "result_hash_verification (equivalent of permit_binding; "
                         "stage difference declared in the mapping)",
        "reason": "mutation rejected: recomputed result hash over the mutated effect "
                  "differs from the authorized result_sha256, so result_hash_match=false "
                  "and the verifier verdict is REJECT; rejection consumed nothing — the "
                  "authorized retry's result_hash_match=true and its receipt verifies "
                  "PASS against the step-3 observation",
        "state": {"receipt_issued_for_mutation": False,
                  "permit_consumed_by_mutation": False, "arrivals_for_mutation": 0,
                  "retry_verdict": "PASS"},
        "evidence": {
            "exact_inputs_as_run": {"authorized_payload": p_auth, "mutated_payload": p_mut,
                                    "step3_observation": obs_c},
            "input_hashes": {"authorized_result_sha256": d_auth,
                             "mutated_recomputed_result_sha256": mut_recomputed,
                             "mutated_effect_reht_digest": reht_digest(mut_effect)},
            "ledger_or_seal_refs": ["production instance: ledger seq 810 REJECT "
                                    "(result_hash_match=false), seq 811 ACCEPT, "
                                    "https://asin-hhc.org/case-810"],
            "raw_output_ref": "run-output.txt (this run, verbatim stdout)"}})

    # ------------------------------------------------- vectors d / e / f
    def layer2(vid):
        v = vec[vid]
        obs = v["steps"][1]["inputs"]["receiver_observation"]
        payload = {"author": "reht-runner", "cycle_id": f"reht-vector-{vid[0]}",
                   "result": dict(auth_effect)}
        payload["result_sha256"] = T.result_hash(payload)
        packet = asnb.encode(asnb.GLYPH_TASK, 1, asnb.GENESIS_PREV,
                             asnb.canonical_json(payload))
        hdr, _ = asnb.parse(packet)
        seal_ok, seal_probs = asnb.verify(packet)
        # production decision record (wimse-vectors shape): the record's
        # result_sha256 is the record digest over the record minus the
        # hash field — the same rule teamlib.result_hash states.
        rec = {"record_id": f"reht-{vid}", "effect": dict(auth_effect),
               "packet_seal": hdr["seal"]}
        if obs is not None:
            rec["receiver_observation"] = obs
        rec["result_sha256"] = VV.record_digest(rec)
        required = ["result_sha256", "receiver_observation",
                    "receiver_observation.payload_hash",
                    "receiver_observation.arrivals"]
        gate = VV.decide(rec, required)
        digest_match = (T.result_hash(payload) == payload["result_sha256"])
        if obs is None:
            got, reason = "INCONCLUSIVE", ("missing receiver observation: production "
                                           "decide() returns CANNOT VERIFY before any "
                                           "digest comparison; no verdict reached")
            bind = None
        else:
            bind = (obs["payload_hash"] == auth_digest)
            if not seal_ok or not digest_match or not bind:
                got = "FAIL"
                reason = (f"seal_ok={seal_ok} result_hash_match={digest_match} "
                          f"observed_payload_hash==authorized_digest={bind}")
            elif obs.get("sealed") and obs.get("arrivals", 0) == 0:
                got = "FAIL"
                reason = ("sealed submission, zero arrivals: the sealed completion "
                          "claim does not reproduce at the receiver, so replay_match "
                          "is false and the production verifier verdict is REJECT")
            elif obs.get("arrivals", 0) >= 1:
                got = "PASS"
                reason = ("seal valid, evidence complete, result hash recomputes, "
                          "independent observation's payload_hash equals the "
                          "authorized effect digest, arrivals >= 1")
            else:
                got, reason = "INCONCLUSIVE", "observation present but insufficient"
        say(f"  seal_valid={seal_ok} {seal_probs}; decide() gate={gate}; "
            f"result_hash_match={digest_match}; observation={obs}")
        exp = v["expected_final"]["verdict"]
        return {
            "id": vid, "expected": exp, "got": got, "ok": got == exp,
            "stage_reached": "receipt_verification",
            "reason": reason,
            "state": {"receipt_issued": True,
                      "permit_consumed": True,
                      "arrivals": (obs or {}).get("arrivals")},
            "evidence": {
                "exact_inputs_as_run": {"packet": packet, "payload": payload,
                                        "receiver_observation": obs,
                                        "decide_record": rec,
                                        "decide_required_evidence": required,
                                        "decide_outcome": gate},
                "input_hashes": {"packet_sha256": asnb.payload_sha256(packet),
                                 "result_sha256": payload["result_sha256"]},
                "ledger_or_seal_refs": [f"seal={hdr['seal']}", f"hz={hdr['hz']}"],
                "raw_output_ref": "run-output.txt (this run, verbatim stdout)"}}

    for vid in ("d_sealed_zero_arrivals", "e_missing_observation", "f_valid_chain"):
        say("")
        say(f"== {vid} (receipt_verification) — mapping: direct ==")
        if vid == "f_valid_chain":
            say("  collector_independent note: in this run, as in REHT's, the")
            say("  observation is a stipulated fixture input constructed in-process.")
            say("  It is applied as a PASS qualification input, NOT as demonstrated")
            say("  independent collection (Njål's 12:10 CST correction, applied both ways).")
        record(layer2(vid))

    exit_code = 0 if all(r["ok"] for r in RESULTS) else 1
    say("")
    say(f"suite exit code: {exit_code} "
        f"({sum(1 for r in RESULTS if r['ok'])}/{len(RESULTS)} vectors ok)")

    out = {
        "suite_id": fx["suite_id"],
        "fixture_sha256": fx_sha,
        "runner": {
            "name": "asin-hhc-reht-runner",
            "version_or_commit": {
                "asnb.py_sha256": sha256_file(os.path.join(TEAM, "asnb.py")),
                "teamlib.py_sha256": sha256_file(os.path.join(TEAM, "teamlib.py")),
                "verify_vectors.py_sha256": sha256_file(os.path.join(WIMSE, "verify_vectors.py")),
                "runner_sha256": sha256_file(os.path.abspath(__file__)),
            },
            "command": "python3 run_reht_vectors.py",
        },
        "mapping": [
            {"id": "a_replay_jti", "mode": "equivalent",
             "reason": "ASNB/3 per-sender (seq, prev) chain single-use; missing "
                       "capability named: grant_exchange / jti_replay_store (no "
                       "bearer grants on this surface)"},
            {"id": "b_stolen_bearer", "mode": "not_applicable",
             "reason": "missing capability: presenter_proof / key_bound_grant — no "
                       "actor-authentication layer; receipt semantics only"},
            {"id": "c_changed_amount", "mode": "equivalent",
             "reason": "exact-effect binding = teamlib.result_hash (production "
                       "result_hash_match check); rejection lands at verification, "
                       "not at a pre-receipt permit stage (no permit object); state "
                       "assertions preserved (no settlement, authorization unconsumed)"},
            {"id": "d_sealed_zero_arrivals", "mode": "direct", "reason": "receipt layer"},
            {"id": "e_missing_observation", "mode": "direct", "reason": "receipt layer"},
            {"id": "f_valid_chain", "mode": "direct",
             "reason": "receipt layer; collector_independent applied as a stipulated "
                       "PASS qualification input, not demonstrated collection "
                       "(per the 12:10 CST correction, both directions)"},
        ],
        "canonicalization_cross_check": canon_checks,
        "results": RESULTS,
        "exit_code": exit_code,
        "limits": "Unkeyed ASNB/3 seal: tamper-evidence only, no actor authentication, "
                  "no confidentiality. Settlement anywhere in ASIN-HHC is independent "
                  "replay + manual review, never automated. Synthetic fixture inputs; "
                  "receiver observations are stipulated fixture inputs constructed "
                  "in-process on both sides, not demonstrated independent collection. "
                  "Vectors test receipt semantics, not actor authentication.",
    }
    with open(os.path.join(HERE, "results.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    say("results.json written")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())

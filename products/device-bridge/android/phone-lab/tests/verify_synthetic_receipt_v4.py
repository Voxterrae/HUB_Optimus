#!/usr/bin/env python3
"""Verify voluntarily shared LAB v4 receipts; checksum only, not device attestation."""

import hashlib
import json
import pathlib
import sys

JSON_NAMES = {"json_false", "json_zero", "json_unavailable", "json_invalid_rejected",
              "json_duplicate_rejected"}
QUALITY = ("qwen_integer_42_1t", "qwen_spanish_word_1t", "qwen_instruction_1t")
PROFILES = ((4, 4), (6, 4), (6, 6), (8, 4), (8, 8))
SCHEDULE_ID = "rotate-abcde-v1"
MODEL = "85e4a5b7b8ef0e48af0e8658f5aaab9c2324c76c1641493f4d1e25fce54b18b9"
RATES = {"prefill_millitokens_per_s": ("prompt_tokens", "prefill_ms"),
         "generation_millitokens_per_s": ("generated_tokens", "generation_ms"),
         "total_millitokens_per_s": ("generated_tokens", "total_ms")}
MEDIANS = {"prefill_ms", "generation_ms", "total_ms"} | set(RATES)
METRICS = {"stop_reason", "prompt_tokens", "generated_tokens", "load_ms", "prepare_ms",
           "prefill_ms", "generation_ms", "total_ms"} | set(RATES)
THERMAL = {"thermal_before", "thermal_after", "thermal_peak_observed"}
RUN_FIELDS = {"state", "reason", "batch_threads", "generation_threads", "block", "ordinal"}
SKIPS = {"MODEL_MISSING", "GUARD", "MODEL_INVALID", "OPT_OUT", "BASELINE_OR_PREVIOUS_FAIL"}
PAYLOAD_FIELDS = {"schema", "app_version", "version_code", "biometric_gate", "model_sha256",
                  "schedule_id", "high_opt_in", "profile_8_4_opt_in", "profile_8_8_opt_in",
                  "checks", "runs", "profile_medians", "passed", "failed", "skipped", "total"}


def reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(_value):
    raise ValueError("nonfinite JSON value")


def _parse(raw):
    try:
        return json.loads(raw, object_pairs_hook=reject_duplicate_keys,
                          parse_constant=_reject_constant)
    except RecursionError as exc:
        raise ValueError("JSON too deeply nested") from exc


def _exact_object(value, keys, label):
    if not isinstance(value, dict) or set(value) != keys:
        raise ValueError("unexpected " + label)


def _schedule():
    """Expected identity and ordinal of every slot, including planned opt-outs."""
    slots = [(name, 1, 1, 0, ordinal) for ordinal, name in enumerate(QUALITY, 1)]
    for block in (1, 2, 3):
        order = PROFILES[block - 1:] + PROFILES[:block - 1]
        for batch, generation in order:
            slots.append((f"qwen_parte_b{batch}_g{generation}_r{block}",
                          batch, generation, block, len(slots) + 1))
    return slots


def _validate_trial(trial, batch, generation, block, ordinal):
    if not isinstance(trial, dict) or not RUN_FIELDS <= trial.keys():
        raise ValueError("unexpected trial")
    for field, expected in (("batch_threads", batch), ("generation_threads", generation),
                            ("block", block), ("ordinal", ordinal)):
        if type(trial[field]) is not int or trial[field] != expected:
            raise ValueError("wrong trial identity: " + field)
    state, reason = trial["state"], trial["reason"]
    if not isinstance(state, str) or not isinstance(reason, str):
        raise ValueError("trial state or reason")
    if state == "SKIPPED":
        _exact_object(trial, RUN_FIELDS, "skip")
        if reason not in SKIPS:
            raise ValueError("skip reason")
    elif state == "FAIL" and reason == "ERROR":
        _exact_object(trial, RUN_FIELDS, "error")
    elif state in {"PASS", "FAIL"}:
        _exact_object(trial, RUN_FIELDS | {"metrics"} | THERMAL, "measured trial")
        m = trial["metrics"]
        _exact_object(m, METRICS, "metrics")
        if (reason not in {"EOG", "TOKEN_LIMIT"} or m["stop_reason"] != reason
                or (state == "PASS" and reason != "EOG")):
            raise ValueError("stop reason")
        thermal_limit = 1 if max(batch, generation) > 4 else 2
        for key in THERMAL:
            if type(trial[key]) is not int or not 0 <= trial[key] < thermal_limit:
                raise ValueError("thermal guard")
        if trial["thermal_peak_observed"] < max(trial["thermal_before"], trial["thermal_after"]):
            raise ValueError("thermal peak")
        for key in METRICS - {"stop_reason"} - set(RATES):
            if type(m[key]) is not int or not 0 <= m[key] <= 180000:
                raise ValueError("metric")
        if not 1 <= m["prompt_tokens"] <= 512 or m["generated_tokens"] > 64:
            raise ValueError("tokens")
        for key, (tokens, ms) in RATES.items():
            expected = m[tokens] * 1000000 // m[ms] if m[ms] > 0 else -1
            if type(m[key]) is not int or m[key] != expected:
                raise ValueError("rate")
    else:
        raise ValueError("state")


def verify(raw: bytes) -> dict:
    if not isinstance(raw, bytes) or len(raw) > 16384:
        raise ValueError("receipt type or size")
    envelope = _parse(raw)
    _exact_object(envelope, {"payload_json", "payload_sha256", "integrity_note"}, "envelope")
    if envelope["integrity_note"] != "checksum_only_not_signed":
        raise ValueError("integrity note")
    payload = envelope["payload_json"]
    if not isinstance(payload, str) or hashlib.sha256(payload.encode()).hexdigest() != envelope["payload_sha256"]:
        raise ValueError("checksum mismatch")
    p = _parse(payload)
    _exact_object(p, PAYLOAD_FIELDS, "payload")
    if ((p["schema"], p["app_version"], p["biometric_gate"], p["model_sha256"], p["schedule_id"])
            != ("optimus.lab.synthetic.v4", "0.2.7-lab", "ANDROID_STRONG_CALLBACK", MODEL, SCHEDULE_ID)
            or type(p["version_code"]) is not int or p["version_code"] != 9
            or type(p["total"]) is not int or p["total"] != 23):
        raise ValueError("wrong contract")
    high, d, e = p["high_opt_in"], p["profile_8_4_opt_in"], p["profile_8_8_opt_in"]
    if any(type(flag) is not bool for flag in (high, d, e)) or ((d or e) and not high):
        raise ValueError("invalid opt-ins")
    selected = {(4, 4)}
    if high:
        selected.update(((6, 4), (6, 6)))
    if d:
        selected.add((8, 4))
    if e:
        selected.add((8, 8))

    checks, runs = p["checks"], p["runs"]
    _exact_object(checks, JSON_NAMES, "checks")
    if any(not isinstance(value, str) or value not in {"PASS", "FAIL"}
           for value in checks.values()):
        raise ValueError("check result")
    slots = _schedule()
    _exact_object(runs, {name for name, *_ in slots}, "runs")
    states = list(checks.values())
    prior = all(state == "PASS" for state in states)
    successful = {pair: [] for pair in PROFILES}
    for name, batch, generation, block, ordinal in slots:
        trial = runs[name]
        _validate_trial(trial, batch, generation, block, ordinal)
        state, reason = trial["state"], trial["reason"]
        if block == 0 or (batch, generation) in selected:
            if reason == "OPT_OUT":
                raise ValueError("selected slot cannot opt out")
            if not prior and state != "SKIPPED":
                raise ValueError("preceding trial or check")
            prior = state == "PASS"
            if block and prior:
                successful[(batch, generation)].append(trial["metrics"])
        elif state != "SKIPPED" or reason != "OPT_OUT":
            raise ValueError("unselected slot must opt out")
        states.append(state)

    medians = p["profile_medians"]
    _exact_object(medians, {f"b{b}_g{g}" for b, g in PROFILES}, "profile medians")
    for (batch, generation), passed in successful.items():
        expected = {"samples": len(passed)}
        if len(passed) == 3:
            for key in MEDIANS:
                values = [value[key] for value in passed]
                expected[key] = sorted(values)[1] if min(values) >= 0 else -1
        actual = medians[f"b{batch}_g{generation}"]
        _exact_object(actual, set(expected), "profile median")
        if any(type(value) is not int for value in actual.values()) or actual != expected:
            raise ValueError("median")
    for label, status in (("passed", "PASS"), ("failed", "FAIL"), ("skipped", "SKIPPED")):
        if type(p[label]) is not int or p[label] != states.count(status):
            raise ValueError("count mismatch")
    return {"schema": p["schema"], "schedule_id": SCHEDULE_ID, "total": p["total"],
            "high_opt_in": high, "profile_8_4_opt_in": d, "profile_8_8_opt_in": e,
            "passed": p["passed"], "failed": p["failed"], "skipped": p["skipped"],
            "checks": checks, "runs": runs, "profile_medians": medians,
            "integrity": "checksum_only_not_signed"}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: verify_synthetic_receipt_v4.py exported.json")
    try:
        print(json.dumps(verify(pathlib.Path(sys.argv[1]).read_bytes()), indent=2))
    except (ValueError, OSError) as exc:
        raise SystemExit("REJECTED: " + str(exc))

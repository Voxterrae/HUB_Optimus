"""Contract tests for the isolated v4 split-thread benchmark receipt."""
import hashlib
import json
import unittest

from verify_synthetic_receipt_v4 import verify

MODEL = "85e4a5b7b8ef0e48af0e8658f5aaab9c2324c76c1641493f4d1e25fce54b18b9"
PAIRS = ((4, 4), (6, 4), (6, 6), (8, 4), (8, 8))
QUALITY = ("qwen_integer_42_1t", "qwen_spanish_word_1t", "qwen_instruction_1t")
CHECKS = ("json_false", "json_zero", "json_unavailable", "json_invalid_rejected",
          "json_duplicate_rejected")
RATE_KEYS = ("prefill_millitokens_per_s", "generation_millitokens_per_s",
             "total_millitokens_per_s")
MEDIAN_KEYS = ("prefill_ms", "generation_ms", "total_ms", *RATE_KEYS)


def schedule():
    records = [(key, 1, 1, 0, ordinal) for ordinal, key in enumerate(QUALITY, 1)]
    for block in (1, 2, 3):
        order = PAIRS[block-1:] + PAIRS[:block-1]
        for batch, generation in order:
            records.append((f"qwen_parte_b{batch}_g{generation}_r{block}",
                            batch, generation, block, len(records)+1))
    return records


def metrics(p=70, g=6, prefill=700, generation=300, total=1120):
    return {"stop_reason": "EOG", "prompt_tokens": p, "generated_tokens": g,
            "load_ms": 100, "prepare_ms": 20, "prefill_ms": prefill,
            "generation_ms": generation, "total_ms": total,
            RATE_KEYS[0]: p*1000000//prefill if prefill else -1,
            RATE_KEYS[1]: g*1000000//generation if generation else -1,
            RATE_KEYS[2]: g*1000000//total if total else -1}


def trial(batch, generation, block, ordinal, state="PASS", reason="EOG"):
    t = dict(state=state, reason=reason, batch_threads=batch,
             generation_threads=generation, block=block, ordinal=ordinal)
    if state == "PASS" or (state == "FAIL" and reason != "ERROR"):
        t.update(metrics=metrics(), thermal_before=0, thermal_after=0,
                 thermal_peak_observed=0)
        t["metrics"]["stop_reason"] = reason
    return t


def expected_medians(runs):
    medians = {}
    for batch, generation in PAIRS:
        vals = [runs[f"qwen_parte_b{batch}_g{generation}_r{r}"]["metrics"]
                for r in (1, 2, 3)
                if runs[f"qwen_parte_b{batch}_g{generation}_r{r}"]["state"] == "PASS"]
        summary = {"samples": len(vals)}
        if len(vals) == 3:
            for key in MEDIAN_KEYS:
                values = [v[key] for v in vals]
                summary[key] = sorted(values)[1] if min(values) >= 0 else -1
        medians[f"b{batch}_g{generation}"] = summary
    return medians


def recount(payload):
    states = list(payload["checks"].values()) + [t["state"] for t in payload["runs"].values()]
    payload.update({key: states.count(state)
                    for key, state in (("passed", "PASS"), ("failed", "FAIL"), ("skipped", "SKIPPED"))})
    payload["profile_medians"] = expected_medians(payload["runs"])
    return payload


def fixture(high=True, d=True, e=True):
    selected = {(4, 4), *((6, 4), (6, 6))} if high else {(4, 4)}
    if d:
        selected.add((8, 4))
    if e:
        selected.add((8, 8))
    runs = {}
    for key, b, g, block, ordinal in schedule():
        yes = block == 0 or (b, g) in selected
        runs[key] = trial(b, g, block, ordinal, "PASS" if yes else "SKIPPED",
                          "EOG" if yes else "OPT_OUT")
    return recount(dict(schema="optimus.lab.synthetic.v4", app_version="0.2.7-lab",
                        version_code=9, biometric_gate="ANDROID_STRONG_CALLBACK",
                        model_sha256=MODEL, schedule_id="rotate-abcde-v1", high_opt_in=high,
                        profile_8_4_opt_in=d, profile_8_8_opt_in=e,
                        checks={key: "PASS" for key in CHECKS}, runs=runs, total=23))


def to_skip(t, reason):
    for k in ("metrics", "thermal_before", "thermal_after", "thermal_peak_observed"):
        t.pop(k, None)
    t.update(state="SKIPPED", reason=reason)


def stop_from(payload, ordinal, reason="GUARD"):
    for t in payload["runs"].values():
        if t["ordinal"] >= ordinal and t["reason"] != "OPT_OUT":
            to_skip(t, reason)
    return recount(payload)


def pack(payload):
    body = json.dumps(payload, separators=(",", ":"), ensure_ascii=True)
    return pack_body(body)


def pack_body(body):
    return json.dumps(dict(payload_json=body, payload_sha256=hashlib.sha256(body.encode()).hexdigest(),
                           integrity_note="checksum_only_not_signed")).encode()


class ReceiptV4Tests(unittest.TestCase):
    def assert_rejected(self, payload):
        with self.assertRaises(ValueError):
            verify(pack(payload))

    def test_full_fixture_and_exact_denominators(self):
        p = fixture()
        raw = pack(p)
        self.assertLessEqual(len(raw), 16384)
        result = verify(raw)
        self.assertEqual((result["passed"], result["failed"], result["skipped"], result["total"]),
                         (23, 0, 0, 23))

    def test_non_opted_high_profiles_do_not_break_later_baselines(self):
        p = fixture(False, False, False)
        result = verify(pack(p))
        self.assertEqual((result["passed"], result["failed"], result["skipped"]), (11, 0, 12))
        self.assertEqual(result["profile_medians"]["b4_g4"]["samples"], 3)

    def test_independent_optional_profiles(self):
        for d, e in ((True, False), (False, True), (False, False)):
            with self.subTest(d=d, e=e):
                p = fixture(True, d, e)
                result = verify(pack(p))
                self.assertEqual(result["passed"], 17 + 3*int(d) + 3*int(e))

    def test_optional_requires_high(self):
        self.assert_rejected(fixture(False, True, False))
        self.assert_rejected(fixture(False, False, True))

    def test_actual_opt_out_must_match_selection(self):
        p = fixture(True, False, False)
        to_skip(p["runs"]["qwen_parte_b6_g4_r1"], "OPT_OUT")
        self.assert_rejected(recount(p))
        p = fixture(False, False, False)
        p["runs"]["qwen_parte_b6_g4_r1"] = trial(6, 4, 1, 5)
        self.assert_rejected(recount(p))

    def test_baseline_and_quality_cannot_opt_out(self):
        for key in ("qwen_parte_b4_g4_r1", QUALITY[0]):
            p = fixture()
            to_skip(p["runs"][key], "OPT_OUT")
            self.assert_rejected(recount(p))

    def test_profile_execution_order_is_checked_in_rotated_blocks(self):
        p = fixture()
        # In block two, 4/4 occurs last; swapping the counters is invalid.
        key1, key2 = "qwen_parte_b4_g4_r2", "qwen_parte_b6_g4_r2"
        p["runs"][key1]["ordinal"], p["runs"][key2]["ordinal"] = (
            p["runs"][key2]["ordinal"], p["runs"][key1]["ordinal"])
        self.assert_rejected(p)

    def test_quality_and_selected_failure_abort_chain(self):
        p = stop_from(fixture(), 3)
        p["runs"][QUALITY[2]] = trial(1, 1, 0, 3, "FAIL", "ERROR")
        result = verify(pack(recount(p)))
        self.assertEqual(result["failed"], 1)
        p["runs"]["qwen_parte_b4_g4_r1"] = trial(4, 4, 1, 4)
        self.assert_rejected(recount(p))
        p = stop_from(fixture(), 5)
        p["runs"]["qwen_parte_b6_g4_r1"] = trial(6, 4, 1, 5, "FAIL", "ERROR")
        self.assertEqual(verify(pack(recount(p)))["failed"], 1)
        p["runs"]["qwen_parte_b6_g6_r1"] = trial(6, 6, 1, 6)
        self.assert_rejected(recount(p))

    def test_selected_skip_aborts_chain(self):
        p = stop_from(fixture(), 7)
        self.assertEqual(verify(pack(p))["skipped"], 12)
        p["runs"]["qwen_parte_b4_g4_r2"] = trial(4, 4, 2, 13)
        self.assert_rejected(recount(p))

    def test_failed_json_gates_all_quality_trials(self):
        p = fixture()
        p["checks"][CHECKS[0]] = "FAIL"
        self.assert_rejected(recount(p))
        result = verify(pack(stop_from(p, 1)))
        self.assertEqual((result["failed"], result["skipped"]), (1, 18))

    def test_any_phase_above_four_requires_thermal_none(self):
        for key in ("qwen_parte_b6_g4_r1", "qwen_parte_b8_g4_r1",
                    "qwen_parte_b6_g6_r1", "qwen_parte_b8_g8_r1"):
            with self.subTest(key=key):
                p = fixture()
                p["runs"][key].update(thermal_before=1, thermal_peak_observed=1)
                self.assert_rejected(p)

    def test_standard_thermal_and_observed_peak_boundaries(self):
        p = fixture()
        p["runs"]["qwen_parte_b4_g4_r1"].update(thermal_after=1, thermal_peak_observed=1)
        self.assertEqual(verify(pack(p))["passed"], 23)
        p["runs"]["qwen_parte_b4_g4_r1"]["thermal_peak_observed"] = 0
        self.assert_rejected(p)
        p["runs"]["qwen_parte_b4_g4_r1"].update(thermal_after=2, thermal_peak_observed=2)
        self.assert_rejected(p)

    def test_metrics_and_medians_exact_and_no_divide_by_zero(self):
        p = fixture()
        t = p["runs"]["qwen_parte_b4_g4_r1"]
        t["metrics"] = metrics(prefill=0)
        p = recount(p)
        self.assertEqual(verify(pack(p))["profile_medians"]["b4_g4"][RATE_KEYS[0]], -1)
        t["metrics"][RATE_KEYS[0]] = 0
        self.assert_rejected(recount(p))

    def test_median_changed_without_trials_is_rejected(self):
        p = fixture()
        p["profile_medians"]["b6_g4"]["total_ms"] += 1
        self.assert_rejected(p)

    def test_partial_profile_is_samples_only(self):
        p = stop_from(fixture(), 13)
        self.assertEqual(verify(pack(p))["profile_medians"]["b4_g4"], {"samples": 1})
        p["profile_medians"]["b4_g4"]["total_ms"] = 1120
        self.assert_rejected(p)

    def test_strict_types_not_boolean_or_float(self):
        for key, val in (("version_code", 9.0), ("total", 23.0), ("high_opt_in", 1),
                         ("profile_8_4_opt_in", "true"), ("profile_8_8_opt_in", None)):
            p = fixture()
            p[key] = val
            self.assert_rejected(p)
        for key, val in (("generation_threads", 4.0), ("block", True), ("ordinal", 4.0)):
            p = fixture()
            p["runs"]["qwen_parte_b4_g4_r1"][key] = val
            self.assert_rejected(p)
        p = fixture()
        p["runs"]["qwen_parte_b4_g4_r1"]["metrics"]["prompt_tokens"] = True
        self.assert_rejected(p)
        p = fixture()
        p["profile_medians"]["b4_g4"]["samples"] = 3.0
        self.assert_rejected(p)

    def test_duplicate_keys_envelope_payload_nested(self):
        p = fixture()
        raw = pack(p).decode()
        with self.assertRaises(ValueError):
            verify(raw.replace('"integrity_note": "checksum_only_not_signed"',
                               '"integrity_note":"checksum_only_not_signed","integrity_note":"checksum_only_not_signed"').encode())
        body = json.dumps(p, separators=(",", ":"))
        for old, new in (('"total":23', '"total":23,"total":23'),
                         ('"prompt_tokens":70', '"prompt_tokens":70,"prompt_tokens":70')):
            with self.subTest(old=old), self.assertRaises(ValueError):
                verify(pack_body(body.replace(old, new, 1)))

    def test_malformed_and_extra_fields(self):
        for raw in (b"[]", b"42", b"null", b"{", b"\xff", b" " * 16385,
                    pack_body("[]"), pack_body("null"), pack_body("{"),
                    b'{"payload_json":1,"payload_sha256":"x","integrity_note":"checksum_only_not_signed"}'):
            with self.subTest(raw=raw[:16]), self.assertRaises(ValueError):
                verify(raw)
        for key, val in (("runs", []), ("checks", []), ("profile_medians", [])):
            p = fixture()
            p[key] = val
            self.assert_rejected(p)
        p = fixture()
        p["runs"][QUALITY[0]] = []
        self.assert_rejected(p)
        p = fixture()
        p["runs"][QUALITY[0]]["metrics"]["private_prompt"] = "forbidden"
        self.assert_rejected(p)
        p = fixture()
        p["private_output"] = "forbidden"
        self.assert_rejected(p)

    def test_wrong_version_and_checksum(self):
        p = fixture()
        p["app_version"] = "0.2.6-lab"
        self.assert_rejected(p)
        e = json.loads(pack(fixture()))
        e["payload_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            verify(json.dumps(e).encode())

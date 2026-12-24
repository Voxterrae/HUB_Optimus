"""Regression: duplicate object keys are invalid even with a recomputed checksum."""
import hashlib
import json
import unittest

from test_receipt_verifier import full
from test_receipt_verifier_v2 import fake as fake_v2
from verify_synthetic_receipt import verify as verify_v3
from verify_synthetic_receipt_v2 import verify as verify_v2


def payload_text(payload):
    return json.dumps(payload, separators=(",", ":"), ensure_ascii=True)


def enc(payload):
    return payload_text({"payload_json": payload,
                         "payload_sha256": hashlib.sha256(payload.encode()).hexdigest(),
                         "integrity_note": "checksum_only_not_signed"}).encode()


def v2_full():
    payload = fake_v2()
    for trial in payload["runs"].values():
        trial.update(state="PASS", reason="EOG", metrics={
            "stop_reason": "EOG", "prompt_tokens": 70, "generated_tokens": 2,
            "load_ms": 100, "prepare_ms": 20, "prefill_ms": 700,
            "generation_ms": 300, "total_ms": 1120,
        })
    payload.update(passed=10, failed=0, skipped=0)
    return payload


class DuplicateKeys(unittest.TestCase):
    def cases(self):
        return ((verify_v2, payload_text(v2_full())),
                (verify_v3, payload_text(full())))

    def test_valid(self):
        for verify, payload in self.cases():
            with self.subTest(version=verify.__module__):
                self.assertGreater(verify(enc(payload))["passed"], 0)

    def test_envelope_conflicting_duplicate(self):
        for verify, payload in self.cases():
            with self.subTest(version=verify.__module__):
                raw = b'{"integrity_note":"forged",' + enc(payload)[1:]
                with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
                    verify(raw)

    def test_payload_duplicate_identical(self):
        for verify, payload in self.cases():
            with self.subTest(version=verify.__module__):
                # The last value wins in the old parser even when both match.
                p = payload.replace('"failed":0', '"failed":0,"failed":0', 1)
                self.assertNotEqual(payload, p)
                with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
                    verify(enc(p))

    def test_payload_conflicting_escaped_duplicate(self):
        for verify, payload in self.cases():
            with self.subTest(version=verify.__module__):
                # JSON escapes decode to the same key, so comparing raw key bytes is insufficient.
                p = payload.replace('"passed":', r'"pa\u0073sed":999,"passed":', 1)
                self.assertNotEqual(payload, p)
                with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
                    verify(enc(p))

    def test_nested_metrics_duplicate(self):
        for verify, payload in self.cases():
            with self.subTest(version=verify.__module__):
                p = payload.replace('"prompt_tokens":', '"prompt_tokens":999,"prompt_tokens":', 1)
                self.assertNotEqual(payload, p)
                with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
                    verify(enc(p))

    def test_nested_median_duplicate(self):
        payload = payload_text(full())
        p = payload.replace('"samples":3', '"samples":99,"samples":3', 1)
        self.assertNotEqual(payload, p)
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            verify_v3(enc(p))


if __name__ == "__main__":
    unittest.main()

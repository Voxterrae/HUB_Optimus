"""Pin the exact published 0.2.6 supervised physical evidence."""
import hashlib
import json
from pathlib import Path
import unittest

from verify_synthetic_receipt import verify

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


class PhysicalReceipts026(unittest.TestCase):
    def assert_receipt(self, name, sha256, counts, opt_out):
        data = (FIXTURES / name).read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), sha256)
        verdict = verify(data)
        payload = json.loads(json.loads(data)["payload_json"])
        self.assertEqual((payload["app_version"], payload["version_code"]), ("0.2.6-lab", 8))
        self.assertEqual(tuple(verdict[k] for k in ("passed", "failed", "skipped", "total")), counts)
        self.assertEqual(
            {name for name, run in verdict["runs"].items() if run["state"] == "SKIPPED" and run["reason"] == "OPT_OUT"},
            opt_out,
        )

    def test_standard_physical_receipt(self):
        self.assert_receipt(
            "xiaomi-synthetic-v3-0.2.6-standard.json",
            "f3a09172913c8579536ea8af50f692e87cc08f3baff9403dc7c2b37d772b941b",
            (17, 0, 6, 23),
            {f"qwen_parte_{threads}t_r{repeat}" for threads in (6, 8) for repeat in (1, 2, 3)},
        )

    def test_high_physical_receipt(self):
        self.assert_receipt(
            "xiaomi-synthetic-v3-0.2.6-high.json",
            "ae6e356677356a28df31294fc184b0c8f42017e64cb6569cde9385c6b5bb43e5",
            (23, 0, 0, 23),
            set(),
        )


if __name__ == "__main__":
    unittest.main()

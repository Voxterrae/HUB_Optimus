import copy
import json
from pathlib import Path
import unittest

from reconcile import reconcile

DEMO = json.loads((Path(__file__).parent.parent / "references/demo.json").read_text())

class ReconcileTests(unittest.TestCase):
    def setUp(self):
        self.case = copy.deepcopy(DEMO)

    def test_shortfall_and_margin(self):
        out = reconcile(self.case)
        self.assertEqual(out["delivery_gap_phs_hours"], "-2")
        self.assertEqual(out["delivery_ratio_pct"], "91.67")
        self.assertEqual(out["net_payout_sats"], 51000)
        self.assertEqual(out["payout_valued_eur"], "20.40")
        self.assertEqual(out["margin_valued_eur"], "-0.60")

    def test_incompatible_bases(self):
        self.case["delivery"]["basis"] = "provider-estimate"
        self.assertIsNone(reconcile(self.case)["delivery_gap_phs_hours"])

    def test_no_payout_evidence(self):
        self.case["payout"] = None
        self.assertIsNone(reconcile(self.case)["margin_valued_eur"])

    def test_missing_cost_is_not_zero(self):
        self.case["costs_eur"]["other"] = None
        self.assertIsNone(reconcile(self.case)["margin_valued_eur"])

    def test_actual_zero_payout(self):
        self.case["payout"]["net_sats"] = 0
        self.assertEqual(reconcile(self.case)["margin_valued_eur"], "-21.00")

    def test_zero_denominator(self):
        self.case["order"]["phs_hours"] = "0"
        self.assertIsNone(reconcile(self.case)["delivery_ratio_pct"])

    def test_reject_reversed_window(self):
        self.case["window_utc"].reverse()
        with self.assertRaises(ValueError):
            reconcile(self.case)

    def test_reject_testnet(self):
        self.case["network"] = "regtest"
        with self.assertRaises(ValueError):
            reconcile(self.case)

    def test_reject_negative_cost(self):
        self.case["costs_eur"]["other"] = "-1"
        with self.assertRaises(ValueError):
            reconcile(self.case)

    def test_reject_missing_source(self):
        del self.case["delivery"]["source"]
        with self.assertRaises(ValueError):
            reconcile(self.case)

    def test_reject_satoshi_float(self):
        self.case["payout"]["net_sats"] = 51000.2
        with self.assertRaises(ValueError):
            reconcile(self.case)

    def test_missing_quote_keeps_native_payout(self):
        self.case["valuation"] = None
        out = reconcile(self.case)
        self.assertEqual(out["net_payout_sats"], 51000)
        self.assertIsNone(out["margin_valued_eur"])

    def test_partial_delivery_not_compared(self):
        self.case["delivery"]["window_utc"][1] = "2026-01-15T12:00:00Z"
        self.case["delivery"]["phs_hours"] = "12"
        out = reconcile(self.case)
        self.assertIsNone(out["delivery_gap_phs_hours"])
        self.assertEqual(out["blockers"]["delivery"], ["window_mismatch"])

    def test_wrong_order_cost_excluded(self):
        self.case["costs_eur"]["order_ref"] = "OTHER-002"
        out = reconcile(self.case)
        self.assertIsNone(out["margin_valued_eur"])
        self.assertEqual(out["blockers"]["costs_eur"], ["order_mismatch"])

    def test_unsettled_credit_excluded(self):
        self.case["payout"]["status"] = "accrued"
        out = reconcile(self.case)
        self.assertIsNone(out["net_payout_sats"])
        self.assertIsNone(out["margin_valued_eur"])
        self.assertIn("not_settled", out["blockers"]["payout"])

    def test_later_payment_recorded_separately(self):
        out = reconcile(self.case)
        self.assertEqual(out["settled_at_utc"], "2026-01-16T00:15:00Z")
        self.assertEqual(out["valuation_at_utc"], "2026-01-16T00:00:00Z")

    def test_undated_conversion_leaves_eur_unverified(self):
        del self.case["valuation"]["at_utc"]
        out = reconcile(self.case)
        self.assertEqual(out["net_payout_sats"], 51000)
        self.assertIsNone(out["payout_valued_eur"])
        self.assertIn("missing_valuation_time", out["blockers"]["valuation"])

    def test_legacy_rows_are_not_silently_accepted(self):
        del self.case["schema_version"]
        with self.assertRaisesRegex(ValueError, "schema_version"):
            reconcile(self.case)

    def test_missing_order_reference_rejected(self):
        del self.case["order_ref"]
        with self.assertRaisesRegex(ValueError, "order_ref"):
            reconcile(self.case)

    def test_reject_payment_before_cohort(self):
        self.case["payout"]["settled_at_utc"] = "2026-01-14T00:15:00Z"
        out = reconcile(self.case)
        self.assertIsNone(out["net_payout_sats"])
        self.assertIn("settled_before_window", out["blockers"]["payout"])

    def test_missing_record_scope_not_silently_accepted(self):
        del self.case["payout"]["window_utc"]
        out = reconcile(self.case)
        self.assertIsNone(out["net_payout_sats"])
        self.assertIn("missing_window", out["blockers"]["payout"])

if __name__ == "__main__":
    unittest.main()

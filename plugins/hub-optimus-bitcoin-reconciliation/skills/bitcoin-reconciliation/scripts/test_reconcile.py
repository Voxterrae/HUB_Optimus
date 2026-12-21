import copy
from itertools import permutations, product
import json
from pathlib import Path
import unittest

from reconcile import MAX_SATS, reconcile, unique_object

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


    def test_scope_and_cost_matrix(self):
        # 4**4 attribution states x 3**2 cost states. Only one can close.
        states = ("ok", "other_order", "other_window", "absent")
        for scope in product(states, repeat=4):
            for costs in product(("ok", "missing", "null"), repeat=2):
                with self.subTest(scope=scope, costs=costs):
                    case = copy.deepcopy(DEMO)
                    for key, state in zip(("rental", "other"), costs):
                        if state == "missing":
                            del case["costs_eur"][key]
                        elif state == "null":
                            case["costs_eur"][key] = None
                    for key, state in zip(("order", "delivery", "payout", "costs_eur"), scope):
                        if state == "absent":
                            del case[key]
                        elif state == "other_order":
                            case[key]["order_ref"] = "FOREIGN"
                        elif state == "other_window":
                            case[key]["window_utc"][0] = "2026-01-15T00:00:01Z"
                    out = reconcile(case)
                    complete = scope == ("ok",) * 4 and costs == ("ok",) * 2
                    self.assertEqual(bool(out["blockers"]), not complete)
                    self.assertEqual(out["margin_valued_eur"], "-0.60" if complete else None)
                    self.assertEqual(out["delivery_gap_phs_hours"], "-2" if scope[:2] == ("ok", "ok") else None)
                    self.assertEqual(out["net_payout_sats"], 51000 if scope[2] == "ok" else None)
                    billed = scope[3] == "ok" and costs == ("ok", "ok")
                    self.assertEqual(out["cost_eur"], "21.00" if billed else None)

    def test_missing_cost_fields_and_explicit_zero(self):
        costs = self.case["costs_eur"]
        del costs["rental"]
        costs["other"] = None
        out = reconcile(self.case)
        self.assertEqual(out["missing_cost_fields"], ["rental", "other"])
        self.assertEqual(out["payout_valued_eur"], "20.40")
        costs.update(rental="0", other="0.00")
        self.assertEqual(reconcile(self.case)["margin_valued_eur"], "20.40")

    def test_incomparable_work_blocks_margin(self):
        for field, value, reason in (("phs_hours", "0", "zero_order"),
                                     ("basis", "estimated", "different_basis")):
            case = copy.deepcopy(DEMO)
            case["order"][field] = value
            out = reconcile(case)
            self.assertEqual(out["blockers"]["comparison"], [reason])
            self.assertIsNone(out["margin_valued_eur"])
            self.assertIsNone(out["delivery_gap_phs_hours"])

    def test_unrecognized_fields_never_silently_disappear(self):
        for section, key in ((None, "payments"), ("costs_eur", "fee"), ("payout", "amount"),
                             ("order", "order_id"), ("delivery", "hours"), ("valuation", "rate")):
            case = copy.deepcopy(DEMO)
            target = case[section] if section else case
            target[key] = "1"
            with self.assertRaisesRegex(ValueError, "campos no admitidos"):
                reconcile(case)

    def test_duplicate_keys_at_any_depth(self):
        for raw in ('{"payout":null,"payout":{}}', '{"payout":{"net_sats":1,"net_sats":2}}'):
            with self.assertRaisesRegex(ValueError, "duplicada"):
                json.loads(raw, object_pairs_hook=unique_object)


class PayoutTests(unittest.TestCase):
    def setUp(self):
        self.case = copy.deepcopy(DEMO)
        row = self.case.pop("payout")
        self.rows = [dict(copy.deepcopy(row), payout_ref=f"P-{i}", source=f"Pool line {i}")
                     for i in (1, 2)]
        self.case["payouts"] = self.rows

    def assert_blocked(self, reason):
        out = reconcile(self.case)
        self.assertIn(reason, out["blockers"]["payouts[1]"])
        self.assertEqual(out["settlements"], [])
        self.assertIsNone(out["settled_at_utc"])
        self.assertIsNone(out["net_payout_sats"])
        self.assertIsNone(out["payout_valued_eur"])
        self.assertIsNone(out["margin_valued_eur"])
        self.assertEqual(out["cost_eur"], "21.00")
        self.assertEqual(out["delivery_ratio_pct"], "91.67")

    def test_distinct_equal_payments_count_once_each(self):
        for rows in permutations(self.rows):
            out = reconcile(dict(self.case, payouts=list(rows)))
            self.assertEqual(out["blockers"], {})
            self.assertEqual(out["net_payout_sats"], 102000)
            self.assertEqual(out["margin_valued_eur"], "19.80")
            self.assertEqual(out["evidence"]["payouts[1]"], rows[1]["source"])

    def test_separate_settlement_dates(self):
        self.rows[1]["settled_at_utc"] = "2026-01-17T00:00:01Z"
        out = reconcile(self.case)
        self.assertIsNone(out["settled_at_utc"])
        self.assertEqual([r["settled_at_utc"] for r in out["settlements"]],
                         [r["settled_at_utc"] for r in self.rows])

    def test_exact_duplicate(self):
        self.rows[1] = copy.deepcopy(self.rows[0])
        self.assert_blocked("duplicate_payout_ref")
        self.assert_blocked("duplicate_payout_source")

    def test_conflicting_amount_same_reference(self):
        self.rows[1].update(payout_ref=" p-1 ", net_sats=1)
        self.assert_blocked("duplicate_payout_ref")

    def test_renamed_payment_same_source(self):
        self.rows[1]["source"] = "POOL   line １ "
        self.assert_blocked("duplicate_payout_source")

    def test_invisible_reference_does_not_create_a_new_payment(self):
        for suffix in ("\u200b", "\ufeff", "\u202e", "\x00", "\ud800"):
            self.rows[1]["payout_ref"] = "P-1" + suffix
            self.assert_blocked("missing_payout_ref")

    def test_invisible_source_rejected(self):
        self.rows[1]["source"] = "Pool line 1\u200b"
        with self.assertRaisesRegex(ValueError, "evidencia"):
            reconcile(self.case)

    def test_missing_reference(self):
        del self.rows[1]["payout_ref"]
        self.assert_blocked("missing_payout_ref")

    def test_unsettled_or_misattributed_row_invalidates_batch(self):
        for change, reason in (({"status": "accrued"}, "not_settled"),
                               ({"settled_at_utc": None}, "missing_settlement_time"),
                               ({"order_ref": "OTHER"}, "order_mismatch"),
                               ({"window_utc": None}, "missing_window")):
            with self.subTest(change=change):
                original = self.rows[1]
                self.rows[1] = dict(original, **change)
                self.assert_blocked(reason)
                self.rows[1] = original

    def test_no_mixed_or_empty_forms(self):
        for change in ({"payout": DEMO["payout"]}, {"payout": None},
                       {"payouts": []}, {"payouts": {}}, {"payouts": None}):
            with self.assertRaisesRegex(ValueError, "payouts"):
                reconcile(dict(self.case, **change))

    def test_satoshi_range_and_type(self):
        for value in (True, 1.0, -1, "1", MAX_SATS, MAX_SATS + 1):
            self.rows[1]["net_sats"] = value
            with self.assertRaises(ValueError):
                reconcile(self.case)

    def test_sum_before_rounding(self):
        for row in self.rows:
            row["net_sats"] = 12
        self.case["costs_eur"].update(rental="0.0048", other="0.0001")
        out = reconcile(self.case)
        self.assertEqual(out["payout_valued_eur"], "0.01")
        self.assertEqual(out["margin_valued_eur"], "0.00")


if __name__ == "__main__":
    unittest.main()

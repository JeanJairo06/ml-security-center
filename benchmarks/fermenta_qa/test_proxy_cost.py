"""Guardas de diseño y análisis con números sintéticos; no inicia QA ni F03."""

import math
import random
import unittest

from proxy_cost_analysis import PLAN, paired_summary


class ProxyCostDesignTests(unittest.TestCase):
    def test_budget_and_balanced_literal_order(self):
        orders = [["E3", "E4"]] * 6 + [["E4", "E3"]] * 6
        random.Random(20261208).shuffle(orders)
        self.assertEqual(PLAN["block_orders"], orders)
        self.assertEqual(PLAN["budget"]["measured_suites"], 12 * 2 * 5)
        self.assertEqual(PLAN["budget"]["total_suites"], 12 * 2 * 6)
        self.assertEqual(PLAN["budget"]["measured_http_method_calls"], 12 * 2 * 5 * 19)
        self.assertEqual(math.ceil(.95 * 95), 91)
        self.assertFalse(PLAN["definitive_campaign_authorized"])

    def test_no_confidence_interval_without_independence_justification(self):
        result = paired_summary([{"E3": [10] * 95, "E4": [12] * 95} for _ in range(12)])
        self.assertEqual(result["mean_paired_p95_difference_ms"], 2)
        self.assertIsNone(result["conditional_interval_ms"])
        self.assertEqual(result["paired_blocks"], 12)

    def test_conditional_interval_is_over_block_differences(self):
        result = paired_summary([{"E3": [10] * 95, "E4": [10 + i] * 95} for i in range(12)], independence_justified=True)
        self.assertAlmostEqual(result["mean_paired_p95_difference_ms"], 5.5)
        self.assertGreater(result["conditional_interval_ms"]["half_width"], 2)

    def test_pooled_quantile_difference_is_not_mean_paired_difference(self):
        blocks = [{"E3": [1] * 95, "E4": [2] * 95} for _ in range(11)]
        blocks.append({"E3": [100] * 95, "E4": [50] * 95})
        result = paired_summary(blocks)
        self.assertEqual(result["pooled_p95_difference_ms"], -50)
        self.assertEqual(result["mean_paired_p95_difference_ms"], -3.25)

    def test_incomplete_blocks_or_cells_are_not_silently_dropped(self):
        with self.assertRaisesRegex(ValueError, "doce bloques"):
            paired_summary([{"E3": [10] * 95, "E4": [12] * 95}])
        with self.assertRaisesRegex(ValueError, "Celda incompleta"):
            paired_summary([{"E3": [10] * 94, "E4": [12] * 95} for _ in range(12)])


if __name__ == "__main__":
    unittest.main()

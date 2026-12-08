"""Pruebas con clasificador doble; no importan ni ejecutan F03."""

import unittest

from evaluate_benign_bank import aggregate_pass, summary


def cases(count):
    return [{"family": "test", "format": "synthetic-test", "envelope": {"synthetic": index}} for index in range(count)]


class BenignEvaluationAggregationTests(unittest.TestCase):
    def test_benign_sqli_xss_and_failure_all_contribute_without_retry(self):
        outcomes = iter(["benign", "sqli", "xss", RuntimeError("test-only")])
        attempts = []
        def classify(content):
            attempts.append(content)
            result = next(outcomes)
            if isinstance(result, Exception):
                raise result
            return result
        result = aggregate_pass(cases(4), classify)
        self.assertEqual(len(attempts), 4)
        self.assertEqual(result["prediction_counts"], {"benign": 1, "sqli": 1, "xss": 1})
        self.assertEqual(result["processing_errors"], 1)
        self.assertEqual(result["false_alarms_observed"], 2)
        self.assertEqual(result["descriptive_false_alarm_fraction"], 2 / 3)
        self.assertEqual(result["concordance_fraction"], 1 / 3)
        self.assertEqual(result["native_attempt_ms"]["n"], 4)
        self.assertEqual(result["native_classified_ms"]["n"], 3)

    def test_no_success_is_undefined_rate_not_zero_false_alarm_rate(self):
        def fail(_content):
            raise RuntimeError("test-only")
        result = aggregate_pass(cases(2), fail)
        self.assertEqual(result["processing_errors"], 2)
        self.assertIsNone(result["concordance_fraction"])
        self.assertIsNone(result["descriptive_false_alarm_fraction"])
        self.assertEqual(result["classification_coverage_fraction"], 0)

    def test_unknown_label_is_processing_error_not_a_discarded_case(self):
        result = aggregate_pass(cases(1), lambda _: "invalid-test-label")
        self.assertEqual(result["attempted"], 1)
        self.assertEqual(result["classified"], 0)
        self.assertEqual(result["processing_error_codes"], {"invalid_native_label": 1})

    def test_p95_nearest_rank_uses_complete_series(self):
        result = summary(list(range(1, 35)))
        self.assertEqual(result["n"], 34)
        self.assertEqual(result["median"], 17.5)
        self.assertEqual(result["p95_nearest_rank"], 33)


if __name__ == "__main__":
    unittest.main()

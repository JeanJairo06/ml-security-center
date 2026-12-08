"""Guardas del banco de formularios; no ejecutan Django ni el clasificador."""

from copy import deepcopy
import unittest

import collection as bank


class InmobiliariaCollectionTests(unittest.TestCase):
    def test_csrf_only_form_is_empty_business_projection_not_a_full_post(self):
        case = next(c for c in bank.catalogue("2026-12-08") if c["scenario_id"] == "IQA-V03")
        self.assertEqual(case["envelope"]["predictors"]["body"], {"state": "empty", "raw": ""})
        self.assertEqual(bank.audit([case])["scenarios"], 1)

    def test_reordered_query_is_not_an_additional_observation(self):
        case = next(c for c in bank.catalogue("2026-12-08") if c["scenario_id"] == "IQA-C01")
        duplicate = deepcopy(case)
        duplicate["scenario_id"] = "OTHER"
        duplicate["envelope"]["predictors"]["query"]["raw"] = "status=open&stage=follow_up"
        with self.assertRaisesRegex(ValueError, "duplicados"):
            bank.audit([case, duplicate])

    def test_transport_credentials_are_rejected_from_model_body(self):
        case = next(c for c in bank.catalogue("2026-12-08") if c["scenario_id"] == "IQA-C05")
        case["envelope"]["predictors"]["body"]["raw"] += "&csrfmiddlewaretoken=OMITTED"
        with self.assertRaisesRegex(ValueError, "prohibida"):
            bank.audit([case])

    def test_context_groups_do_not_certify_independence(self):
        result = bank.audit(bank.catalogue("2026-12-08"))
        self.assertEqual(result["statistical_independence"], "not_established")
        self.assertIsNone(result["effective_sample_size"])
        self.assertFalse(result["collection_inference_executed"])


if __name__ == "__main__":
    unittest.main()

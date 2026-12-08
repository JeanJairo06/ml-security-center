"""Guardas metodológicas del banco: duplicados, exposición previa y minimización."""

from copy import deepcopy
import json
import unittest

import benign_collection as bank


class BenignCollectionTests(unittest.TestCase):
    def test_distinct_metadata_does_not_create_a_new_model_input(self):
        first = bank.catalogue()[0]
        second = deepcopy(first)
        second.update(scenario_id="OTHER", semantic_key="another-declared-intent", family="clients")
        selected, excluded = bank.select_candidates([first, second], [])
        self.assertEqual([case["scenario_id"] for case in selected], [first["scenario_id"]])
        self.assertEqual(excluded[0]["represented_by"], first["scenario_id"])

    def test_query_order_and_encoding_are_not_independent_cases(self):
        first = bank.catalogue()[1]
        second = deepcopy(first)
        second["semantic_key"] = "reordered"
        second["envelope"]["predictors"]["query"]["raw"] = "supplier=1&category=1"
        self.assertNotEqual(bank.fingerprint(first["envelope"]), bank.fingerprint(second["envelope"]))
        self.assertEqual(bank.fingerprint(first["envelope"], normalized=True), bank.fingerprint(second["envelope"], normalized=True))

    def test_json_whitespace_is_deduplicated_but_call_order_is_preserved(self):
        first = next(case for case in bank.catalogue() if case["scenario_id"] == "FQB-S01")
        second = deepcopy(first)
        raw = second["envelope"]["predictors"]["body"]["raw"]
        second["envelope"]["predictors"]["body"]["raw"] = json.dumps(json.loads(raw), indent=3)
        self.assertEqual(bank.fingerprint(first["envelope"], normalized=True), bank.fingerprint(second["envelope"], normalized=True))
        body = json.loads(raw)
        body["components"][0]["calls"].append({"path": "", "method": "removeItem", "params": [0]})
        first["envelope"]["predictors"]["body"]["raw"] = json.dumps(body)
        body["components"][0]["calls"].reverse()
        second["envelope"]["predictors"]["body"]["raw"] = json.dumps(body)
        self.assertNotEqual(bank.fingerprint(first["envelope"], normalized=True), bank.fingerprint(second["envelope"], normalized=True))

    def test_previously_exposed_input_is_not_reintroduced(self):
        case = bank.catalogue()[0]
        selected, excluded = bank.select_candidates([case], [{"envelope": case["envelope"]}])
        self.assertEqual(selected, [])
        self.assertEqual(excluded[0]["reason"], "previously_exposed_input")

    def test_personal_field_is_rejected_before_any_inference(self):
        case = next(case for case in bank.catalogue() if case["scenario_id"] == "FQB-P04")
        body = json.loads(case["envelope"]["predictors"]["body"]["raw"])
        body["components"][0]["updates"] = {"state.email": "OMITTED"}
        case["envelope"]["predictors"]["body"]["raw"] = json.dumps(body)
        with self.assertRaisesRegex(ValueError, "personales"):
            bank.validate_cases([case])

    def test_shared_templates_are_flagged_not_mislabelled_as_independence(self):
        candidates = bank.catalogue()
        first = next(case for case in candidates if case["scenario_id"] == "FQB-C04")
        second = next(case for case in candidates if case["scenario_id"] == "FQB-Q04")
        self.assertNotEqual(bank.fingerprint(first["envelope"]), bank.fingerprint(second["envelope"]))
        self.assertEqual(bank.fingerprint(first["envelope"], template=True), bank.fingerprint(second["envelope"], template=True))
        audit = bank.validate_cases([first, second])
        self.assertEqual(audit["statistical_independence"], "not_established")
        self.assertIsNone(audit["effective_sample_size"])


if __name__ == "__main__":
    unittest.main()

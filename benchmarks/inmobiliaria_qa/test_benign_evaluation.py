"""Guardas previas de ratificación/integridad y pasada única; nunca cargan F03."""

import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


evaluation = load("inmobiliaria_evaluation", "evaluate_benign_bank.py")
launcher = load("inmobiliaria_launcher", "run_benign_evaluation.py")


class BenignEvaluationGuardTests(unittest.TestCase):
    def preflight_files(self):
        return {
            Path("/reference/portability.json"): (ROOT / "reports/oe6/oe604_inmobiliaria_portabilidad.json").read_bytes(),
            Path("/evidence/preflight.json"): (ROOT / "reports/oe6/inmobiliaria_benign_v1_evaluation/preflight.json").read_bytes(),
        }

    def test_ratified_review_accepts_only_the_fourteen_frozen_references(self):
        files = self.preflight_files()
        original = Path.read_bytes
        with patch.object(Path, "read_bytes", autospec=True, side_effect=lambda p: files[p] if p in files else original(p)):
            collection, manifest, _ = evaluation.preflight()
        self.assertEqual(len(collection["scenarios"]), 14)
        self.assertEqual(manifest["state"], "frozen_not_inferred_pending_scope_ratification")

    def test_altered_collection_is_rejected_before_native_execution(self):
        original = Path.read_bytes
        target = HERE / "benign_v1/collection.json"
        with patch.object(Path, "read_bytes", autospec=True, side_effect=lambda p: b"{}" if p == target else original(p)):
            with self.assertRaisesRegex(ValueError, "Colección/manifiesto"):
                evaluation.preflight()

    def test_existing_attempt_or_results_prevents_any_docker_command(self):
        for filename in ("execution.json", "results.json"):
            with self.subTest(filename=filename), tempfile.TemporaryDirectory() as temporary:
                directory = Path(temporary)
                (directory / filename).write_text("{}")
                with patch.object(launcher, "EVIDENCE", directory), patch.object(launcher, "docker") as docker:
                    with self.assertRaisesRegex(ValueError, "no se permite repetir"):
                        launcher.main()
                    docker.assert_not_called()


if __name__ == "__main__":
    unittest.main()

"""Una pasada nativa de las fixtures congeladas; publica únicamente agregados."""

import hashlib
import json
import math
from pathlib import Path
import statistics
import sys
from time import perf_counter_ns

sys.path.insert(0, str(Path.cwd()))

from app.config import FIELD_LIMITS, MANIFEST_SHA256, MAX_MESSAGE_BYTES, MAX_REQUEST_BYTES, MODEL_DIRECTORY
from src.artifacts import load_bundle
from src.inference import infer_http_json

FIXTURES_SHA256 = "cd4e3c432bf4b7f7b9616e86e3c4b256508187726c93b3cbefc74991ceac9c25"


def main():
    content = Path(__file__).with_name("fixtures.json").read_bytes()
    if hashlib.sha256(content).hexdigest() != FIXTURES_SHA256:
        raise ValueError("Las fixtures no coinciden con la preparación autorizada.")
    fixtures = json.loads(content)
    before = {name: hashlib.sha256((MODEL_DIRECTORY / name).read_bytes()).hexdigest()
              for name in ("model.joblib", "manifest.json")}
    bundle = load_bundle(MODEL_DIRECTORY, expected_manifest_sha256=MANIFEST_SHA256)
    successful = correct = false_alarms = errors = 0
    durations = []
    for case in fixtures["cases"]:
        encoded = json.dumps(case["envelope"], ensure_ascii=False, separators=(",", ":")).encode()
        started = perf_counter_ns()
        try:
            result = infer_http_json(
                encoded, vectorizer=bundle.vectorizer, estimator=bundle.estimator,
                field_limits=FIELD_LIMITS, max_request_bytes=MAX_REQUEST_BYTES,
                max_message_bytes=MAX_MESSAGE_BYTES,
            )
            prediction = result.predictions[0].value
            durations.append((perf_counter_ns() - started) / 1_000_000)
            successful += 1
            correct += prediction == "benign"
            false_alarms += prediction != "benign"
        except Exception:
            errors += 1
    after = {name: hashlib.sha256((MODEL_DIRECTORY / name).read_bytes()).hexdigest() for name in before}
    if before != after:
        raise RuntimeError("La integridad del bundle cambió durante la ejecución.")
    ordered = sorted(durations)
    print(json.dumps({
        "fixture_version": fixtures["fixture_version"], "fixtures_sha256": FIXTURES_SHA256,
        "candidate_id": "F03", "model_id": bundle.model_id,
        "bundle_version": bundle.bundle_version, "contract_version": bundle.contract_version,
        "planned": len(fixtures["cases"]), "evaluated": len(fixtures["cases"]),
        "classified": successful, "correct_benign": correct, "false_alarms": false_alarms,
        "processing_errors": errors, "false_alarm_rate": false_alarms / successful if successful else None,
        "native_ms": {
            "n": len(ordered), "mean": round(statistics.mean(ordered), 4) if ordered else None,
            "median": round(statistics.median(ordered), 4) if ordered else None,
            "p95_nearest_rank": round(ordered[math.ceil(.95 * len(ordered)) - 1], 4) if ordered else None,
            "min": round(ordered[0], 4) if ordered else None,
            "max": round(ordered[-1], 4) if ordered else None,
        },
        "timing_scope": "parse_http_json + transform + predict_with_scores; carga excluida; primera inferencia incluida; sin calentamiento ni repeticiones",
        "bundle_integrity_unchanged": True,
        "experimental_scope": "una pasada descriptiva sobre proyecciones sintéticas; no mensajes Livewire completos ni E3–E5",
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()

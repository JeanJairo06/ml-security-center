"""Pasada única del banco v1. La salida exclusiva impide sobrescribir/repetir esa evidencia."""

from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys
from time import perf_counter_ns

COLLECTION_SHA256 = "85c125533c46a42cf74d5a15d0b7523d4b20a4b2097dfdfd3a646143d2b65ce8"
FREEZE_SHA256 = "f0ca85e8a6ccdf595f31116e7caa4cbb988812895852262ff17363e51e762680"
MODEL_SHA256 = "9cd217efc969c059f326d03634ab52432f7fe7ce81aff419115e018983ff243f"
MANIFEST_SHA256 = "cb5cec214286628ea0323acba2f8cda0d34c93a77a52f968af12120e1b0afa20"
LABELS = ("benign", "sqli", "xss")


def sha(content):
    return hashlib.sha256(content).hexdigest()


def summary(values):
    values = sorted(values)
    if not values:
        return {"n": 0, "mean": None, "median": None, "p95_nearest_rank": None, "min": None, "max": None}
    return {
        "n": len(values), "mean": round(statistics.mean(values), 4),
        "median": round(statistics.median(values), 4),
        "p95_nearest_rank": round(values[math.ceil(.95 * len(values)) - 1], 4),
        "min": round(values[0], 4), "max": round(values[-1], 4),
    }


def aggregate_pass(cases, classify, clock=perf_counter_ns):
    counts = Counter()
    error_codes = Counter()
    all_ms, classified_ms = [], []
    coverage = {"families": {}, "formats": {}}
    attempted = 0
    for case in cases:
        content = json.dumps(case["envelope"], ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()
        attempted += 1
        prediction = None
        error_code = None
        started = clock()
        try:
            prediction = classify(content)
            if prediction not in LABELS:
                prediction = None
                error_code = "invalid_native_label"
        except Exception:
            error_code = "native_processing_error"
        elapsed = (clock() - started) / 1_000_000
        all_ms.append(elapsed)
        if error_code:
            error_codes[error_code] += 1
        else:
            counts[prediction] += 1
            classified_ms.append(elapsed)
        for dimension, value in (("families", case["family"]), ("formats", case["format"])):
            item = coverage[dimension].setdefault(value, {"planned": 0, "attempted": 0, "classified": 0, "processing_errors": 0})
            item["planned"] += 1
            item["attempted"] += 1
            item["classified"] += not error_code
            item["processing_errors"] += bool(error_code)
    classified = sum(counts.values())
    errors = sum(error_codes.values())
    alarms = counts["sqli"] + counts["xss"]
    if attempted != classified + errors:
        raise RuntimeError("No concuerdan los resultados de la pasada completa.")
    return {
        "planned": len(cases), "attempted": attempted, "classified": classified,
        "processing_errors": errors, "pending": 0,
        "prediction_counts": {label: counts[label] for label in LABELS},
        "concordant_with_declared_benign_reference": counts["benign"],
        "concordance_denominator": classified,
        "concordance_fraction": counts["benign"] / classified if classified else None,
        "false_alarms_observed": alarms, "false_alarm_denominator": classified,
        "descriptive_false_alarm_fraction": alarms / classified if classified else None,
        "classification_coverage_fraction": classified / len(cases) if cases else None,
        "processing_error_codes": dict(error_codes), "coverage": coverage,
        "native_attempt_ms": summary(all_ms), "native_classified_ms": summary(classified_ms),
    }


def preflight():
    directory = Path(__file__).with_name("benign_v1")
    content = (directory / "collection.json").read_bytes()
    frozen = (directory / "freeze.json").read_bytes()
    if sha(content) != COLLECTION_SHA256 or sha(frozen) != FREEZE_SHA256:
        raise ValueError("El banco o manifiesto no coincide con la colección autorizada.")
    collection, manifest = json.loads(content), json.loads(frozen)
    cases = collection["scenarios"]
    if len(cases) != 34 or len({case["scenario_id"] for case in cases}) != 34:
        raise ValueError("Se requieren exactamente las 34 entradas congeladas.")
    if any(case["reference"]["label"] != "benign" or case["reference"]["prediction_used"]
           or case["reference"]["individual_scenario_executed"] for case in cases):
        raise ValueError("La referencia no coincide con el corte declarativo revisado.")
    if sha(Path(__file__).with_name("benign_collection.py").read_bytes()) != manifest["builder_sha256"]:
        raise ValueError("El constructor congelado no coincide.")
    if sha(Path(__file__).with_name("fixtures.json").read_bytes()) != manifest["previous_fixtures_sha256"]:
        raise ValueError("Las fixtures anteriores fueron alteradas.")
    review = Path("/evidence/preflight.json").read_bytes()
    review_data = json.loads(review)
    if review_data["collection_sha256"] != COLLECTION_SHA256 or not review_data["current_user_authorizes_descriptive_inference"]:
        raise ValueError("Falta la revisión previa de esta colección.")
    return collection, manifest, sha(review)


def execute_evaluation(collection, manifest, review_sha, *, profile):
    """Ejecutor nativo común; el perfil fija identidad, integridad y alcance del banco."""
    sys.path.insert(0, str(Path.cwd()))
    from app.config import FIELD_LIMITS, MAX_MESSAGE_BYTES, MAX_REQUEST_BYTES, MODEL_DIRECTORY
    from src.artifacts import load_bundle
    from src.inference import infer_http_json

    protected = {MODEL_DIRECTORY / "model.joblib": MODEL_SHA256, MODEL_DIRECTORY / "manifest.json": MANIFEST_SHA256,
                  profile["directory"] / "collection.json": profile["collection_sha256"],
                  profile["directory"] / "freeze.json": profile["freeze_sha256"]}
    for path, expected in protected.items():
        if sha(path.read_bytes()) != expected:
            raise ValueError("Fallo de integridad previo a inferencia.")
    with Path("/evidence/results.json").open("x+") as output:
        json.dump({"execution_state": "started_not_completed", "automatic_retry_allowed": False}, output)
        output.flush()
        bundle = load_bundle(MODEL_DIRECTORY, expected_manifest_sha256=MANIFEST_SHA256)
        if (bundle.model_id, bundle.bundle_version, bundle.contract_version) != ("M02", "1.2", "oe4.http.v1"):
            raise ValueError("La identidad del bundle no es la autorizada.")
        def classify(content):
            return infer_http_json(content, vectorizer=bundle.vectorizer, estimator=bundle.estimator,
                                   field_limits=FIELD_LIMITS, max_request_bytes=MAX_REQUEST_BYTES,
                                   max_message_bytes=MAX_MESSAGE_BYTES).predictions[0].value
        started_at = datetime.now(timezone.utc).isoformat()
        metrics = aggregate_pass(collection["scenarios"], classify)
        integrity = all(sha(path.read_bytes()) == expected for path, expected in protected.items())
        report = {
            "evidence_id": profile["evidence_id"],
            "execution_state": "completed", "reference_commit": profile["reference_commit"],
            "started_at_utc": started_at, "completed_at_utc": datetime.now(timezone.utc).isoformat(),
            "collection_version": collection["collection_version"], "collection_sha256": profile["collection_sha256"],
            "freeze_sha256": profile["freeze_sha256"], "static_review_sha256": review_sha,
            "evaluator_sha256": sha(Path(__file__).read_bytes()),
            **profile["source_metadata"],
            "model": {"candidate_id": "F03", "model_id": bundle.model_id, "bundle_version": bundle.bundle_version,
                      "contract_version": bundle.contract_version, "model_sha256": MODEL_SHA256, "manifest_sha256": MANIFEST_SHA256},
            "runtime_image_id": "sha256:24425761aa1baa0e08ec92ed235a358bb76e367af5d20a5b677d23a0d823dbb4",
            "execution_profile": {"network": "none", "root_filesystem": "read-only", "model_mount": "read-only",
                                  "collection_and_code_mount": "read-only", "evidence_mount": "read-write",
                                  "passes": 1, "warmup_inferences": 0, "case_retries": 0,
                                  "order": "frozen collection order"},
            "reference_scope": profile["reference_scope"],
            "timing_scope": "Parser, transformación, predict_with_scores y extracción de etiqueta; serialización/carga excluidas; primer intento incluido.",
            "timing_methods": {"median": "valor central o promedio de los dos centrales", "p95": "rango más próximo ceil(0.95*n)"},
            "metrics": metrics, "protected_artifacts_unchanged": integrity,
            "dependency_groups": len(manifest["audit"]["dependency_groups"]),
            **profile["coverage_metadata"],
            "statistical_independence_established": False, "effective_sample_size": None,
            "population_confidence_interval_computed": False, "business_requests_observed": False,
            "individual_predictions_published": False, "e3_e4_e5_executed": False, "oe602_closed": False,
        }
        output.seek(0)
        json.dump(report, output, ensure_ascii=False, indent=2, allow_nan=False)
        output.write("\n")
        output.truncate()
    if not integrity:
        raise RuntimeError("La evidencia se conservó, pero falló la comprobación final de integridad.")
    print(json.dumps({"execution_state": report["execution_state"], "metrics": metrics,
                       "protected_artifacts_unchanged": integrity}, ensure_ascii=False))


def main():
    collection, manifest, review_sha = preflight()
    execute_evaluation(collection, manifest, review_sha, profile={
        "directory": Path(__file__).with_name("benign_v1"),
        "collection_sha256": COLLECTION_SHA256, "freeze_sha256": FREEZE_SHA256,
        "evidence_id": "OE604-FERMENTA-BENIGN-BANK-V1-NATIVE",
        "reference_commit": "ab32de4adc3851be4177a4dccd55183a98dd15be",
        "source_metadata": {"fermenta_commit": collection["fermenta_commit"]},
        "reference_scope": "Benignas por diseño/revisión estática previa; sin validación empresarial individual ni firma independiente del asesor.",
        "coverage_metadata": {"transport_templates": len(manifest["audit"]["transport_templates"])},
    })


if __name__ == "__main__":
    main()

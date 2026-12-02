"""Comprueba las tres clases de T1-EXP-01 con observaciones etiquetadas locales."""

import argparse
import json
from pathlib import Path
from random import Random
import re
import subprocess
import sys
from time import perf_counter_ns

IMAGE = "ml-security-center-inference:t1-exp-01"
CANDIDATE = "T1-EXP-01"
SAMPLE_SEED = 20261202


def diagnose(dataset, expected_sha256, expected_rows, per_class):
    from app.config import (
        CANDIDATE_ID,
        FIELD_LIMITS,
        MANIFEST_SHA256,
        MAX_REQUEST_BYTES,
        load_active_bundle,
    )
    from src.contracts import CLASS_ORDER, HTTP_CONTRACT_VERSION
    from src.dataset import load_dataset

    bundle = load_active_bundle()
    if (CANDIDATE_ID, bundle.bundle_version, bundle.contract_version) != (
        CANDIDATE, "1.4", HTTP_CONTRACT_VERSION
    ):
        raise ValueError("Se requiere T1-EXP-01 v1.4 con contrato oe4.http.v1")
    records = load_dataset(
        dataset,
        expected_sha256=expected_sha256,
        expected_rows=expected_rows,
        field_limits=FIELD_LIMITS,
        max_request_bytes=MAX_REQUEST_BYTES,
    )

    by_class = {label: [] for label in CLASS_ORDER}
    for record in records:
        by_class[record.target].append(record)

    rng = Random(SAMPLE_SEED)
    selected = []
    for label, candidates in by_class.items():
        if len(candidates) < per_class:
            raise ValueError(f"{label}: solo hay {len(candidates)} observaciones válidas")
        selected.extend(rng.sample(candidates, per_class))

    started = perf_counter_ns()
    batch = bundle.vectorizer.transform([record.request for record in selected])
    predictions = bundle.estimator.predict(batch)
    elapsed_ms = round((perf_counter_ns() - started) / 1_000_000, 4)

    confusion = {expected: dict.fromkeys(CLASS_ORDER, 0) for expected in CLASS_ORDER}
    for record, prediction in zip(selected, predictions, strict=True):
        confusion[record.target][prediction] += 1

    summary = {}
    for label in CLASS_ORDER:
        hits = confusion[label][label]
        summary[label] = {
            "aciertos": hits,
            "observaciones": per_class,
            "recall_muestral": round(hits / per_class, 4),
        }

    report = {
        "candidato": CANDIDATE_ID,
        "version_bundle": bundle.bundle_version,
        "contrato": bundle.contract_version,
        "manifiesto_sha256": MANIFEST_SHA256,
        "dataset_sha256": expected_sha256,
        "semilla_muestreo": SAMPLE_SEED,
        "por_clase": summary,
        "matriz_esperada_por_predicha": confusion,
        "tiempo_inferencia_lote_ms": elapsed_ms,
        "tres_clases_con_aciertos": all(row["aciertos"] > 0 for row in summary.values()),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["tres_clases_con_aciertos"] else 1


def positive_int(value):
    count = int(value)
    if count < 1:
        raise argparse.ArgumentTypeError("se requiere un entero positivo")
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path, help="JSONL local autorizado en formato OE3")
    parser.add_argument("--sha256", required=True, help="Huella publicada del JSONL")
    parser.add_argument("--rows", required=True, type=positive_int, help="Número esperado de filas")
    parser.add_argument("--per-class", default=10, type=positive_int, help="Muestras por clase")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-f0-9]{64}", args.sha256):
        parser.error("--sha256 debe contener 64 dígitos hexadecimales en minúsculas")

    dataset = args.dataset.resolve()
    bundle = Path(__file__).resolve().parent / "inference/models" / CANDIDATE
    if not dataset.is_file():
        parser.error("el JSONL local no existe")
    if not bundle.is_dir():
        parser.error("falta el bundle local de T1-EXP-01")

    command = [
        "docker", "run", "--rm", "--network", "none", "--pull", "never",
        "-e", f"INFERENCE_CANDIDATE={CANDIDATE}",
        "-v", f"{bundle}:/models/{CANDIDATE}:ro",
        "-v", f"{dataset}:/tmp/observations.jsonl:ro",
        IMAGE, "python", "-c", Path(__file__).read_text(encoding="utf-8"),
        "--offline", args.sha256, str(args.rows), str(args.per_class),
    ]
    try:
        return subprocess.run(command, check=False).returncode
    except OSError as exc:
        parser.exit(1, f"No se pudo iniciar Docker: {exc}\n")


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "--offline":
        try:
            status = diagnose(
                Path("/tmp/observations.jsonl"), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
            )
        except (OSError, ValueError) as exc:
            sys.exit(f"Diagnóstico incompleto: {exc}")
        sys.exit(status)
    sys.exit(main())

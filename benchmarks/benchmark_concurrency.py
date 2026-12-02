
import argparse
import hashlib
import json
import logging
import os
import re
import signal
import sys
import tempfile
import time

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from threading import Event
from urllib.request import build_opener, ProxyHandler

from benchmark_latency import (
    prepare_client,
    measure,
    summarize,
)


LEVELS = (1, 2, 4, 8)
REPETITIONS = 5
WARMUP = 20
DURATION = 30


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def prepare_worker(scenario):

    if scenario == "E1":
        return build_opener(ProxyHandler({})), None

    return prepare_client()


def warmup_worker(worker, scenario, stop):

    client, token = worker

    for _ in range(WARMUP):
        if stop.is_set():
            return {"success": False, "interrupted": True}
        result = measure(client, token, scenario)

        if not result["success"]:
            return result

    return {"success": True}


def run_worker(
    worker_id,
    worker,
    scenario,
    started,
    deadline,
    stop,
    interrupted,
):

    client, token = worker
    rows = []
    consecutive_errors = 0

    while (
        not stop.is_set()
        and not interrupted.is_set()
        and time.perf_counter() < deadline
    ):

        result = measure(client, token, scenario)

        result["worker_id"] = worker_id

        result["offset_ms"] = (
            time.perf_counter() - started
        ) * 1000

        rows.append(result)

        if result["success"]:
            consecutive_errors = 0
        else:
            consecutive_errors += 1

        if consecutive_errors >= 3:
            stop.set()
            break

    return rows


def run_experiment(
    scenario,
    concurrency,
    repetition,
    interrupted,
):

    workers = []
    for _ in range(concurrency):
        if interrupted.is_set():
            break
        workers.append(prepare_worker(scenario))

    stop = Event()
    reference = {
        "scenario": scenario,
        "concurrency": concurrency,
        "repetition": repetition,
    }

    with ThreadPoolExecutor(
        max_workers=concurrency
    ) as executor:

        warmups = list(executor.map(
            lambda worker: warmup_worker(
                worker, scenario, interrupted
            ),
            workers,
        ))

        if interrupted.is_set() or not all(
            result["success"] for result in warmups
        ):
            return {
                **reference,
                "status": (
                    "INTERRUPTED" if interrupted.is_set() else "WARMUP_FAILED"
                ),
                "warmups": warmups,
            }

        started_utc = utc_now()
        started = time.perf_counter()
        deadline = started + DURATION

        futures = [
            executor.submit(
                run_worker,
                index,
                worker,
                scenario,
                started,
                deadline,
                stop,
                interrupted,
            )
            for index, worker in enumerate(
                workers, start=1
            )
        ]

        rows = [
            row
            for future in futures
            for row in future.result()
        ]

        duration = time.perf_counter() - started

    rows.sort(key=lambda row: row["offset_ms"])

    metrics = summarize(rows, duration)

    return {
        **reference,
        "started_utc": started_utc,
        "ended_utc": utc_now(),
        "duration_s": duration,
        "status": (
            "INTERRUPTED" if interrupted.is_set() else "ABORTED"
            if stop.is_set()
            else "COMPLETED"
        ),
        "summary": metrics,
        "samples": rows,
    }


def aggregate_results(runs):

    aggregate = {}

    for scenario in ("E1", "E2"):

        aggregate[scenario] = {}

        for concurrency in LEVELS:

            selected = [
                run for run in runs
                if run["scenario"] == scenario
                and run["concurrency"] == concurrency
                and run["status"] == "COMPLETED"
            ]

            rows = [
                row
                for run in selected
                for row in run["samples"]
            ]

            duration = sum(
                run["duration_s"]
                for run in selected
            )

            aggregate[scenario][str(concurrency)] = {
                "repetitions_completed": len(selected),
                **summarize(rows, duration),
            }

    return aggregate

PROTOCOL = {
    "experiment": "MVP.05.04",
    "candidate": "F03",
    "bundle_version": "1.2",
    "condition": "C01",
    "concurrency_levels": list(LEVELS),
    "repetitions": REPETITIONS,
    "warmup_per_worker": WARMUP,
    "duration_per_run_s": DURATION,
}

HISTORICAL_FILES = {
    "environment.txt", "resources.tsv", "wsl_resources.txt",
    "concurrency.json", "benchmark.stderr.log", "start.txt",
    "end.txt", "exit_code.txt",
}
CONDITION_PATTERNS = (
    r"Linux .*",
    r"Architecture:.*",
    r"CPU\(s\):.*",
    r"Model name:.*",
    r"Mem:\s+(\d+).*",
    r"Swap:\s+(\d+).*",
    r"Docker version .*",
    r"Docker Compose version .*",
    r"CPUs=.*",
    r"/ml-security-center-(?:inference|web)-1 image=.*",
    r"[0-9a-f]{64}  (?:compose\.yaml|inference/\S+|benchmarks/benchmark_latency\.py)",
)


def schedule():
    for repetition in range(1, REPETITIONS + 1):
        rotation = (repetition - 1) % len(LEVELS)
        scenarios = ("E1", "E2") if repetition % 2 else ("E2", "E1")
        for concurrency in LEVELS[rotation:] + LEVELS[:rotation]:
            for scenario in scenarios:
                yield scenario, concurrency, repetition


def encode(value):
    return json.dumps(value, separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(content):
    return hashlib.sha256(content).hexdigest()


def write_json(path, value):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        temporary = Path(output.name)
        try:
            output.write(encode(value))
            output.flush()
            os.fsync(output.fileno())
            output.close()
            os.replace(temporary, path)
            if os.name == "posix":
                folder = os.open(path.parent, os.O_RDONLY)
                try:
                    os.fsync(folder)
                finally:
                    os.close(folder)
        finally:
            temporary.unlink(missing_ok=True)


def validate_run(run, expected):
    actual = run["scenario"], run["concurrency"], run["repetition"]
    if actual != expected or run["status"] != "COMPLETED":
        raise ValueError(f"Ventana incompatible con el protocolo: {actual}")
    duration = run["duration_s"]
    rows = run["samples"]
    started = datetime.fromisoformat(run["started_utc"])
    ended = datetime.fromisoformat(run["ended_utc"])
    if not DURATION <= duration <= DURATION + 6 or ended <= started or not rows:
        raise ValueError(f"Intervalo de medición inválido: {actual}")
    if {row["worker_id"] for row in rows} != set(range(1, actual[1] + 1)):
        raise ValueError(f"Trabajadores incompletos: {actual}")
    if run["summary"] != summarize(rows, duration):
        raise ValueError(f"Resumen incompatible con las muestras: {actual}")


def verify_monitoring(segment, run, max_gap=15):
    started = datetime.fromisoformat(run["started_utc"])
    ended = datetime.fromisoformat(run["ended_utc"])
    streams = {
        "Windows": [], "WSL": [],
        "ml-security-center-web-1": [], "ml-security-center-inference-1": [],
    }
    for line in (segment / "windows_resources.csv").read_text().splitlines()[1:]:
        parts = line.split(",")
        if len(parts) == 3 and all(value.isdecimal() for value in parts[1:]):
            streams["Windows"].append(datetime.fromisoformat(parts[0]))
    for line in (segment / "wsl_resources.txt").read_text().splitlines():
        if match := re.search(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$", line):
            streams["WSL"].append(datetime.fromisoformat(match[0]).replace(tzinfo=timezone.utc))
    for line in (segment / "resources.tsv").read_text().splitlines()[1:]:
        parts = line.split("\t")
        if len(parts) == 6 and parts[1] in streams and parts[5].isdecimal():
            streams[parts[1]].append(datetime.fromisoformat(parts[0]))

    coverage = {}
    for name, timestamps in streams.items():
        during = sorted(set(stamp for stamp in timestamps if started <= stamp <= ended))
        bounds = [started, *during, ended]
        gap = max((right - left).total_seconds() for left, right in zip(bounds, bounds[1:]))
        if not during or gap > max_gap:
            raise ValueError(f"Cobertura insuficiente de {name}: {len(during)} muestras, brecha {gap:.3f} s")
        coverage[name] = {"samples": len(during), "max_gap_s": gap}
    return coverage


def load_history(folder):
    manifest = (folder / "SHA256SUMS").read_bytes()
    entries = {}
    for line in manifest.decode("ascii").splitlines():
        checksum, name = line.split("  ", 1)
        if name not in HISTORICAL_FILES or name in entries:
            raise ValueError(f"Entrada histórica inesperada: {name}")
        if digest((folder / name).read_bytes()) != checksum:
            raise ValueError(f"SHA-256 histórico incompatible: {name}")
        entries[name] = checksum
    if entries.keys() != HISTORICAL_FILES:
        raise ValueError("El manifiesto histórico está incompleto")

    report = json.loads((folder / "concurrency.json").read_bytes())
    if any(report[key] != value for key, value in PROTOCOL.items()):
        raise ValueError("El informe histórico tiene otro protocolo")
    runs = report["runs"]
    if report["status"] != "ABORTED" or len(runs) != 8:
        raise ValueError("Se esperaban las ocho ventanas históricas de MVP.05.04")
    for run, expected in zip(runs, schedule()):
        validate_run(run, expected)
    return report, digest(manifest)


def conditions(path):
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    matches = [tuple(sorted(
        match.group(1) if match.lastindex else match.group()
        for line in lines if (match := re.fullmatch(pattern, line))
    )) for pattern in CONDITION_PATTERNS]
    if [len(group) for group in matches] != [1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 5]:
        raise ValueError(f"Evidencia del entorno incompleta: {path.name}")
    return matches


def compare_conditions(historical, current):
    baseline = conditions(historical)
    observed = conditions(current)
    differences = [
        pattern for pattern, before, after in zip(CONDITION_PATTERNS, baseline, observed)
        if before != after
    ]
    if differences:
        raise ValueError("Condiciones incompatibles: " + ", ".join(differences))
    return digest(encode(observed))


def emit_progress(message):
    logging.info(message)


def checkpoint_path(state, index):
    return state / f"ventana_{index:02d}.json"


def load_checkpoints(state, runs, plan, protocol_id, environment_hash):
    for index, expected in enumerate(plan[len(runs):], start=len(runs) + 1):
        path = checkpoint_path(state, index)
        if not path.exists():
            if any(checkpoint_path(state, i).exists() for i in range(index + 1, len(plan) + 1)):
                raise ValueError("Hay un salto en la secuencia de ventanas persistidas")
            break
        checkpoint = json.loads(path.read_bytes())
        payload = checkpoint["data"]
        if (
            checkpoint["sha256"] != digest(encode(payload))
            or payload["protocol_id"] != protocol_id
        ):
            raise ValueError(f"Huella incompatible en {path.name}")
        run = payload["run"]
        validate_run(run, expected)
        segment = payload["segment"]
        if not re.fullmatch(r"sesion_\d{8}T\d{6}Z_[A-Za-z0-9]+", segment):
            raise ValueError(f"Sesión incompatible en {path.name}")
        if digest(encode(conditions(state / segment / "environment.txt"))) != environment_hash:
            raise ValueError(f"Entorno incompatible en {path.name}")
        verify_monitoring(state / segment, run)
        runs.append(run)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("historical", type=Path)
    parser.add_argument("state", type=Path)
    parser.add_argument("segment", type=Path)
    args = parser.parse_args()
    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s",
        handlers=[
            logging.StreamHandler(sys.stderr),
            logging.FileHandler(args.segment / "benchmark.stderr.log", encoding="utf-8"),
        ],
    )
    try:
        return execute(args)
    except Exception:
        logging.exception("La sesión de MVP.05.04 se detuvo")
        return 1


def execute(args):
    interrupted = Event()
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: interrupted.set())

    historical, historical_hash = load_history(args.historical)
    environment_hash = compare_conditions(
        args.historical / "environment.txt", args.segment / "environment.txt"
    )
    protocol_id = digest(encode((PROTOCOL, historical_hash, environment_hash)))
    plan = list(schedule())
    runs = historical["runs"].copy()
    load_checkpoints(args.state, runs, plan, protocol_id, environment_hash)
    report = {
        **PROTOCOL,
        "timestamp_utc": historical["timestamp_utc"],
        "historical_manifest_sha256": historical_hash,
        "environment_sha256": environment_hash,
        "historical_windows": len(historical["runs"]),
        "runs": runs,
        "status": "ABORTED",
    }

    emit_progress(f"MVP.05.04 | {len(runs)}/{len(plan)} ventanas recuperadas")
    try:
        for index, (scenario, concurrency, repetition) in enumerate(
            plan[len(runs):], start=len(runs) + 1
        ):
            if interrupted.is_set():
                break
            label = f"{index}/{len(plan)} | {scenario} | C={concurrency} | R={repetition}"
            emit_progress(f"{label} | iniciando")
            run = run_experiment(scenario, concurrency, repetition, interrupted)
            if run["status"] != "COMPLETED":
                write_json(args.segment / "intento_incompleto.json", run)
                emit_progress(f"{label} | {run['status']}")
                break
            validate_run(run, (scenario, concurrency, repetition))
            try:
                verify_monitoring(args.segment, run)
            except ValueError:
                write_json(args.segment / "intento_incompleto.json", run)
                raise
            payload = {"protocol_id": protocol_id, "segment": args.segment.name, "run": run}
            write_json(
                checkpoint_path(args.state, index),
                {"data": payload, "sha256": digest(encode(payload))},
            )
            runs.append(run)
            emit_progress(f"{label} | guardada | {run['summary']['requests']} solicitudes")

        if len(runs) == len(plan):
            report["status"] = (
                "PASS" if all(run["summary"]["errors"] == 0 for run in runs)
                else "COMPLETED_WITH_ERRORS"
            )
        elif interrupted.is_set():
            report["status"] = "INTERRUPTED"
    finally:
        report["aggregate"] = aggregate_results(runs)
        report["ended_utc"] = utc_now()
        write_json(args.state / "concurrency.json", report)

    if interrupted.is_set() and len(runs) < len(plan):
        return 130
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

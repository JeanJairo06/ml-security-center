
import json
import time

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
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


def warmup_worker(worker, scenario):

    client, token = worker

    for _ in range(WARMUP):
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
):

    client, token = worker
    rows = []
    consecutive_errors = 0

    while (
        not stop.is_set()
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
):

    workers = [
        prepare_worker(scenario)
        for _ in range(concurrency)
    ]

    stop = Event()

    with ThreadPoolExecutor(
        max_workers=concurrency
    ) as executor:

        warmups = list(executor.map(
            lambda worker: warmup_worker(
                worker, scenario
            ),
            workers,
        ))

        if not all(
            result["success"] for result in warmups
        ):
            return {
                "scenario": scenario,
                "concurrency": concurrency,
                "repetition": repetition,
                "status": "WARMUP_FAILED",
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
        "scenario": scenario,
        "concurrency": concurrency,
        "repetition": repetition,
        "started_utc": started_utc,
        "ended_utc": utc_now(),
        "duration_s": duration,
        "status": (
            "ABORTED"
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
                and "samples" in run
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


def main():

    report = {
        "experiment": "MVP.05.04",
        "timestamp_utc": utc_now(),
        "candidate": "F03",
        "bundle_version": "1.2",
        "condition": "C01",
        "concurrency_levels": LEVELS,
        "repetitions": REPETITIONS,
        "warmup_per_worker": WARMUP,
        "duration_per_run_s": DURATION,
        "status": "ABORTED",
        "runs": [],
    }

    try:

        for repetition in range(
            1, REPETITIONS + 1
        ):

            # Rotar los niveles de concurrencia.
            rotation = (repetition - 1) % len(LEVELS)

            levels = (
                LEVELS[rotation:]
                + LEVELS[:rotation]
            )

            scenarios = (
                ("E1", "E2")
                if repetition % 2
                else ("E2", "E1")
            )

            for concurrency in levels:

                for scenario in scenarios:

                    result = run_experiment(
                        scenario,
                        concurrency,
                        repetition,
                    )

                    report["runs"].append(result)

                    if result["status"] != "COMPLETED":
                        raise RuntimeError(
                            "Evaluación interrumpida"
                        )

        report["status"] = (
            "PASS"
            if all(
                run["summary"]["errors"] == 0
                for run in report["runs"]
            )
            else "COMPLETED_WITH_ERRORS"
        )

    except Exception as error:

        report["error_type"] = type(error).__name__

    finally:

        report["aggregate"] = aggregate_results(
            report["runs"]
        )

        report["ended_utc"] = utc_now()

        print(json.dumps(
            report,
            separators=(",", ":"),
            allow_nan=False,
        ))

    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

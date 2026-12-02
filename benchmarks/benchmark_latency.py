
import json
import math
import statistics
import time

from datetime import datetime, timezone
from html.parser import HTMLParser
from http.cookiejar import CookieJar
from urllib.error import HTTPError
from urllib.request import (
    Request,
    build_opener,
    HTTPCookieProcessor,
    ProxyHandler,
)


REPETITIONS = 5
WARMUP = 20
SAMPLES = 200
TIMEOUT = 5

TARGETS = {
    "E1": "http://inference:8000/api/v1/classify",
    "E2": "http://web:8000/laboratorio/clasificar",
}

PAYLOAD = json.dumps({
    "contract_version": "oe4.http.v1",
    "predictors": {
        "method": {
            "state": "present",
            "raw": "GET",
        },
        "path": {
            "state": "present",
            "raw": "/productos",
        },
        "query": {
            "state": "present",
            "raw": "categoria=libros",
        },
        "body": {
            "state": "absent",
            "raw": None,
        },
    },
}).encode("utf-8")


class TokenParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.token = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)

        if (
            tag == "input"
            and attributes.get("name") == "_token"
        ):
            self.token = attributes.get("value")


def prepare_client():
    client = build_opener(
        ProxyHandler({}),
        HTTPCookieProcessor(CookieJar()),
    )

    with client.open(
        "http://web:8000/laboratorio",
        timeout=TIMEOUT,
    ) as response:
        parser = TokenParser()
        parser.feed(response.read().decode("utf-8"))

    if not parser.token:
        raise RuntimeError("Token CSRF no disponible")

    return client, parser.token


def measure(client, token, scenario):
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Connection": "close",
    }

    if scenario == "E2":
        headers["X-CSRF-TOKEN"] = token

    request = Request(
        TARGETS[scenario],
        data=PAYLOAD,
        headers=headers,
        method="POST",
    )

    started = time.perf_counter_ns()

    try:
        with client.open(
            request, timeout=TIMEOUT
        ) as response:
            content = response.read()
            status_code = response.status

        elapsed = (
            time.perf_counter_ns() - started
        ) / 1_000_000

        result = json.loads(content)

        if (
            status_code != 200
            or result.get("status") != "ok"
            or result.get("candidate_id") != "F03"
            or result.get("bundle_version") != "1.2"
            or result.get("contract_version")
                != "oe4.http.v1"
            or result.get("prediction")
                not in ("benign", "sqli", "xss")
        ):
            raise ValueError("Respuesta incompatible")

        timing = result["timing"]

        inference = float(timing["inference_ms"])
        processing = float(timing["processing_ms"])

        if (
            not math.isfinite(inference)
            or not math.isfinite(processing)
            or not 0 <= inference <= processing
        ):
            raise ValueError("Tiempos incompatibles")

        return {
            "success": True,
            "latency_ms": elapsed,
            "inference_ms": inference,
            "processing_ms": processing,
            "service_roundtrip_ms":
                result.get("service_roundtrip_ms"),
            "prediction": result["prediction"],
        }

    except HTTPError as error:
        error.close()
        return {
            "success": False,
            "error": f"HTTP_{error.code}",
        }

    except Exception as error:
        return {
            "success": False,
            "error": type(error).__name__,
        }


def percentile(values, p):
    ordered = sorted(values)
    index = (len(ordered) - 1) * p
    lower = math.floor(index)
    upper = math.ceil(index)

    return (
        ordered[lower]
        + (ordered[upper] - ordered[lower])
        * (index - lower)
    )


def summarize(rows, duration):
    successful = [
        row for row in rows if row["success"]
    ]

    values = [
        row["latency_ms"] for row in successful
    ]

    total = len(rows)
    errors = total - len(successful)

    result = {
        "requests": total,
        "successful": len(successful),
        "errors": errors,
        "error_rate_pct":
            100 * errors / total if total else None,
        "throughput_rps":
            len(successful) / duration
            if duration > 0 else None,
    }

    if values:
        result.update({
            "mean_ms": statistics.mean(values),
            "median_ms": statistics.median(values),
            "p95_ms": percentile(values, 0.95),
            "p99_ms": percentile(values, 0.99),
            "std_ms": statistics.pstdev(values),
            "min_ms": min(values),
            "max_ms": max(values),
            "mean_inference_ms": statistics.mean(
                row["inference_ms"]
                for row in successful
            ),
            "mean_processing_ms": statistics.mean(
                row["processing_ms"]
                for row in successful
            ),
        })

    return result


def main():
    client, token = prepare_client()

    report = {
        "experiment": "MVP.05.01",
        "timestamp_utc":
            datetime.now(timezone.utc).isoformat(),
        "candidate": "F03",
        "bundle_version": "1.2",
        "repetitions": REPETITIONS,
        "warmup": WARMUP,
        "samples_per_repetition": SAMPLES,
        "concurrency": 1,
        "runs": [],
    }

    for repetition in range(1, REPETITIONS + 1):
        # Alternar el orden reduce el sesgo temporal.
        scenarios = (
            ("E1", "E2")
            if repetition % 2
            else ("E2", "E1")
        )

        for scenario in scenarios:
            for _ in range(WARMUP):
                result = measure(
                    client, token, scenario
                )

                if not result["success"]:
                    report["status"] = "ABORTED"
                    report["warmup_error"] = result
                    report["scenario"] = scenario

                    print(json.dumps(report, indent=2))
                    return 1

            rows = []
            started = time.perf_counter()

            for _ in range(SAMPLES):
                result = measure(
                    client, token, scenario
                )

                rows.append(result)

                # Detener ante fallos consecutivos.
                if (
                    len(rows) >= 3
                    and all(
                        not row["success"]
                        for row in rows[-3:]
                    )
                ):
                    break

            duration = (
                time.perf_counter() - started
            )

            report["runs"].append({
                "scenario": scenario,
                "repetition": repetition,
                "duration_s": duration,
                "summary": summarize(rows, duration),
                "samples": rows,
            })

            if len(rows) != SAMPLES:
                report["status"] = "ABORTED"

                print(json.dumps(report, indent=2))
                return 1

    report["aggregate"] = {}

    for scenario in TARGETS:
        runs = [
            run for run in report["runs"]
            if run["scenario"] == scenario
        ]

        rows = [
            sample
            for run in runs
            for sample in run["samples"]
        ]

        duration = sum(
            run["duration_s"] for run in runs
        )

        report["aggregate"][scenario] = summarize(
            rows, duration
        )

    report["status"] = (
        "PASS"
        if all(
            result["errors"] == 0
            for result in report["aggregate"].values()
        )
        else "COMPLETED_WITH_ERRORS"
    )

    print(json.dumps(
        report,
        indent=2,
        allow_nan=False,
    ))

    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

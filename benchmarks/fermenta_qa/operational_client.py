"""Carga acotada y sondas declaradas: no lee solicitudes de Fermenta para generar eventos."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from http_client import FunctionalClient


class TimedClient(FunctionalClient):
    def __init__(self):
        super().__init__()
        self.record = False
        self.flow = None
        self.measurements = []

    def timed(self, kind, function, *args, **kwargs):
        started = time.perf_counter_ns()
        successful = False
        try:
            result = function(*args, **kwargs)
            successful = True
            return result
        finally:
            if self.record:
                self.measurements.append({"flow": self.flow, "kind": kind, "successful": successful,
                                          "ms": (time.perf_counter_ns() - started) / 1_000_000})

    def get(self, *args, **kwargs):
        return self.timed("get", super().get, *args, **kwargs)

    def update(self, *args, **kwargs):
        return self.timed("livewire_post", super().update, *args, **kwargs)


def submit_probe(credentials, probe):
    started = time.time()
    request = Request("http://observation-collector:8090/v1/observations", data=b"", method="POST", headers={
        "X-Integration-ID": credentials["integration_id"], "X-Integration-Key": credentials["integration_key"],
        "X-Observed-Method": probe["method"], "X-Observed-URI": probe["uri"],
        "X-Observed-Content-Length": probe["observed_content_length"],
    })
    try:
        with urlopen(request, timeout=3) as response:
            status = response.status
    except HTTPError as error:
        status = error.code
    except Exception:
        status = 0
    return {"status": status, "started": started, "completed": time.time()}


def main():
    credentials = json.load(sys.stdin)
    mode = credentials["mode"]
    if mode not in {"A", "B"}:
        raise ValueError("Modalidad fuera del protocolo")
    plan = json.loads(Path(__file__).with_name("operational_plan.json").read_text())
    client = TimedClient()
    client.login(credentials.pop("password"))
    client.record = True
    windows = []
    futures = []
    results = []
    started = time.time()
    with ThreadPoolExecutor(max_workers=plan["probe_sender_concurrency"]) as sender:
        for flow in plan["flows"]:
            if mode == "B":
                for _ in range(plan["probes_per_flow_in_B"]):
                    futures.append(sender.submit(submit_probe, credentials, plan["probe"]))
            client.flow = flow
            wall = time.time()
            tick = time.perf_counter_ns()
            error = None
            try:
                client.perform_flow(flow)
            except Exception as failure:
                error = type(failure).__name__
            duration = (time.perf_counter_ns() - tick) / 1_000_000
            windows.append([wall, time.time()])
            results.append({"flow": flow, "ms": duration, "error": error})
            time.sleep(plan["pause_after_each_flow_seconds"])
        probes = [future.result(timeout=plan["drain_timeout_seconds"]) for future in futures]
    print(json.dumps({"mode": mode, "started": started, "completed": time.time(),
                      "flow_results": results, "flow_windows": windows, "requests": client.measurements,
                      "probes": probes, "business_errors": sum(item["error"] is not None for item in results)}))


if __name__ == "__main__":
    main()

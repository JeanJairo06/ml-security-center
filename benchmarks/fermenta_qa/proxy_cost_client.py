"""Mismos seis flujos y reloj operativo; no crea sondas ni recibe claves ML."""

import json
from pathlib import Path
import socket
import sys
import time

from operational_client import TimedClient


def main():
    credentials = json.load(sys.stdin)
    if set(credentials) != {"password", "mode"} or credentials["mode"] not in {"E3", "E4"}:
        raise ValueError("Solo modalidad y contraseña QA ficticia; no se admiten claves de integración.")
    plan = json.loads(Path(__file__).with_name("operational_plan.json").read_text())
    client = TimedClient()
    client.login(credentials.pop("password"))
    client.record = True
    results = []
    windows = []
    started = time.time()
    for flow in plan["flows"]:
        client.flow = flow
        wall = time.time()
        tick = time.perf_counter_ns()
        error = None
        try:
            client.perform_flow(flow)
        except Exception as failure:
            error = type(failure).__name__
        results.append({"flow": flow, "ms": (time.perf_counter_ns() - tick) / 1_000_000, "error": error})
        windows.append([wall, time.time()])
        time.sleep(plan["pause_after_each_flow_seconds"])
    print(json.dumps({"mode": credentials["mode"], "started": started, "completed": time.time(),
        "resolved_server_address": socket.gethostbyname("app.fermenta.test"),
        "flow_results": results, "flow_windows": windows, "requests": client.measurements, "http_counts_including_login": client.counts,
        "business_errors": sum(item["error"] is not None for item in results),
        "observation_emitter_configured": False, "inference_client_configured": False}))


if __name__ == "__main__":
    main()

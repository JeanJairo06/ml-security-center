"""Mismos seis flujos y reloj operativo; no crea sondas ni recibe claves ML."""

import json
from pathlib import Path
import resource
import socket
import sys
import time

from operational_client import TimedClient


def main(*, fail_fast=False):
    credentials = json.load(sys.stdin)
    if set(credentials) != {"password", "mode"} or credentials["mode"] not in {"E3", "E4"}:
        raise ValueError("Solo modalidad y contraseña QA ficticia; no se admiten claves de integración.")
    plan = json.loads(Path(__file__).with_name("operational_plan.json").read_text())
    client = TimedClient()
    login_error = None
    try:
        client.login(credentials.pop("password"))
    except Exception as failure:
        login_error = type(failure).__name__
    client.record = True
    results = []
    windows = []
    started = time.time()
    cpu_before = resource.getrusage(resource.RUSAGE_SELF)
    for flow in ([] if login_error else plan["flows"]):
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
        if error and fail_fast:
            break
        time.sleep(plan["pause_after_each_flow_seconds"])
    cpu_after = resource.getrusage(resource.RUSAGE_SELF)
    print(json.dumps({"mode": credentials["mode"], "started": started, "completed": time.time(),
        "resolved_server_address": socket.gethostbyname("app.fermenta.test"),
        "flow_results": results, "flow_windows": windows, "requests": client.measurements, "http_counts_including_login": client.counts,
        "business_errors": int(login_error is not None) + sum(item["error"] is not None for item in results),
        "login_error_type": login_error, "fail_fast": fail_fast,
        "generator": {"user_cpu_seconds_excluding_login": cpu_after.ru_utime - cpu_before.ru_utime,
            "system_cpu_seconds_excluding_login": cpu_after.ru_stime - cpu_before.ru_stime,
            "max_rss_platform_units_including_login": cpu_after.ru_maxrss,
            "platform": sys.platform, "scope": "Proceso cliente separado de la pila; CPU incluye pausas, RSS es máximo de vida del proceso."},
        "observation_emitter_configured": False, "inference_client_configured": False}))


if __name__ == "__main__":
    main()

"""Evaluación preliminar ABBA acotada; nunca intercepta tráfico ni modifica captura."""

from collections import Counter
from datetime import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import re
import secrets
import statistics
import subprocess
import sys
import threading
import time

os.environ.setdefault("FERMENTA_QA_SECRETS", "/tmp/opencode/oe604-operational-private")
import http_session as qa_session

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PLAN_BYTES = (HERE / "operational_plan.json").read_bytes()
PLAN = json.loads(PLAN_BYTES)
PRIVATE = qa_session.PRIVATE
INTEGRATION = None


def command(arguments, input=None):
    return subprocess.run(arguments, cwd=ROOT, text=True, input=input, capture_output=True, check=True)


def ml(*arguments, input=None):
    return command(["docker", "compose", "--env-file", str(PRIVATE / "ml.env"), "-f", str(ROOT / "compose.yaml"),
                    "-f", str(PRIVATE / "ml-override.json"), *arguments], input=input)


def qa(*arguments, input=None):
    environment = {**os.environ, "FERMENTA_QA_DIRECTORY": str(qa_session.QA), "FERMENTA_QA_SECRETS": str(PRIVATE)}
    return subprocess.run(["docker", "compose", "-f", str(qa_session.COMPOSE), "-f", str(HERE / "compose.operational.yaml"),
                           *arguments], cwd=ROOT, env=environment, text=True, input=input,
                          capture_output=True, check=True)


def php(script):
    result = qa("exec", "-T", "--user", "1000:1000", "--env", "HOME=/tmp", "php", "php", "artisan", "tinker",
                "--execute", 'try { require "/qa/' + script + '"; } catch (\\Throwable $error) { fwrite(STDERR, "QA fixture/check failed\\n"); exit(1); }')
    return json.loads(next(line for line in result.stdout.splitlines() if line.startswith("{")))


def integration_action(action, display_name="Fermenta QA operativa preliminar"):
    code = '''
import json, os, sys
from urllib.request import Request, urlopen
action, identity, display_name = json.load(sys.stdin)
headers = {"X-OE6-Admin-Key": os.environ["OE6_ADMIN_API_TOKEN"], "Content-Type": "application/json"}
base = "http://127.0.0.1:8090/v1/admin/applications"
if action == "register":
    req = Request(base, data=json.dumps({"display_name":display_name, "authorization_confirmed":True}).encode(), headers=headers, method="POST")
else:
    req = Request(base + "/" + identity, data=b'{"status":"revoked"}', headers=headers, method="PATCH")
with urlopen(req, timeout=5) as response:
    print(json.dumps(json.load(response)))
'''
    return json.loads(ml("exec", "-T", "observation-collector", "python", "-c", code,
                         input=json.dumps([action, INTEGRATION["integration_id"] if INTEGRATION else None, display_name])).stdout)


def ledger(after=0):
    code = '''
import json, sys
import app
identity, after = json.load(sys.stdin)
with app.open_database() as db:
    counters = dict(db.execute("SELECT name, count FROM observation_counters").fetchall())
    maximum = db.execute("SELECT COALESCE(MAX(rowid),0) FROM observation_results WHERE integration_id = ?", (identity,)).fetchone()[0]
    rows = db.execute("SELECT status, prediction, occurred_at, completed_at, inference_ms, queue_ms, observation_ms FROM observation_results WHERE integration_id = ? AND rowid > ?", (identity, after)).fetchall()
    application = dict(db.execute("SELECT integration_id, status FROM integration_applications WHERE integration_id = ?", (identity,)).fetchone())
print(json.dumps({"counters":counters,"maximum":maximum,"rows":[dict(row) for row in rows],"application":application}))
'''
    return json.loads(ml("exec", "-T", "observation-collector", "python", "-c", code,
                         input=json.dumps([INTEGRATION["integration_id"], after])).stdout)


def describe(values):
    if not values:
        return {"n": 0, "mean": None, "median": None, "p95": None, "min": None, "max": None}
    values = sorted(values)
    return {"n": len(values), "mean": round(statistics.mean(values), 4),
            "median": round(statistics.median(values), 4),
            "p95": round(values[math.ceil(.95 * len(values)) - 1], 4),
            "min": round(values[0], 4), "max": round(values[-1], 4)}


class Resources:
    def __init__(self, names):
        self.rows = []
        self.decode_errors = 0
        self.process = subprocess.Popen(["docker", "stats", "--format", "{{json .}}", *names],
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.thread = threading.Thread(target=self.collect, daemon=True)
        self.thread.start()

    def collect(self):
        for line in self.process.stdout:
            line = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", line).strip()
            if not line:
                continue
            try:
                entry = json.loads(line[line.index("{"):])
                amount = entry["MemUsage"].split("/")[0].strip()
                match = re.fullmatch(r"([\d.]+)([A-Za-z]+)", amount)
                factors = {"B": 1 / 1048576, "KiB": 1 / 1024, "MiB": 1, "GiB": 1024}
                self.rows.append({"at": time.time(), "service": entry["Name"],
                                  "cpu_percent": float(entry["CPUPerc"].rstrip("%")),
                                  "used_mib": float(match[1]) * factors[match[2]]})
            except (ValueError, KeyError, TypeError, AttributeError):
                self.decode_errors += 1
                continue

    def close(self):
        self.process.terminate()
        self.process.wait(timeout=10)
        self.thread.join(timeout=10)


def restore():
    qa("stop", "queue")
    qa("exec", "-T", "mysql", "sh", "-c", 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root oe604_fermenta_qa',
       input=(PRIVATE / "baseline.sql").read_text())
    qa("exec", "-T", "redis", "sh", "-c", 'REDISCLI_AUTH="$REDIS_PASSWORD" redis-cli FLUSHALL')
    qa("start", "queue")


def run_phase(label, mode, password):
    restore()
    before = ledger()
    result = qa("run", "--rm", "-T", "client", input=json.dumps({"password": password, "mode": mode, **INTEGRATION}))
    client = json.loads(next(line for line in result.stdout.splitlines() if line.startswith("{")))
    expected = 12 if mode == "B" else 0
    deadline = time.monotonic() + PLAN["drain_timeout_seconds"]
    while True:
        after = ledger(before["maximum"])
        pending = [row for row in after["rows"] if row["status"] in {"queued", "processing"}]
        if len(after["rows"]) >= expected and not pending:
            break
        if time.monotonic() > deadline:
            break
        time.sleep(.2)
    checks = php("verify_http.php")
    delta_names = ("receiver_calls", "eligible", "admitted", "processed", "rejected_unauthorized")
    return {"label": label, "mode": mode, "client": client, "postconditions": checks,
            "counter_deltas": {name: after["counters"].get(name, 0) - before["counters"].get(name, 0) for name in delta_names},
            "rows": after["rows"]}


def summarize(phases, resources):
    summary = {}
    for mode in ("A", "B"):
        selected = [phase for phase in phases if phase["mode"] == mode]
        clients = [phase["client"] for phase in selected]
        rows = [row for phase in selected for row in phase["rows"]]
        samples = [row for row in resources if any(client["started"] <= row["at"] <= client["completed"] for client in clients)]
        services = {}
        for service in sorted({row["service"] for row in samples}):
            points = [row for row in samples if row["service"] == service]
            services[service] = {"samples": len(points), "cpu_percent_mean": round(statistics.mean(p["cpu_percent"] for p in points), 4),
                                 "cpu_percent_max": max(p["cpu_percent"] for p in points),
                                 "used_mib_mean": round(statistics.mean(p["used_mib"] for p in points), 3),
                                 "used_mib_max": max(p["used_mib"] for p in points)}
        overlapping = 0
        for row in rows:
            start = datetime.fromisoformat(row["occurred_at"]).timestamp()
            end = datetime.fromisoformat(row["completed_at"]).timestamp() if row["completed_at"] else start
            overlapping += any(start <= window[1] and end >= window[0] for client in clients for window in client["flow_windows"])
        summary[mode] = {
            "runs": len(selected), "business_errors": sum(client["business_errors"] for client in clients),
            "postconditions_all_passed": all(phase["postconditions"]["all_passed"] for phase in selected),
            "business_http_ms": describe([entry["ms"] for client in clients for entry in client["requests"]]),
            "flows_ms": {flow: describe([entry["ms"] for client in clients for entry in client["flow_results"] if entry["flow"] == flow]) for flow in PLAN["flows"]},
            "counter_deltas": {name: sum(phase["counter_deltas"][name] for phase in selected) for name in selected[0]["counter_deltas"]},
            "probe_acknowledgements": dict(Counter(str(probe["status"]) for client in clients for probe in client["probes"])),
            "persisted_states": dict(Counter(row["status"] for row in rows)),
            "prediction_counts": dict(Counter(row["prediction"] or "unclassified" for row in rows)),
            "observation_ms": describe([row["observation_ms"] for row in rows if row["observation_ms"] is not None]),
            "queue_ms": describe([row["queue_ms"] for row in rows if row["queue_ms"] is not None]),
            "inference_ms": describe([row["inference_ms"] for row in rows if row["inference_ms"] is not None]),
            "events_with_admission_completion_interval_overlapping_flow": overlapping,
            "resources": services,
        }
    return summary


def main():
    global INTEGRATION
    output = Path(sys.argv[1])
    if output.exists():
        raise ValueError("No se sobrescribe evidencia existente.")
    phases = []
    sampler = None
    private_created = ml_started = qa_started = False
    report = {"evidence_id": "OE604-OPERATIVE-PRELIMINARY-20261207", "plan": PLAN,
              "plan_sha256": hashlib.sha256(PLAN_BYTES).hexdigest(), "reference_commit": "d051323",
              "fermenta_commit": "fb7e385", "definitive_e3_e4_e5": False}
    if len(sys.argv) > 2:
        report["resource_supplement_for"] = sys.argv[2]
        report["repeat_reason"] = "Primera captura de recursos vacía por secuencias ANSI de Docker; repetición instrumentada sin alterar plan ni seleccionar por latencias."
    try:
        qa_session.prepare()
        private_created = True
        hashed = command(["php", "-r", 'print(password_hash(trim(stream_get_contents(STDIN)), PASSWORD_BCRYPT));'], input=secrets.token_hex(24)).stdout
        qa_session.write_private("ml.env", f"OE6_ADMIN_API_TOKEN='{secrets.token_hex(32)}'\nOE6_ADMIN_PASSWORD_HASH='{hashed}'\nOE6_REDIS_PASSWORD='{secrets.token_hex(32)}'\n")
        qa_session.write_private("ml-override.json", json.dumps({"services": {"web": {"environment": {"APP_DEBUG": "false"}}}}))
        ml_started = True
        ml("up", "-d", "--no-build", "--wait", "web", "inference", "observation-collector", "observation-worker", "observation-redis")
        qa_started = True
        qa("up", "-d", "mysql", "redis", "php", "reverb", "queue", "nginx")
        qa("exec", "-T", "--user", "1000:1000", "php", "php", "artisan", "migrate", "--force", "--no-interaction")
        php("seed_http.php")
        INTEGRATION = integration_action("register")
        qa_session.write_private("integration.json", json.dumps(INTEGRATION))
        snapshot = qa("exec", "-T", "mysql", "sh", "-c", 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysqldump -u root --single-transaction --no-tablespaces --set-gtid-purged=OFF oe604_fermenta_qa').stdout
        qa_session.write_private("baseline.sql", snapshot)
        report["mysql_baseline_sha256"] = hashlib.sha256(snapshot.encode()).hexdigest()
        state = json.loads((PRIVATE / "state.json").read_text())
        names = []
        for project in ("oe604-fermenta-http", "ml-security-center"):
            names.extend(command(["docker", "ps", "--filter", "label=com.docker.compose.project=" + project, "--format", "{{.Names}}"] ).stdout.split())
        if len(names) != 11:
            raise RuntimeError("La evaluación requiere los once servicios previstos activos.")
        engine = command(["docker", "info", "--format", "{{.NCPU}} {{.MemTotal}} {{.OSType}}"] ).stdout.split()
        report["engine"] = {"cpus": int(engine[0]), "memory_limit_bytes": int(engine[1]), "os_type": engine[2]}
        report["runtime_images"] = {name: command(["docker", "inspect", "--format", "{{.Image}}", name]).stdout.strip() for name in names}
        sampler = Resources(names)
        warmup = run_phase("warmup", "B", state["password"])
        report["warmup"] = {"business_errors": warmup["client"]["business_errors"], "postconditions": warmup["postconditions"],
                            "counter_deltas": warmup["counter_deltas"], "persisted_states": dict(Counter(row["status"] for row in warmup["rows"]))}
        print("Calentamiento terminado; excluido de los resultados medidos.", flush=True)
        for index, mode in enumerate(PLAN["measured_order"], 1):
            phase = run_phase(f"run-{index}", mode, state["password"])
            phases.append(phase)
            print(json.dumps({"run": index, "mode": mode, "business_errors": phase["client"]["business_errors"],
                              "consistent": phase["postconditions"]["all_passed"], "counter_deltas": phase["counter_deltas"]}), flush=True)
        sampler.close()
        report["modalities"] = summarize(phases, sampler.rows)
        report["resource_instrumentation"] = {
            "ansi_control_sequences_removed": True,
            "sample_rows": len(sampler.rows), "decode_errors": sampler.decode_errors,
            "services_with_samples_per_mode": {mode: len(data["resources"]) for mode, data in report["modalities"].items()},
            "complete_service_coverage": all(len(data["resources"]) == 11 for data in report["modalities"].values()),
        }
        report["run_summaries"] = [{"label": phase["label"], "mode": phase["mode"],
                                    "http_ms": describe([r["ms"] for r in phase["client"]["requests"]]),
                                    "business_errors": phase["client"]["business_errors"],
                                    "consistent": phase["postconditions"]["all_passed"], "counter_deltas": phase["counter_deltas"]} for phase in phases]
        report["execution_completed"] = True
    finally:
        if sampler and sampler.process.poll() is None:
            sampler.close()
        cleanup_errors = []
        if INTEGRATION:
            try:
                integration_action("revoke")
                final = ledger()
                report["integration"] = {**final["application"], "total_rows_including_warmup": len(final["rows"]),
                                          "total_states": dict(Counter(row["status"] for row in final["rows"]))}
            except Exception as error:
                cleanup_errors.append("revocation:" + type(error).__name__)
        if qa_started:
            try:
                qa("down", "-v")
                report["qa_temporary_stack_removed"] = True
            except Exception as error:
                cleanup_errors.append("qa_shutdown:" + type(error).__name__)
        if ml_started:
            try:
                ml("down")
                report["ml_historical_volumes_preserved"] = True
            except Exception as error:
                cleanup_errors.append("ml_shutdown:" + type(error).__name__)
        report["cleanup_errors"] = cleanup_errors
        report["measured_runs_completed"] = len(phases)
        with output.open("x") as stream:
            json.dump(report, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        if private_created and not cleanup_errors:
            for path in PRIVATE.iterdir():
                if path.is_file():
                    path.unlink()
        print("Cierre registrado; comprobar estado de revocación y limpieza en el resumen.", flush=True)


if __name__ == "__main__":
    main()

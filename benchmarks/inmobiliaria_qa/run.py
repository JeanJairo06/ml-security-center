"""Portabilidad QA Django/PostgreSQL y sondas explícitas; nunca evalúa el banco nuevo."""

from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SOURCE_REPO = ROOT.parent / "inmobiliaria"
QA_SOURCE = Path("/tmp/opencode/inmobiliaria-qa-8c02e56")
PRIVATE = Path("/tmp/opencode/inmobiliaria-oe604-private")
sys.path.insert(0, str(ROOT / "benchmarks/fermenta_qa"))
import operational_run as shared
shared.PRIVATE = PRIVATE

sys.path.insert(0, str(HERE))
import collection as bank


def run(arguments, input=None, binary=False):
    return subprocess.run(arguments, cwd=ROOT, input=input, text=not binary, capture_output=True, check=True)


def qa(*arguments, input=None, binary=False):
    environment = {**os.environ, "INMOBILIARIA_QA_PRIVATE": str(PRIVATE), "INMOBILIARIA_QA_SOURCE": str(QA_SOURCE)}
    return subprocess.run(["docker", "compose", "-f", str(HERE / "compose.qa.yaml"), *arguments], cwd=ROOT,
                          env=environment, input=input, text=not binary, capture_output=True, check=True)


def write(name, value):
    descriptor = os.open(PRIVATE / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(value if isinstance(value, bytes) else value.encode())


def manage(*arguments):
    return qa("run", "--rm", "-T", "app", "uv", "run", "--no-sync", "python", "manage.py", *arguments)


def shell(file):
    result = manage("shell", "--command", 'exec(compile(open("/qa/' + file + '").read(), "/qa/' + file + '", "exec"), {"__name__":"__main__"})')
    return json.loads(next(line for line in result.stdout.splitlines() if line.startswith("{")))


def other_counts():
    code = 'import json,app;\nwith app.open_database() as db:\n print(json.dumps(dict(db.execute("SELECT integration_id,COUNT(*) FROM observation_results GROUP BY integration_id").fetchall())))'
    return json.loads(shared.ml("exec", "-T", "observation-collector", "python", "-c", code).stdout)


def main():
    output = Path(sys.argv[1])
    if output.exists():
        raise ValueError("No se sobrescribe evidencia existente.")
    if not QA_SOURCE.is_dir() or list(QA_SOURCE.glob(".env*")):
        raise ValueError("Se requiere copia del commit autorizado sin archivos .env.")
    PRIVATE.mkdir(mode=0o700, exist_ok=True)
    if any(PRIVATE.iterdir()):
        raise ValueError("El directorio privado debe estar vacío.")
    PRIVATE.chmod(0o700)
    QA_SOURCE.chmod(0o700)
    state = {name: secrets.token_hex(24) for name in ("password", "postgres_password")}
    write("state.json", json.dumps(state))
    write("postgres.env", f"POSTGRES_DB=inmobiliaria_oe604_qa\nPOSTGRES_USER=qa\nPOSTGRES_PASSWORD={state['postgres_password']}\n")
    app = {"DJANGO_SETTINGS_MODULE": "qa_settings", "DJANGO_SECRET_KEY": secrets.token_hex(32),
           "DATABASE_URL": f"postgresql://qa:{state['postgres_password']}@db:5432/inmobiliaria_oe604_qa",
           "PYTHONPATH": "/qa:/workspace/inmobiliaria", "QA_HTTP_PASSWORD": state["password"],
           "UV_PROJECT_ENVIRONMENT": "/app/.venv", "UV_OFFLINE": "1", "UV_CACHE_DIR": "/tmp/uv-cache",
           "PYTHONDONTWRITEBYTECODE": "1", "PORT": "8000", "SENTRY_DSN": ""}
    write("app.env", "".join(f"{key}='{value}'\n" for key, value in app.items()))
    hashed = run(["php", "-r", 'print(password_hash(trim(stream_get_contents(STDIN)), PASSWORD_BCRYPT));'], input=secrets.token_hex(24)).stdout
    write("ml.env", f"OE6_ADMIN_API_TOKEN='{secrets.token_hex(32)}'\nOE6_ADMIN_PASSWORD_HASH='{hashed}'\nOE6_REDIS_PASSWORD='{secrets.token_hex(32)}'\n")
    write("ml-override.json", json.dumps({"services": {"web": {"environment": {"APP_DEBUG": "false"}}}}))
    report = {"evidence_id": "OE604-INMOBILIARIA-FUNCTIONAL-PORTABILITY", "reference_commit": "7c9f223",
              "source_commit": bank.COMMIT, "authorization": "Confirmación expresa del tesista en esta sesión: Autorizar 8c02e56.",
              "started_at_utc": datetime.now(timezone.utc).isoformat(),
              "new_collection_inference_executed": False, "fermenta_campaigns_repeated": False, "e3_e4_e5_executed": False}
    ml_started = qa_started = False
    try:
        ml_started = True
        shared.ml("up", "-d", "--no-build", "--wait", "web", "inference", "observation-collector", "observation-worker", "observation-redis")
        qa_started = True
        qa("up", "-d", "--wait", "db")
        manage("check")
        manage("migrate", "--noinput")
        version_code = 'import sys,json,tomllib; from importlib.metadata import version; lock=tomllib.load(open("uv.lock","rb")); names={"django","django-environ","gunicorn","psycopg","whitenoise","sentry-sdk","uuid6"}; rows=[{"package":p["name"],"locked":p["version"],"installed":version(p["name"])} for p in lock["package"] if p["name"] in names]; assert all(r["locked"]==r["installed"] for r in rows); print(json.dumps({"python":sys.version.split()[0],"locked_runtime_matches":rows}))'
        versions = manage("shell", "--command", version_code).stdout
        report["runtime_dependencies"] = json.loads(next(line for line in versions.splitlines() if line.startswith("{")))
        context = shell("fixture.py")
        controls = context["controls"]
        if not all(controls[key] for key in ("csrf_middleware", "auth_middleware", "workspace_middleware", "rate_limit_enabled")) or controls["debug"] or controls["csp_report_only"]:
            raise RuntimeError("La configuración QA no conserva los controles requeridos.")
        report["fixture"] = {key: context[key] for key in ("reference_date", "controls", "initial")}
        # Se sigue el formato de backup acreditado; no se repite una auditoría de restore.
        dump = qa("exec", "-T", "db", "sh", "-c", 'PGPASSWORD="$POSTGRES_PASSWORD" pg_dump -U qa -d inmobiliaria_oe604_qa --format=custom --no-owner --no-acl --schema=public', binary=True).stdout
        write("baseline.dump", dump)
        report["restorable_snapshot"] = {"sha256": hashlib.sha256(dump).hexdigest(), "format": "PostgreSQL custom, public schema, no owner/ACL", "restore_reaudit_performed": False}
        manage("collectstatic", "--noinput")
        manifest = bank.check() if bank.TARGET.exists() else bank.freeze(SOURCE_REPO, context["reference_date"])
        bank.check()
        report["collection"] = {"version": manifest["collection_version"], "sha256": manifest["collection_sha256"], "audit": manifest["audit"], "scope_ratification": "pending_tesista; no inference in this activity"}
        print("Banco congelado y validado por parser; no se ejecuta inferencia sobre él.", flush=True)
        baseline = other_counts()
        shared.INTEGRATION = shared.integration_action("register", "Inmobiliaria QA 8c02e56")
        write("integration.json", json.dumps(shared.INTEGRATION))
        initial_ledger = shared.ledger()
        qa("up", "-d", "app")
        # Readiness de aplicación nueva, no repetición de pruebas de infraestructura ML.
        time.sleep(2)
        result = qa("run", "--rm", "-T", "client", input=json.dumps({**context, **shared.INTEGRATION, "password": state["password"]}))
        client = json.loads(next(line for line in result.stdout.splitlines() if line.startswith("{")))
        report["http"] = client
        report["business"] = shell("verify.py")
        deadline = time.monotonic() + 20
        while True:
            ledger = shared.ledger()
            if len(ledger["rows"]) == 3 and all(row["status"] == "succeeded" for row in ledger["rows"]):
                break
            if time.monotonic() > deadline:
                break
            time.sleep(.2)
        after_counts = other_counts()
        after_counts.pop(shared.INTEGRATION["integration_id"], None)
        report["probe_circuit"] = {"planned": 3, "rows": len(ledger["rows"]),
                                   "states": dict(Counter(row["status"] for row in ledger["rows"])),
                                   "prediction_counts": dict(Counter(row["prediction"] or "unclassified" for row in ledger["rows"])),
                                   "scope": "reused profile probe, not Inmobiliaria requests nor new collection",
                                   "counter_deltas": {key: ledger["counters"].get(key, 0) - initial_ledger["counters"].get(key, 0) for key in ("receiver_calls", "eligible", "admitted", "processed")},
                                   "other_application_result_counts_unchanged": after_counts == baseline}
        if report["probe_circuit"]["states"] != {"succeeded": 3}:
            raise RuntimeError("El circuito no concilió las tres sondas.")
        matched = set(client["completed_operations"]) == {case["semantic_http_operation_key"] for case in json.loads((bank.TARGET / "collection.json").read_text())["scenarios"]}
        report["semantic_http_operation_keys_match_collection"] = matched
        report["runtime"] = {"app_image": run(["docker", "image", "inspect", "inmobiliaria:fase04", "--format", "{{.Id}}"]).stdout.strip(),
                             "postgres_image": run(["docker", "image", "inspect", "postgres:17-alpine", "--format", "{{.Id}}"]).stdout.strip(),
                             "django_stack": "Gunicorn/Django/PostgreSQL 17, WhiteNoise, private network, no host ports",
                             "postgres_version": qa("exec", "-T", "db", "postgres", "--version").stdout.strip()}
        report["execution_completed"] = True
        print(json.dumps({"http_operations": len(client["completed_operations"]), "postconditions": report["business"]["all_passed"], "probe_states": report["probe_circuit"]["states"]}), flush=True)
    finally:
        errors = []
        if shared.INTEGRATION:
            try:
                shared.integration_action("revoke")
                report["integration"] = shared.ledger()["application"]
            except Exception as error:
                errors.append("revocation:" + type(error).__name__)
        for name, started, action in (("qa", qa_started, lambda: qa("down", "-v")), ("ml", ml_started, lambda: shared.ml("down"))):
            if started:
                try:
                    action()
                except Exception as error:
                    errors.append(name + ":" + type(error).__name__)
        report["cleanup_errors"] = errors
        report["completed_at_utc"] = datetime.now(timezone.utc).isoformat()
        report["ml_historical_volumes_preserved"] = not errors
        with output.open("x") as stream:
            json.dump(report, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        if not errors:
            for path in PRIVATE.iterdir():
                if path.is_file():
                    path.unlink()
        print("Cierre y estado de identidad registrados; ver evidencia agregada.", flush=True)


if __name__ == "__main__":
    main()

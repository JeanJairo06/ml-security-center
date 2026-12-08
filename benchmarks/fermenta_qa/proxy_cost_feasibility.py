"""Una comprobación funcional E3 y una E4; no ejecuta la campaña propuesta ni ML."""

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import time

os.environ.setdefault("FERMENTA_QA_SECRETS", "/tmp/opencode/oe604-proxy-cost-private")
import http_session as session
from operational_run import Resources, describe

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "Fermenta"
COMMIT = "fb7e385b4451a2ef5887d2fb9f2941d3ab2c6789"
PROJECT = "oe604-fermenta-proxy-cost"
SERVICES = ("mysql", "redis", "php", "reverb", "queue", "nginx")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def command(arguments, input=None):
    return subprocess.run(arguments, cwd=ROOT, text=True, input=input, capture_output=True, check=True)


def qa(*arguments, input=None):
    environment = {**os.environ, "FERMENTA_QA_DIRECTORY": str(session.QA), "FERMENTA_QA_SECRETS": str(session.PRIVATE)}
    return subprocess.run(["docker", "compose", "-p", PROJECT, "-f", str(session.COMPOSE),
        "-f", str(HERE / "compose.proxy-cost.yaml"), *arguments], cwd=ROOT, env=environment,
        input=input, text=True, capture_output=True, check=True)


def php(script):
    result = qa("exec", "-T", "--user", "1000:1000", "--env", "HOME=/tmp", "php", "php", "artisan", "tinker",
        "--execute", 'try { require "/qa/' + script + '"; } catch (\\Throwable $error) { fwrite(STDERR, "QA check failed\\n"); exit(1); }')
    return json.loads(next(line for line in result.stdout.splitlines() if line.startswith("{")))


def source_tree():
    lines = command(["git", "-C", str(SOURCE), "ls-tree", "-r", COMMIT]).stdout.splitlines()
    blobs = {}
    for line in lines:
        metadata, name = line.split("\t", 1)
        if any(part.startswith(".env") for part in Path(name).parts):
            continue
        # Exclusiones export-ignore declaradas por .gitattributes en fb7e385.
        if name in {"CHANGELOG.md", ".styleci.yml"} or name.startswith(".github/"):
            continue
        mode, kind, expected = metadata.split()
        if kind != "blob":
            raise ValueError("No se admiten submódulos implícitos en la copia QA.")
        path = session.QA / name
        raw = os.readlink(path).encode() if mode == "120000" else path.read_bytes()
        actual = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if actual != expected:
            raise ValueError("La copia QA difiere del commit autorizado: " + name)
        blobs[name] = actual
    return {"tracked_files_verified": len(blobs), "git_blob_map_sha256": sha(json.dumps(blobs, sort_keys=True).encode()),
            "excluded": [".env*", ".github/", "CHANGELOG.md", ".styleci.yml (export-ignore)"]}


def original_worktree():
    return {"head": command(["git", "-C", str(SOURCE), "rev-parse", "HEAD"]).stdout.strip(),
        "status_sha256": sha(command(["git", "-C", str(SOURCE), "status", "--porcelain"]).stdout.encode()),
        "diff_sha256": sha(command(["git", "-C", str(SOURCE), "diff", "--binary", "HEAD"]).stdout.encode()),
        "untracked_sha256": {name: sha((SOURCE / name).read_bytes()) for name in command([
            "git", "-C", str(SOURCE), "ls-files", "--others", "--exclude-standard"]).stdout.splitlines()}}


def resources_summary(rows, start, end, names):
    result = {}
    for name in names:
        points = [p for p in rows if p["service"] == name and start <= p["at"] <= end]
        result[name] = {"samples": len(points),
            "cpu_percent_mean": round(statistics.mean(p["cpu_percent"] for p in points), 4) if points else None,
            "cpu_percent_max": max((p["cpu_percent"] for p in points), default=None),
            "used_mib_mean": round(statistics.mean(p["used_mib"] for p in points), 3) if points else None,
            "used_mib_max": max((p["used_mib"] for p in points), default=None)}
    return result


def main():
    output = Path(sys.argv[1])
    if output.exists():
        raise ValueError("No se sobrescribe ni se repite la evidencia de viabilidad.")
    if session.PRIVATE != Path("/tmp/opencode/oe604-proxy-cost-private"):
        raise ValueError("Se requiere el directorio privado exclusivo de esta actividad.")
    if command(["docker", "ps", "-q"]).stdout.strip():
        raise ValueError("La comprobación requiere ausencia de otras cargas Docker activas.")
    if command(["docker", "volume", "ls", "-q", "--filter", "label=com.docker.compose.project=" + PROJECT]).stdout.strip():
        raise ValueError("Se requiere un volumen QA nuevo.")
    if list(session.QA.glob(".env*")) or not (session.QA / "public/build/manifest.json").is_file():
        raise ValueError("Se requiere copia QA sin .env y con assets preparados.")
    before_source = source_tree()
    before_original = original_worktree()
    protected = [ROOT / name for name in ("inference/models/F03/model.joblib", "inference/models/F03/manifest.json",
        "benchmarks/fermenta_qa/benign_v1/collection.json", "benchmarks/fermenta_qa/benign_v1/freeze.json",
        "benchmarks/inmobiliaria_qa/benign_v1/collection.json", "benchmarks/inmobiliaria_qa/benign_v1/freeze.json",
        "reports/oe6/benign_v1_evaluation/results.json", "reports/oe6/inmobiliaria_benign_v1_evaluation/results.json")]
    before = {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in protected}
    report = {"evidence_id": "OE604-E3-E4-FUNCTIONAL-FEASIBILITY", "reference_commit": "9a02efb0b6163430e2a057d8f03f974809cc34c8",
        "source_commit": COMMIT, "started_at_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "Dos recorridos funcionales; no estimación confirmatoria del coste del proxy.",
        "functional_order": ["E3", "E4"], "full_suites_per_mode": 1, "warmup_suites": 0,
        "definitive_campaign_executed": False, "e5_executed": False, "oe602_closed": False,
        "observation_or_inference_services_started": False, "native_predictive_evaluations_repeated": False,
        "source_tree_before": before_source, "original_worktree_before": before_original,
        "protected_sha256_before": before, "modalities": {}, "timings_are_instrumentation_diagnostics_only": True,
        "code_sha256": {name: sha((HERE / name).read_bytes()) for name in ("proxy_cost_feasibility.py", "proxy_cost_client.py",
            "compose.proxy-cost.yaml", "proxy_only.conf", "verify_proxy_initial.php", "proxy_cost_plan.json", "proxy_cost_analysis.py", "http_client.py", "operational_client.py", "operational_run.py")}}
    with output.open("x") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
    started = private_created = False
    sampler = None
    try:
        composer = json.loads((session.QA / "composer.lock").read_text())
        installed = json.loads((session.QA / "vendor/composer/installed.json").read_text())["packages"]
        versions = {p["name"]: p["version"].lstrip("v") for p in installed}
        if any(versions.get(p["name"]) != p["version"].lstrip("v") for p in composer["packages"] + composer["packages-dev"]):
            raise ValueError("Dependencias PHP distintas del lock autorizado.")
        node_lock = json.loads((session.QA / "package-lock.json").read_text())["packages"]
        node_installed = json.loads((session.QA / "node_modules/.package-lock.json").read_text())["packages"]
        if any(name not in node_lock or p.get("version") != node_lock[name].get("version") for name, p in node_installed.items()):
            raise ValueError("Dependencias Node instaladas distintas del lock autorizado.")
        report["dependency_preparation"] = {"composer_packages_verified": len(composer["packages"] + composer["packages-dev"]),
            "installed_node_packages_verified": len(node_installed),
            "composer_lock_sha256": sha((session.QA / "composer.lock").read_bytes()),
            "package_lock_sha256": sha((session.QA / "package-lock.json").read_bytes()),
            "assets_manifest_sha256": sha((session.QA / "public/build/manifest.json").read_bytes()),
            "php_dependencies": "Copia de vendor local cotejada con los 162 paquetes lock, sin modificar original.",
            "asset_build": "Caché original discordante en axios/follow-redirects; preparación offline incompleta por tarballs/metadatos ausentes. npm ci exacto con scripts de instalación/auditoría deshabilitados y build en contenedor de construcción separado con acceso al registro, antes de crear secretos/datos QA; runtime QA solo en redes internas.",
            "dependency_versions_changed": False}
        session.prepare()
        private_created = True
        config_path = session.PRIVATE / "nginx.conf"
        config = config_path.read_text().replace("error_log /var/log/nginx/error.log crit;", "error_log /dev/null crit;")
        config = config.replace("fastcgi_buffers 16 16k;", "fastcgi_request_buffering off;\n        fastcgi_buffering off;\n        fastcgi_max_temp_file_size 0;\n        fastcgi_buffers 16 16k;")
        config_path.write_text(config)
        report["backend_deployment_config_sha256"] = sha(config.encode())
        report["engine"] = command(["docker", "info", "--format", "{{.NCPU}} {{.MemTotal}} {{.OSType}}"] ).stdout.strip()
        started = True
        qa("up", "-d", "--wait", "mysql", "redis", "php")
        qa("exec", "-T", "--user", "1000:1000", "php", "composer", "check-platform-reqs", "--no-interaction")
        qa("exec", "-T", "--user", "1000:1000", "php", "php", "artisan", "migrate", "--force", "--no-interaction")
        php("seed_http.php")
        baseline = qa("exec", "-T", "mysql", "sh", "-c", 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysqldump -u root --single-transaction --no-tablespaces --set-gtid-purged=OFF oe604_fermenta_qa').stdout
        session.write_private("baseline.sql", baseline)
        report["mysql_baseline_sha256"] = sha(baseline.encode())
        qa("up", "-d", "--wait", *SERVICES)
        report["baseline_fixture"] = php("verify_proxy_initial.php")
        state = json.loads((session.PRIVATE / "state.json").read_text())
        for mode in ("E3", "E4"):
            if mode == "E4":
                qa("up", "-d", "--wait", "gateway")
                effective = qa("exec", "-T", "gateway", "nginx", "-T", "-c", "/etc/nginx/proxy-only.conf").stdout
                if "mirror off;" not in effective or "observation-collector" in effective or "__oe6_observe" in effective or effective.count("proxy_pass ") != 1:
                    raise ValueError("El Gateway no está en modo proxy convencional exclusivo.")
                report["gateway_configuration"] = {"effective_sha256": sha(effective.encode()), "mirror_disabled": True,
                    "observer_upstreams": 0, "proxy_upstreams": 1, "integration_credentials_configured": False,
                    "request_buffering": False, "response_buffering": False, "access_logging": False}
            qa("stop", "queue")
            if sha((session.PRIVATE / "baseline.sql").read_bytes()) != report["mysql_baseline_sha256"]:
                raise ValueError("Snapshot alterado antes de restaurar.")
            qa("exec", "-T", "mysql", "sh", "-c", 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root oe604_fermenta_qa', input=baseline)
            qa("exec", "-T", "redis", "sh", "-c", 'REDISCLI_AUTH="$REDIS_PASSWORD" redis-cli FLUSHALL')
            initial = php("verify_proxy_initial.php")
            qa("start", "queue")
            active = json.loads(command(["docker", "inspect", *qa("ps", "-q").stdout.split()]).stdout)
            names = [container["Name"].lstrip("/") for container in active]
            service_names = {container["Config"]["Labels"]["com.docker.compose.service"] for container in active}
            if service_names != set(SERVICES) | ({"gateway"} if mode == "E4" else set()):
                raise ValueError("Servicios activos distintos de la topología E3/E4 autorizada.")
            if any(container["HostConfig"]["PortBindings"] for container in active):
                raise ValueError("No se permiten puertos publicados.")
            report.setdefault("runtime_images", {}).update({container["Config"]["Labels"]["com.docker.compose.service"]: container["Image"] for container in active})
            report.setdefault("resource_limits", {}).update({container["Config"]["Labels"]["com.docker.compose.service"]:
                {"nano_cpus": container["HostConfig"]["NanoCpus"], "memory_bytes": container["HostConfig"]["Memory"]} for container in active})
            sampler = Resources(names)
            time.sleep(2)
            result = qa("run", "--rm", "-T", "client-gateway" if mode == "E4" else "client", input=json.dumps({"password": state["password"], "mode": mode}))
            client = json.loads(next(line for line in result.stdout.splitlines() if line.startswith("{")))
            sampler.close()
            route_service = "gateway" if mode == "E4" else "nginx"
            route_container = next(container for container in active if container["Config"]["Labels"]["com.docker.compose.service"] == route_service)
            route_matches = client.pop("resolved_server_address") in {network["IPAddress"] for network in route_container["NetworkSettings"]["Networks"].values()}
            metrics = resources_summary(sampler.rows, client["started"], client["completed"], names)
            checks = php("verify_http.php")
            report["modalities"][mode] = {"initial_state": initial, "postconditions": checks, "route_target_verified": route_matches,
                "active_services": sorted(service_names), "business_errors": client["business_errors"],
                "completed_flows": sum(item["error"] is None for item in client["flow_results"]),
                "planned_flows": 6, "timed_http_calls": len(client["requests"]),
                "timed_http_failures": sum(not item["successful"] for item in client["requests"]),
                "http_counts_including_login": client["http_counts_including_login"],
                "http_diagnostic_ms": describe([item["ms"] for item in client["requests"]]),
                "flows_diagnostic_ms": {item["flow"]: round(item["ms"], 4) for item in client["flow_results"]},
                "resources": metrics, "resource_decode_errors": sampler.decode_errors,
                "all_active_services_have_samples": all(item["samples"] > 0 for item in metrics.values())}
            sampler = None
            if client["business_errors"] or not route_matches or len(client["requests"]) != 19 or not checks["all_passed"]:
                raise RuntimeError("Viabilidad funcional incompleta; conservar salida sin repetir por resultados.")
            print(json.dumps({"mode": mode, "flows": 6, "postconditions": checks["all_passed"], "route_verified": route_matches}), flush=True)
        networks = json.loads(command(["docker", "network", "inspect", PROJECT + "_qa", PROJECT + "_proxy-front"]).stdout)
        report["network_isolation"] = {"all_internal": all(n["Internal"] for n in networks), "host_ports_published": False}
        report["functional_feasibility_passed"] = all(item["postconditions"]["all_passed"] and item["route_target_verified"] for item in report["modalities"].values())
        report["execution_completed"] = True
    except Exception as error:
        report["failure_type"] = type(error).__name__
        # Sin contenido de excepciones HTTP/SQL ni credenciales en el informe.
        raise
    finally:
        errors = []
        if sampler is not None:
            sampler.close()
        if started:
            try:
                qa("down", "-v")
                report["qa_stack_and_new_volume_removed"] = True
            except Exception as error:
                errors.append(type(error).__name__)
        report["source_tree_after"] = source_tree()
        report["original_worktree_after"] = original_worktree()
        report["original_worktree_unchanged"] = report["original_worktree_after"] == before_original
        report["protected_sha256_after"] = {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in protected}
        report["protected_artifacts_unchanged"] = report["protected_sha256_after"] == before
        report["cleanup_errors"] = errors
        if private_created and not errors:
            for path in session.PRIVATE.iterdir():
                if path.is_file():
                    path.unlink()
            report["private_files_removed"] = not any(session.PRIVATE.iterdir())
        report["completed_at_utc"] = datetime.now(timezone.utc).isoformat()
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()

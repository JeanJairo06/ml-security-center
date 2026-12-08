"""Campaña definitiva exclusiva E3/E4: presupuesto fijo, checkpoints y cierre sin reintentos."""

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import resource
import statistics
import subprocess
import time

os.environ.setdefault("FERMENTA_QA_SECRETS", "/tmp/opencode/oe604-proxy-campaign-private")
import proxy_cost_feasibility as shared
from proxy_cost_analysis import PLAN, paired_summary
from proxy_campaign_metrics import criteria, resource_windows, timing

ROOT, HERE = shared.ROOT, shared.HERE
DIRECTORY = ROOT / "reports/oe6/e3_e4_campaign"
RESULT = DIRECTORY / "results.json"
PLAN_SHA = "cab150e3e905eb77cad805223d6fd54e747921584b7eb079536b9d38bc7bec77"
PROJECT = "oe604-fermenta-proxy-campaign"
SERVICES = shared.SERVICES


class CampaignStop(RuntimeError):
    pass


class Campaign:
    def __init__(self):
        self.start = time.monotonic()
        self.deadline = self.start + 90 * 60
        self.enforce_deadline = True
        self.stage = "preflight"
        self.report = {}
        self.sampler = None
        self.started = self.private_created = False
        self.backend_ids = {}
        self.latencies = {}
        self.flow_latencies = {mode: {flow: [] for flow in PLAN["flows"]} for mode in ("E3", "E4")}
        self.windows = []
        self.resource_names = {}
        self.state = {}
        self.baseline = ""
        self.original = {}
        self.source = {}
        self.protected = {}

    def command(self, arguments, input=None, *, env=None, check=True, cleanup=False):
        remaining = self.deadline - time.monotonic()
        if self.enforce_deadline and not cleanup and remaining <= 0:
            raise CampaignStop("wall_budget_exhausted")
        timeout = max(.1, remaining) if self.enforce_deadline and not cleanup else 120
        try:
            return subprocess.run(arguments, cwd=ROOT, text=True, input=input, env=env,
                                  capture_output=True, check=check, timeout=timeout)
        except subprocess.TimeoutExpired:
            raise CampaignStop("timeout_or_wall_budget_exhausted") from None

    def qa(self, *arguments, input=None, check=True, cleanup=False):
        environment = {**os.environ, "FERMENTA_QA_DIRECTORY": str(shared.session.QA),
                       "FERMENTA_QA_SECRETS": str(shared.session.PRIVATE)}
        return self.command(["docker", "compose", "-p", PROJECT, "-f", str(shared.session.COMPOSE),
            "-f", str(HERE / "compose.proxy-cost.yaml"), *arguments], input=input,
            env=environment, check=check, cleanup=cleanup)

    def php(self, script):
        result = self.qa("exec", "-T", "--user", "1000:1000", "--env", "HOME=/tmp", "php", "php", "artisan", "tinker",
            "--execute", 'try { require "/qa/' + script + '"; } catch (\\Throwable $error) { fwrite(STDERR, "QA check failed\\n"); exit(1); }', check=False)
        data = next((json.loads(line) for line in result.stdout.splitlines() if line.startswith("{")), None)
        if not isinstance(data, dict):
            raise CampaignStop("qa_check_no_aggregate_output")
        data["command_returncode"] = result.returncode
        return data

    def checkpoint(self):
        self.report["last_checkpoint_utc"] = datetime.now(timezone.utc).isoformat()
        temporary = RESULT.with_suffix(".checkpoint")
        temporary.write_text(json.dumps(self.report, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
        os.replace(temporary, RESULT)

    def integrity(self):
        for name, expected in self.protected.items():
            if shared.sha((ROOT / name).read_bytes()) != expected:
                raise CampaignStop("protected_artifact_changed")
        if shared.source_tree() != self.source:
            raise CampaignStop("business_source_changed")

    def runtime(self, mode):
        ids = self.qa("ps", "-q").stdout.split()
        active = json.loads(self.command(["docker", "inspect", *ids]).stdout)
        expected = set(SERVICES) | ({"gateway"} if mode == "E4" else set())
        mapped = {c["Config"]["Labels"]["com.docker.compose.service"]: c for c in active}
        if set(mapped) != expected or {value[:12] for value in self.command(["docker", "ps", "-q"]).stdout.split()} != {value[:12] for value in ids}:
            self.report["isolation_failure"] = True
            raise CampaignStop("unexpected_active_docker_load_or_services")
        self.report["other_docker_load_checks_passed"] = True
        for name, container in mapped.items():
            state, config = container["State"], container["HostConfig"]
            if state["OOMKilled"] or container["RestartCount"] or not state["Running"]:
                raise CampaignStop("oom_restart_or_stopped_service")
            if config["PortBindings"]:
                self.report["isolation_failure"] = True
                raise CampaignStop("published_host_port")
            limit = PLAN["resource_limits"][name]
            if config["NanoCpus"] != limit["cpus"] * 1e9 or config["Memory"] != limit["memory_mib"] * 1048576:
                raise CampaignStop("resource_limit_changed")
            if name in SERVICES:
                if name in self.backend_ids and container["Id"] != self.backend_ids[name]:
                    raise CampaignStop("backend_container_recreated")
                self.backend_ids[name] = container["Id"]
        self.report["runtime_images"] = {name: c["Image"] for name, c in mapped.items()} | self.report.get("runtime_images", {})
        self.report["runtime_limits"] = {name: {"nano_cpus": c["HostConfig"]["NanoCpus"], "memory_bytes": c["HostConfig"]["Memory"]} for name, c in mapped.items()} | self.report.get("runtime_limits", {})
        return mapped

    def preflight(self):
        if RESULT.exists():
            raise CampaignStop("existing_attempt_must_not_be_repeated")
        if shared.sha((HERE / "proxy_cost_plan.json").read_bytes()) != PLAN_SHA:
            raise CampaignStop("ratified_plan_hash_mismatch")
        ratification = (DIRECTORY / "ratification.json").read_bytes()
        approved = json.loads(ratification)
        if approved["plan_sha256"] != PLAN_SHA or not approved["current_user_authorizes_definitive_campaign"]:
            raise CampaignStop("ratification_missing")
        if shared.session.PRIVATE != Path("/tmp/opencode/oe604-proxy-campaign-private"):
            raise CampaignStop("wrong_private_directory")
        if self.command(["docker", "ps", "-q"]).stdout.strip():
            raise CampaignStop("other_docker_load_before_campaign")
        if self.command(["docker", "volume", "ls", "-q", "--filter", "label=com.docker.compose.project=" + PROJECT]).stdout.strip():
            raise CampaignStop("existing_campaign_volume")
        if list(shared.session.QA.glob(".env*")) or (shared.session.QA / "bootstrap/cache/config.php").exists():
            raise CampaignStop("qa_env_or_cached_config_present")
        engine = self.command(["docker", "info", "--format", "{{.NCPU}} {{.MemTotal}} {{.OSType}}"] ).stdout.strip()
        if engine != "12 10427703296 linux":
            raise CampaignStop("engine_changed_requires_prior_decision")
        historical = json.loads((ROOT / "reports/oe6/oe604_e3_e4_viabilidad.json").read_text())
        self.protected = dict(historical["protected_sha256_after"])
        self.protected["reports/oe6/oe604_e3_e4_viabilidad.json"] = shared.sha((ROOT / "reports/oe6/oe604_e3_e4_viabilidad.json").read_bytes())
        self.protected["benchmarks/fermenta_qa/proxy_cost_plan.json"] = PLAN_SHA
        self.protected["reports/oe6/e3_e4_campaign/ratification.json"] = shared.sha(ratification)
        for name in ("proxy_campaign.py", "proxy_campaign_metrics.py", "proxy_campaign_client.py", "proxy_cost_client.py",
                     "proxy_cost_analysis.py", "compose.proxy-cost.yaml", "proxy_only.conf", "verify_proxy_initial.php",
                     "verify_http.php", "seed_http.php", "http_session.py", "http_client.py", "operational_client.py", "operational_run.py", "operational_plan.json"):
            self.protected["benchmarks/fermenta_qa/" + name] = shared.sha((HERE / name).read_bytes())
        self.source = shared.source_tree()
        self.original = shared.original_worktree()
        client_plan = json.loads((HERE / "operational_plan.json").read_text())
        if client_plan["flows"] != PLAN["flows"] or client_plan["pause_after_each_flow_seconds"] != PLAN["pause_after_each_flow_seconds"]:
            raise CampaignStop("client_workload_differs_from_ratified_plan")
        composer = json.loads((shared.session.QA / "composer.lock").read_text())
        installed = json.loads((shared.session.QA / "vendor/composer/installed.json").read_text())["packages"]
        versions = {p["name"]: p["version"].lstrip("v") for p in installed}
        if any(versions.get(p["name"]) != p["version"].lstrip("v") for p in composer["packages"] + composer["packages-dev"]):
            raise CampaignStop("php_lock_mismatch")
        node = json.loads((shared.session.QA / "node_modules/.package-lock.json").read_text())["packages"]
        locked = json.loads((shared.session.QA / "package-lock.json").read_text())["packages"]
        if any(name not in locked or p.get("version") != locked[name].get("version") for name, p in node.items()):
            raise CampaignStop("node_lock_mismatch")
        if shared.sha((shared.session.QA / "public/build/manifest.json").read_bytes()) != historical["dependency_preparation"]["assets_manifest_sha256"]:
            raise CampaignStop("assets_changed")
        self.report = {"evidence_id": "OE604-E3-E4-DEFINITIVE-V1", "reference_commit": "ee1e168ca37e2ec76e1f53df9d09f50d655f613a",
            "source_commit": PLAN["source_commit"], "plan_sha256": PLAN_SHA, "ratification_sha256": shared.sha(ratification),
            "execution_state": "started", "started_at_utc": datetime.now(timezone.utc).isoformat(), "engine": engine,
            "cells": [], "budget": PLAN["budget"], "source_tree_before": self.source,
            "original_worktree_before": self.original, "protected_sha256_before": self.protected,
            "dependencies": {"composer_packages_verified": len(composer["packages"] + composer["packages-dev"]),
                "node_packages_verified": len(node), "assets_reused_from_verified_preparation": True},
            "physical_host_dedication_verified": False, "feasibility_repeated": False,
            "observation_enabled": False, "inference_enabled": False, "e5_executed": False, "oe602_closed": False,
            "uncertainty_policy": "Intervalos deshabilitados: independencia/estabilidad no acreditadas externamente en un solo host y sesión; diagnósticos de orden/serie no sustituyen esa justificación.",
            "resource_method": "Resources/docker stats; ventanas medidas con pausas, integrales izquierdas entre filas sin cruzar restauraciones; medias por celda/bloque con igual peso; máximo de pila solo batches CLI completos en 0.25 s.",
            "state_restorations_completed": 0, "client_suites_attempted": 0}
        with RESULT.open("x") as stream:
            json.dump(self.report, stream, ensure_ascii=False, indent=2)
        self.integrity()

    def setup(self):
        self.stage = "setup"
        shared.session.prepare()
        self.private_created = True
        config_path = shared.session.PRIVATE / "nginx.conf"
        config = config_path.read_text().replace("error_log /var/log/nginx/error.log crit;", "error_log /dev/null crit;")
        config = config.replace("fastcgi_buffers 16 16k;", "fastcgi_request_buffering off;\n        fastcgi_buffering off;\n        fastcgi_max_temp_file_size 0;\n        fastcgi_buffers 16 16k;")
        config_path.write_text(config)
        self.report["backend_config_sha256"] = shared.sha(config.encode())
        self.started = True
        self.qa("up", "-d", "--wait", "--no-build", "mysql", "redis", "php")
        self.qa("exec", "-T", "--user", "1000:1000", "php", "composer", "check-platform-reqs", "--no-interaction")
        self.qa("exec", "-T", "--user", "1000:1000", "php", "php", "artisan", "migrate", "--force", "--no-interaction")
        seed = self.php("seed_http.php")
        if seed["command_returncode"]:
            raise CampaignStop("fixture_failed")
        self.baseline = self.qa("exec", "-T", "mysql", "sh", "-c", 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysqldump -u root --single-transaction --no-tablespaces --set-gtid-purged=OFF oe604_fermenta_qa').stdout
        shared.session.write_private("baseline.sql", self.baseline)
        self.report["mysql_baseline_sha256"] = shared.sha(self.baseline.encode())
        # El primer modo congelado es E4; preparar también su red/Gateway no ejecuta flujos.
        self.qa("up", "-d", "--wait", "--no-build", *SERVICES, "gateway")
        self.state = json.loads((shared.session.PRIVATE / "state.json").read_text())
        networks = json.loads(self.command(["docker", "network", "inspect", PROJECT + "_qa", PROJECT + "_proxy-front"]).stdout)
        if not all(n["Internal"] for n in networks):
            self.report["isolation_failure"] = True
            raise CampaignStop("non_private_network")
        self.report["networks_internal"] = True
        self.checkpoint()

    def restore(self, suite):
        self.stage = "restore"
        self.qa("stop", "queue")
        if shared.sha((shared.session.PRIVATE / "baseline.sql").read_bytes()) != self.report["mysql_baseline_sha256"]:
            raise CampaignStop("baseline_changed")
        self.qa("exec", "-T", "mysql", "sh", "-c", 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -u root oe604_fermenta_qa', input=self.baseline)
        self.qa("exec", "-T", "redis", "sh", "-c", 'REDISCLI_AUTH="$REDIS_PASSWORD" redis-cli FLUSHALL')
        suite["initial_state"] = self.php("verify_proxy_initial.php")
        if not suite["initial_state"]["all_passed"] or suite["initial_state"]["command_returncode"]:
            raise CampaignStop("initial_state_check_failed")
        self.qa("start", "queue")
        self.report["state_restorations_completed"] += 1

    def suite(self, cell, kind, ordinal):
        suite = {"kind": kind, "ordinal": ordinal, "state": "restoration_started", "client_attempted": False}
        cell["suites"].append(suite)
        self.checkpoint()
        self.restore(suite)
        before = self.runtime(cell["mode"])
        self.stage = "business_suite"
        suite["client_attempted"] = True
        suite["state"] = "client_started"
        self.report["client_suites_attempted"] += 1
        self.checkpoint()
        output = self.qa("run", "--rm", "--no-deps", "-T", "--name", PROJECT + "-client",
            "--entrypoint", "python", "client-gateway" if cell["mode"] == "E4" else "client", "/qa/proxy_campaign_client.py",
            input=json.dumps({"mode": cell["mode"], "password": self.state["password"]}), check=False)
        client = next((json.loads(line) for line in output.stdout.splitlines() if line.startswith("{")), None)
        if not isinstance(client, dict):
            suite["state"] = "client_failed_no_aggregate_output"
            suite["returncode"] = output.returncode
            raise CampaignStop("client_failed_no_aggregate_output")
        suite.update({"state": "client_completed", "returncode": output.returncode,
            "business_errors": client["business_errors"], "login_error_type": client["login_error_type"],
            "completed_flows": sum(r["error"] is None for r in client["flow_results"]),
            "flow_errors": {r["flow"]: r["error"] for r in client["flow_results"] if r["error"] is not None},
            "timed_http_calls": len(client["requests"]), "http": timing([r["ms"] for r in client["requests"]]),
            "timed_http_failures": sum(not r["successful"] for r in client["requests"]),
            "http_counts_including_login": client["http_counts_including_login"], "generator": client["generator"]})
        route = before["gateway" if cell["mode"] == "E4" else "nginx"]
        suite["route_verified"] = client["resolved_server_address"] in {n["IPAddress"] for n in route["NetworkSettings"]["Networks"].values()}
        if kind == "measured":
            self.windows.append((client["started"], client["completed"]))
            self.latencies.setdefault(cell["block"], {}).setdefault(cell["mode"], []).extend(r["ms"] for r in client["requests"])
            for flow in client["flow_results"]:
                self.flow_latencies[cell["mode"]][flow["flow"]].append(flow["ms"])
            cell.setdefault("active_flow_seconds", 0.0)
            cell["active_flow_seconds"] += sum(b - a for a, b in client["flow_windows"])
        self.stage = "postconditions"
        suite["postconditions"] = self.php("verify_http.php")
        after = self.runtime(cell["mode"])
        suite["no_unplanned_restart"] = all(after[name]["State"]["StartedAt"] == before[name]["State"]["StartedAt"] for name in before)
        suite["functional_passed"] = (output.returncode == 0 and not client["business_errors"] and suite["completed_flows"] == 6
            and suite["timed_http_calls"] == 19 and not suite["timed_http_failures"] and suite["route_verified"]
            and suite["postconditions"]["all_passed"] and not suite["postconditions"]["command_returncode"] and suite["no_unplanned_restart"])
        suite["state"] = "completed"
        self.checkpoint()
        if not suite["functional_passed"]:
            raise CampaignStop("first_functional_failure_or_restart")

    def cell(self, block, mode, position):
        self.integrity()
        self.stage = "cell_setup"
        cell = {"block": block, "mode": mode, "position_in_block": position, "suites": [], "execution_state": "started"}
        self.report["cells"].append(cell)
        self.checkpoint()
        if mode == "E4":
            self.qa("up", "-d", "--wait", "--no-build", "gateway")
            effective = self.qa("exec", "-T", "gateway", "nginx", "-T", "-c", "/etc/nginx/proxy-only.conf").stdout
            if "mirror off;" not in effective or "observation-collector" in effective or "__oe6_observe" in effective or effective.count("proxy_pass ") != 1:
                self.report["isolation_failure"] = True
                raise CampaignStop("gateway_not_proxy_only")
            cell["gateway_effective_config_sha256"] = shared.sha(effective.encode())
        else:
            self.qa("stop", "gateway")
        active = self.runtime(mode)
        self.report["isolation_checks_passed"] = True
        self.windows = []
        self.resource_names = {name: c["Name"].lstrip("/") for name, c in active.items()}
        self.sampler = shared.Resources(list(self.resource_names.values()))
        try:
            self.suite(cell, "warmup", 1)
            for ordinal in range(1, PLAN["measured_suites_per_cell"] + 1):
                self.suite(cell, "measured", ordinal)
            cell["execution_state"] = "completed"
        finally:
            cell["resource_stream_healthy"] = self.sampler.thread.is_alive() and self.sampler.process.poll() is None
            self.sampler.close()
            cell["resource_decode_errors"] = self.sampler.decode_errors
            cell["resources"] = resource_windows(self.sampler.rows, self.windows, self.resource_names)
            self.sampler = None
            values = self.latencies.get(block, {}).get(mode, [])
            cell["http"] = timing(values)
            cell["measured_suites_completed"] = sum(s["kind"] == "measured" and s.get("functional_passed", False) for s in cell["suites"])
            cell["successful_flows_per_active_second"] = cell["measured_suites_completed"] * 6 / cell["active_flow_seconds"] if cell.get("active_flow_seconds") else None
            self.checkpoint()
        print(json.dumps({"block": block, "mode": mode, "measured_suites_completed": cell["measured_suites_completed"],
                          "resource_coverage": cell["resources"]["coverage_criterion_met"]}), flush=True)

    def finalize(self):
        self.enforce_deadline = False
        self.report["experiment_wall_seconds"] = time.monotonic() - self.start
        cleanup_errors = []
        if self.sampler is not None:
            self.sampler.close()
        if self.started:
            try:
                self.qa("down", "-v", "--remove-orphans", cleanup=True)
                self.report["temporary_stack_removed"] = True
            except Exception as error:
                cleanup_errors.append(type(error).__name__)
        try:
            self.report["source_tree_after"] = shared.source_tree()
            self.report["original_worktree_after"] = shared.original_worktree()
            self.report["original_worktree_unchanged"] = self.report["original_worktree_after"] == self.original
            self.report["protected_sha256_after"] = {name: shared.sha((ROOT / name).read_bytes()) for name in self.protected}
            self.report["protected_artifacts_unchanged"] = self.report["protected_sha256_after"] == self.protected
            self.report["source_tree_unchanged"] = self.report["source_tree_after"] == self.source
        except Exception as error:
            cleanup_errors.append("integrity:" + type(error).__name__)
        if self.private_created and not cleanup_errors:
            for path in shared.session.PRIVATE.iterdir():
                if path.is_file():
                    path.unlink()
            self.report["private_files_removed"] = not any(shared.session.PRIVATE.iterdir())
        self.report["cleanup_errors"] = cleanup_errors
        measured = [s for c in self.report["cells"] for s in c["suites"] if s["kind"] == "measured" and s.get("client_attempted")]
        warmup = [s for c in self.report["cells"] for s in c["suites"] if s["kind"] == "warmup" and s.get("client_attempted")]
        self.report["counts"] = {"measured_suites_attempted": len(measured), "warmup_suites_attempted": len(warmup),
            "measured_suites_pending": 120 - len(measured), "warmup_suites_pending": 24 - len(warmup),
            "measured_http_calls": sum(s.get("timed_http_calls", 0) for s in measured),
            "warmup_http_calls": sum(s.get("timed_http_calls", 0) for s in warmup),
            "business_errors": sum(s.get("business_errors", 0) for s in measured + warmup),
            "timed_http_failures": sum(s.get("timed_http_failures", 0) for s in measured + warmup)}
        complete_blocks = [{mode: self.latencies[b][mode] for mode in ("E3", "E4")} for b in range(1, 13)
                           if b in self.latencies and all(len(self.latencies[b].get(mode, [])) == 95 for mode in ("E3", "E4"))]
        if len(complete_blocks) == 12 and self.report["execution_state"] == "completed":
            self.report["paired_analysis"] = paired_summary(complete_blocks)
            differences = [r["difference_ms"] for r in self.report["paired_analysis"]["blocks"]]
            self.report["order_diagnostics"] = {"mean_difference_by_first_mode": {mode: statistics.mean(differences[i] for i, order in enumerate(PLAN["block_orders"]) if order[0] == mode) for mode in ("E3", "E4")},
                "mean_first_six_blocks_ms": statistics.mean(differences[:6]), "mean_last_six_blocks_ms": statistics.mean(differences[6:]),
                "interpretation": "Diagnósticos descriptivos, sin prueba de independencia/normalidad ni selección de bloques."}
        self.report["modalities"] = {}
        for mode in ("E3", "E4"):
            cells = [c for c in self.report["cells"] if c["mode"] == mode]
            values = [v for b in sorted(self.latencies) for v in self.latencies[b].get(mode, [])]
            self.report["modalities"][mode] = {"cells_started": len(cells), "cells_completed": sum(c["execution_state"] == "completed" for c in cells),
                "http": timing(values), "flows": {flow: timing(series) for flow, series in self.flow_latencies[mode].items()},
                "successful_flows_per_active_second": sum(c.get("measured_suites_completed", 0) * 6 for c in cells) / sum(c.get("active_flow_seconds", 0) for c in cells) if sum(c.get("active_flow_seconds", 0) for c in cells) else None}
        self.report["total_wall_seconds_including_cleanup"] = time.monotonic() - self.start
        self.report["criteria"] = criteria(self.report, PLAN)
        self.report["scientific_verdict"] = ("Coste descriptivo local; aceptación de latencia inconclusa sin intervalos válidos."
            if self.report["execution_state"] == "completed" else "Campaña interrumpida; estimando definitivo no evaluable con bloques incompletos.") + " No demuestra independencia, garantía poblacional, capacidad máxima ni coste ML. OE6.02 abierto; E5 no ejecutado."
        self.report["completed_at_utc"] = datetime.now(timezone.utc).isoformat()
        usage = resource.getrusage(resource.RUSAGE_SELF)
        self.report["orchestrator_usage"] = {"user_cpu_seconds": usage.ru_utime, "system_cpu_seconds": usage.ru_stime,
            "max_rss_platform_units": usage.ru_maxrss, "docker_cli_children_excluded_from_this_usage": True}
        self.checkpoint()

    def run(self):
        shared.PROJECT = PROJECT
        shared.command, shared.qa = self.command, self.qa
        self.preflight()
        try:
            self.setup()
            for block, order in enumerate(PLAN["block_orders"], 1):
                for position, mode in enumerate(order, 1):
                    self.cell(block, mode, position)
            self.integrity()
            self.report["execution_state"] = "completed"
        except Exception as error:
            self.report["execution_state"] = "interrupted"
            self.report["stop"] = {"stage": self.stage, "exception_type": type(error).__name__,
                "reason": str(error) if isinstance(error, CampaignStop) else "command_or_orchestration_failure"}
        finally:
            self.finalize()
        print(json.dumps({"execution_state": self.report["execution_state"], "counts": self.report["counts"],
                          "cleanup_errors": self.report["cleanup_errors"]}), flush=True)


if __name__ == "__main__":
    Campaign().run()

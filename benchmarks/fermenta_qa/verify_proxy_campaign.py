"""Auditoría aritmética/integridad del informe cerrado; nunca ejecuta HTTP ni Docker."""

import hashlib
import json
import math
from pathlib import Path
import statistics

from proxy_campaign_metrics import criteria

ROOT = Path(__file__).resolve().parents[2]
DIRECTORY = ROOT / "reports/oe6/e3_e4_campaign"
PLAN_SHA = "cab150e3e905eb77cad805223d6fd54e747921584b7eb079536b9d38bc7bec77"


def main():
    output = DIRECTORY / "audit.json"
    if output.exists():
        raise ValueError("No se sobrescribe la auditoría de esta evidencia.")
    path = DIRECTORY / "results.json"
    raw = path.read_bytes()
    report = json.loads(raw)
    if report["execution_state"] not in {"completed", "interrupted"}:
        raise ValueError("La auditoría requiere el cierre de la campaña.")
    plan_raw = (ROOT / "benchmarks/fermenta_qa/proxy_cost_plan.json").read_bytes()
    plan = json.loads(plan_raw)
    checks = {}
    checks["ratified_plan_hash"] = hashlib.sha256(plan_raw).hexdigest() == PLAN_SHA == report["plan_sha256"]
    checks["budget_preserved"] = report["budget"] == plan["budget"]
    checks["protected_hashes_before_after"] = report["protected_sha256_before"] == report.get("protected_sha256_after")
    checks["protected_files_match_current"] = all(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == value for name, value in report["protected_sha256_before"].items())
    checks["business_source_unchanged"] = report.get("source_tree_before") == report.get("source_tree_after")
    checks["original_worktree_unchanged"] = report.get("original_worktree_before") == report.get("original_worktree_after")
    expected_order = [(block, mode) for block, order in enumerate(plan["block_orders"], 1) for mode in order]
    cells = report["cells"]
    checks["frozen_order_prefix"] = [(c["block"], c["mode"]) for c in cells] == expected_order[:len(cells)]
    checks["suite_slot_order"] = all([(s["kind"], s["ordinal"]) for s in c["suites"]] == [("warmup", 1), *[("measured", i) for i in range(1, 6)]][:len(c["suites"])] for c in cells)
    suites = [s for c in cells for s in c["suites"] if s.get("client_attempted")]
    measured = [s for s in suites if s["kind"] == "measured"]
    warmup = [s for s in suites if s["kind"] == "warmup"]
    checks["client_attempt_denominator"] = len(suites) == report["client_suites_attempted"]
    checks["reported_counts"] = (len(measured) == report["counts"]["measured_suites_attempted"] and len(warmup) == report["counts"]["warmup_suites_attempted"]
        and sum(s.get("timed_http_calls", 0) for s in measured) == report["counts"]["measured_http_calls"]
        and sum(s.get("timed_http_calls", 0) for s in warmup) == report["counts"]["warmup_http_calls"])
    checks["resource_limits_preserved"] = all(limit["nano_cpus"] == plan["resource_limits"][name]["cpus"] * 1e9
        and limit["memory_bytes"] == plan["resource_limits"][name]["memory_mib"] * 1048576 for name, limit in report.get("runtime_limits", {}).items())
    previous = json.loads((ROOT / "reports/oe6/oe604_e3_e4_viabilidad.json").read_text())
    checks["gateway_profile_unchanged"] = all(c.get("gateway_effective_config_sha256") == previous["gateway_configuration"]["effective_sha256"] for c in cells if c["mode"] == "E4")
    checks["criteria_recompute_exactly"] = criteria(report, plan) == report["criteria"]
    checks["observation_and_e5_disabled"] = not report["observation_enabled"] and not report["inference_enabled"] and not report["e5_executed"] and not report["oe602_closed"]
    if report["execution_state"] == "completed":
        checks["all_budgeted_work_completed"] = len(cells) == 24 and len(measured) == 120 and len(warmup) == 24 and report["state_restorations_completed"] == 144
        checks["all_functional_postconditions"] = all(s.get("functional_passed") and s["initial_state"]["all_passed"] and s["postconditions"]["all_passed"] for s in suites)
        checks["cell_and_mode_denominators"] = all(c["http"]["n"] == 95 for c in cells) and all(report["modalities"][mode]["http"]["n"] == 1140 for mode in ("E3", "E4"))
        grouped = {}
        for cell in cells:
            grouped.setdefault(cell["block"], {})[cell["mode"]] = cell
        differences, ratios = [], []
        for block in range(1, 13):
            base, proxy = (grouped[block][mode]["http"]["p95"] for mode in ("E3", "E4"))
            differences.append(proxy - base)
            ratios.append(100 * (proxy - base) / base)
        a = report["paired_analysis"]
        checks["paired_estimates_recompute"] = math.isclose(statistics.mean(differences), a["mean_paired_p95_difference_ms"], abs_tol=1e-10) and math.isclose(statistics.mean(ratios), a["mean_paired_relative_percent"], abs_tol=1e-10)
        checks["paired_block_table_recomputes"] = all(math.isclose(value, row["difference_ms"], abs_tol=1e-10) for value, row in zip(differences, a["blocks"]))
        checks["no_unjustified_interval"] = not a["independence_justified"] and a["conditional_interval_ms"] is None and a["conditional_interval_relative_percent"] is None
    counts = {"measured_suites": len(measured), "warmup_suites": len(warmup), "restorations_completed": report["state_restorations_completed"],
        "measured_http_calls": sum(s.get("timed_http_calls", 0) for s in measured), "warmup_http_calls": sum(s.get("timed_http_calls", 0) for s in warmup),
        "successful_terminal_method_calls_including_login": sum(sum(s.get("http_counts_including_login", {}).values()) for s in suites),
        "correct_measured_flows": sum(s.get("completed_flows", 0) for s in measured), "correct_warmup_flows": sum(s.get("completed_flows", 0) for s in warmup)}
    audit = {"evidence_id": "OE604-E3-E4-CAMPAIGN-AGGREGATE-AUDIT", "results_sha256": hashlib.sha256(raw).hexdigest(),
        "plan_sha256": PLAN_SHA, "checks": checks, "all_checks_passed": all(checks.values()), "counts_recomputed": counts,
        "scope": "Auditoría posterior del informe y aritmética agregada; sin nuevas solicitudes, inferencias ni estimadores alternativos."}
    with output.open("x") as stream:
        json.dump(audit, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps(audit, ensure_ascii=False))
    if not audit["all_checks_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

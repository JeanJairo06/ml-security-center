"""Agregación operativa definitiva; ventanas excluidas y criterios sin pseudo-replicación."""

import math
import statistics

from operational_run import describe


def timing(values):
    result = describe(values)
    result["p99"] = round(sorted(values)[math.ceil(.99 * len(values)) - 1], 4) if values else None
    return result


def resource_windows(rows, windows, names):
    """Integra entre lecturas dentro de cada ventana; no imputa extremos ni restauraciones."""
    services = {}
    window_seconds = sum(end - start for start, end in windows)
    for service, name in names.items():
        points = []
        cpu_area = ram_area = observed = 0.0
        gaps = []
        missing_windows = 0
        for start, end in windows:
            selected = sorted((r for r in rows if r["service"] == name and start <= r["at"] <= end), key=lambda r: r["at"])
            points.extend(selected)
            boundaries = [start, *[r["at"] for r in selected], end]
            gaps.extend(b - a for a, b in zip(boundaries, boundaries[1:]))
            missing_windows += not bool(selected)
            for left, right in zip(selected, selected[1:]):
                seconds = right["at"] - left["at"]
                cpu_area += seconds * left["cpu_percent"]
                ram_area += seconds * left["used_mib"]
                observed += seconds
        maximum_gap = max(gaps, default=None)
        services[service] = {"samples": len(points), "missing_suite_windows": missing_windows,
            "maximum_within_window_gap_seconds": maximum_gap,
            "observed_interval_seconds": observed, "planned_window_seconds": window_seconds,
            "observed_interval_fraction": observed / window_seconds if window_seconds else None,
            "cpu_percent_time_weighted_mean": cpu_area / observed if observed else None,
            "cpu_percent_max_sampled": max((r["cpu_percent"] for r in points), default=None),
            "used_mib_time_weighted_mean": ram_area / observed if observed else None,
            "used_mib_max_sampled": max((r["used_mib"] for r in points), default=None),
            "coverage_criterion_met": len(points) >= 5 and maximum_gap is not None and maximum_gap <= 5 and observed > 0}
    coverage = bool(services) and all(s["coverage_criterion_met"] for s in services.values())
    means_valid = bool(services) and all(s["cpu_percent_time_weighted_mean"] is not None for s in services.values())
    # Un batch CLI completo, dentro de una misma ventana, aproxima simultaneidad;
    # no se suman máximos de servicios registrados en instantes diferentes.
    inverse = {name: service for service, name in names.items()}
    batch = {}
    stack_ram = []
    for row in sorted(rows, key=lambda r: r["at"]):
        if row["service"] not in inverse:
            continue
        key = inverse[row["service"]]
        if key in batch:
            batch = {}
        batch[key] = row
        if len(batch) == len(names):
            first, last = min(r["at"] for r in batch.values()), max(r["at"] for r in batch.values())
            if last - first <= .25 and any(start <= first <= last <= end for start, end in windows):
                stack_ram.append(sum(r["used_mib"] for r in batch.values()))
            batch = {}
    return {"services": services, "coverage_criterion_met": coverage,
        "stack_mean_cpu_cores": sum(s["cpu_percent_time_weighted_mean"] for s in services.values()) / 100 if means_valid else None,
        "stack_mean_ram_mib": sum(s["used_mib_time_weighted_mean"] for s in services.values()) if means_valid else None,
        "stack_max_sampled_ram_mib": max(stack_ram, default=None), "complete_cli_batches": len(stack_ram),
        "scope": "Ventanas de suites medidas, incluidas pausas; preparación, login, calentamiento y restauración excluidos.",
        "weighting": "Retención izquierda entre lecturas consecutivas de cada ventana; bordes sin imputar.",
        "cli_rows_are_not_independent_samples": True}


def criteria(report, plan):
    cells = report["cells"]
    measured = [s for c in cells for s in c["suites"] if s["kind"] == "measured"]
    warmup = [s for c in cells for s in c["suites"] if s["kind"] == "warmup"]
    complete = len(measured) == plan["budget"]["measured_suites"] and len(warmup) == plan["budget"]["warmup_suites"]
    passed = all(s.get("functional_passed", False) for s in measured + warmup)
    result = {
        "functional": {"status": "satisfactorio" if complete and passed else "incompatible" if not passed else "inconcluso",
            "measured_suites": len(measured), "warmup_suites": len(warmup), "all_attempted_suites_passed": passed},
        "isolation": {"status": "satisfactorio" if report.get("isolation_checks_passed") and not report.get("isolation_failure") else "incompatible" if report.get("isolation_failure") else "no_evaluable"},
        "budget": {"status": "satisfactorio" if len(measured) <= 120 and len(warmup) <= 24 and report.get("total_wall_seconds_including_cleanup", report.get("experiment_wall_seconds", math.inf)) <= 5400 else "incompatible",
            "adaptive_expansion_or_replacement": False},
    }
    analysis = report.get("paired_analysis")
    limits = plan["proposed_acceptance_criteria"]
    for key, metric, interval, threshold in (
        ("absolute_p95_overhead", "mean_paired_p95_difference_ms", "conditional_interval_ms", limits["absolute_proxy_overhead_ms"]),
        ("relative_p95_overhead", "mean_paired_relative_percent", "conditional_interval_relative_percent", limits["relative_proxy_overhead_percent"]),
    ):
        point = analysis.get(metric) if analysis else None
        bounds = analysis.get(interval) if analysis else None
        status = "no_evaluable" if point is None else "inconcluso" if bounds is None else "satisfactorio" if bounds["upper"] <= threshold else "incompatible" if bounds["lower"] > threshold else "inconcluso"
        result[key] = {"status": status, "point_estimate": point, "ratified_limit": threshold,
            "conditional_interval": bounds, "point_estimate_exceeds_limit": point > threshold if point is not None else None,
            "reason": "La comparación puntual no sustituye el extremo superior de un intervalo válido."}
    coverage = complete and len(cells) == 24 and all(c.get("resources", {}).get("coverage_criterion_met", False) and c.get("resource_stream_healthy", False) for c in cells)
    result["resource_coverage"] = {"status": "satisfactorio" if coverage else "no_evaluable"}
    e4 = [c for c in cells if c["mode"] == "E4"]
    gateway_cpu = [c.get("resources", {}).get("services", {}).get("gateway", {}).get("cpu_percent_time_weighted_mean") for c in e4]
    gateway_ram = [c.get("resources", {}).get("services", {}).get("gateway", {}).get("used_mib_max_sampled") for c in e4]
    groups = {}
    for cell in cells:
        groups.setdefault(cell["block"], {})[cell["mode"]] = cell
    cpu_deltas, ram_deltas = [], []
    if coverage:
        for pair in groups.values():
            cpu_deltas.append(pair["E4"]["resources"]["stack_mean_cpu_cores"] - pair["E3"]["resources"]["stack_mean_cpu_cores"])
            ram_deltas.append(pair["E4"]["resources"]["stack_mean_ram_mib"] - pair["E3"]["resources"]["stack_mean_ram_mib"])
    for key, values, divisor, limit, use_max in (
        ("gateway_mean_cpu_cores", gateway_cpu, 100, limits["gateway_mean_cpu_cores_max"], False),
        ("gateway_max_sampled_ram_mib", gateway_ram, 1, limits["gateway_max_sampled_ram_mib"], True),
        ("incremental_stack_mean_cpu_cores", cpu_deltas, 1, limits["incremental_stack_mean_cpu_cores_max"], False),
        ("incremental_stack_mean_ram_mib", ram_deltas, 1, limits["incremental_stack_mean_ram_mib_max"], False),
    ):
        value = (max(values) if use_max else statistics.mean(values)) / divisor if coverage and values and all(v is not None for v in values) else None
        result[key] = {"status": "no_evaluable" if value is None else "satisfactorio" if value <= limit else "incompatible",
            "value": value, "ratified_limit": limit, "scope": "Guarda descriptiva de ingeniería sobre recursos muestreados; no cota poblacional."}
    result["precision_target"] = {"status": "no_evaluable" if not analysis or analysis.get("conditional_interval_ms") is None else "satisfactorio" if analysis["conditional_interval_ms"]["half_width"] <= 10 else "incompatible",
        "target_half_width_ms": 10}
    result["host_condition"] = {"status": "satisfactorio" if report.get("other_docker_load_checks_passed") and report.get("physical_host_dedication_verified") else "no_evaluable",
        "other_docker_load_checks_passed": report.get("other_docker_load_checks_passed", False),
        "physical_host_dedication_verified": report.get("physical_host_dedication_verified", False)}
    return result

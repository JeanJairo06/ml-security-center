"""Análisis emparejado preespecificado; solo métricas temporales, nunca HTTP ni ML."""

import json
import math
from pathlib import Path
import statistics

from operational_run import describe

PLAN = json.loads(Path(__file__).with_name("proxy_cost_plan.json").read_text())


def paired_summary(blocks, *, independence_justified=False):
    if len(blocks) != PLAN["paired_blocks"]:
        raise ValueError("El estimador definitivo requiere los doce bloques completos; conservar parciales por separado.")
    expected = PLAN["measured_suites_per_cell"] * 19
    differences, relative, rows = [], [], []
    pooled = {mode: [] for mode in ("E3", "E4")}
    for index, block in enumerate(blocks, 1):
        quantiles = {}
        for mode in ("E3", "E4"):
            values = block[mode]
            if len(values) != expected or any(not math.isfinite(value) or value < 0 for value in values):
                raise ValueError("Celda incompleta o tiempo inválido; no descartar ni reemplazar entradas.")
            quantiles[mode] = describe(values)["p95"]
            pooled[mode].extend(values)
        delta = quantiles["E4"] - quantiles["E3"]
        ratio = 100 * delta / quantiles["E3"] if quantiles["E3"] > 0 else None
        differences.append(delta)
        relative.append(ratio)
        rows.append({"block": index, "p95_ms": quantiles, "difference_ms": delta, "relative_percent": ratio})

    def interval(values):
        if not independence_justified or any(value is None for value in values):
            return None
        half = 2.201 * statistics.stdev(values) / math.sqrt(len(values))
        mean = statistics.mean(values)
        return {"lower": mean - half, "upper": mean + half, "half_width": half,
                "assumption": "Aproximación t95, df11; independencia/estabilidad de bloques justificada externamente."}

    return {"paired_blocks": len(blocks), "http_calls_per_cell": expected, "blocks": rows,
            "mean_paired_p95_difference_ms": statistics.mean(differences),
            "paired_p95_difference_sd_ms": statistics.stdev(differences),
            "mean_paired_relative_percent": statistics.mean(relative) if all(v is not None for v in relative) else None,
            "conditional_interval_ms": interval(differences),
            "conditional_interval_relative_percent": interval(relative),
            "independence_justified": independence_justified,
            "pooled_p95_difference_ms": describe(pooled["E4"])["p95"] - describe(pooled["E3"])["p95"],
            "request_count_is_not_independent_sample_size": True}

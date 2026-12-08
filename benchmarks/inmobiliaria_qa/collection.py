"""Banco declarativo de operaciones Django; parser únicamente, nunca inferencia."""

from collections import Counter
from datetime import date, timedelta
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import parse_qsl, urlencode

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
TARGET = HERE / "benign_v1"
COMMIT = "8c02e56d2104b13e44486036acb713d3a91789df"
VERSION = "oe604.inmobiliaria.benign.bank.v1"
sys.path.insert(0, str(ROOT / "inference"))
from app.config import FIELD_LIMITS, MAX_MESSAGE_BYTES, MAX_REQUEST_BYTES
from src.validation import parse_http_json


def content(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(value):
    return hashlib.sha256(value).hexdigest()


def catalogue(reference_date):
    day = date.fromisoformat(reference_date)
    d1, d2 = (day + timedelta(days=1)).isoformat(), (day + timedelta(days=2)).isoformat()
    opportunity = "/oportunidades/00000000-0000-7000-8000-000000000001/"
    task = "/tareas/00000000-0000-7000-8000-000000000002/"
    visit = "/visitas/00000000-0000-7000-8000-000000000003/"
    # Una fila por intención, no barridos de valores ni cuotas para alcanzar un N.
    rows = [
        ("IQA-P01", "projects", "projects.list", "projects_query", "GET", "/proyectos/", {"q": "Residencial E2E"}, None,
         "Proyecto QA activo con nombre comercial ficticio y miembro autorizado.", "Listado filtrado por proyecto ficticio.", "apps/projects/views.py", "def project_list("),
        ("IQA-C01", "commercial", "sales.list", "prospect_filter", "GET", "/prospectos/", {"stage": "follow_up", "status": "open"}, None,
         "Oportunidad QA abierta en seguimiento, del workspace autorizado.", "Filtro por estado/etapa sin identidades personales.", "apps/sales/forms.py", "class ProspectListFilterForm("),
        ("IQA-C02", "commercial", "sales.opportunity", "commercial_detail", "GET", opportunity, None, None,
         "UUID simbólico enlazado a oportunidad ficticia del workspace, sesión válida.", "Detalle de oportunidad autorizado.", "apps/sales/views.py", "def opportunity_detail("),
        ("IQA-C03", "commercial", "sales.opportunity", "commercial_profile", "GET", opportunity + "perfil/", None, None,
         "Oportunidad ficticia accesible; ningún dato de la respuesta se incorpora al predictor.", "Perfil comercial consultado sin Body.", "apps/sales/views.py", "def opportunity_profile("),
        ("IQA-C04", "commercial", "sales.opportunity", "commercial_history", "GET", opportunity + "historial/", None, None,
         "Historial QA de notas y transiciones del workspace.", "Historial consultado sin exportar datos personales.", "apps/sales/views.py", "def opportunity_history("),
        ("IQA-C05", "commercial", "sales.opportunity", "stage_change", "POST", opportunity + "etapa/", None,
         {"to_stage_code": "follow_up", "reason": "Seguimiento QA OE6"}, "Oportunidad nueva/abierta y transición manual permitida.",
         "Etapa follow_up e historial de transición.", "apps/sales/forms.py", "class OpportunityStageForm("),
        ("IQA-C06", "commercial", "sales.opportunity", "interaction_note", "POST", opportunity + "interacciones/", None,
         {"type_code": "note", "notes": "Nota QA OE6"}, "Oportunidad abierta del workspace; nota sin resultado de llamada.",
         "Una interacción de tipo note.", "apps/sales/forms.py", "class InteractionCreateForm("),
        ("IQA-T01", "tasks", "agenda.tasks", "task_create", "POST", opportunity + "seguimientos/nuevo/", None,
         {"type_code": "call", "due_at": d1 + "T10:00", "notes": "Llamada ficticia QA"}, "Miembro activo y vencimiento futuro en zona America/Lima.",
         "Tarea de llamada pendiente.", "apps/agenda/forms.py", "class TaskCreateForm("),
        ("IQA-T02", "tasks", "agenda.tasks", "task_reschedule", "POST", task + "reprogramar/", None,
         {"due_at": d2 + "T10:00", "notes": "Reprogramación QA"}, "Tarea pendiente del workspace; nueva fecha futura.",
         "Vencimiento y notas actualizados; sigue pendiente.", "apps/agenda/forms.py", "class TaskRescheduleForm("),
        ("IQA-T03", "tasks", "agenda.tasks", "task_complete_call", "POST", task + "completar/", None,
         {"outcome_code": "contacted", "notes": "Contacto ficticio QA"}, "Llamada QA pendiente, simulada como realizada antes del vencimiento; miembro autorizado.",
         "Tarea completada, interacción contacted y transición correspondiente.", "apps/agenda/services/tasks.py", "def complete_call_task("),
        ("IQA-V01", "visits", "agenda.visits", "visit_schedule", "POST", opportunity + "visitas/nueva/", None,
         {"scheduled_at": d1 + "T11:00", "notes": "Visita ficticia QA"}, "Oportunidad abierta con evidencia de contacto exitoso; fecha futura.",
         "Visita programada y etapa visit_scheduled.", "apps/agenda/services/visits.py", "def schedule_visit("),
        ("IQA-V02", "visits", "agenda.visits", "visit_reschedule", "POST", visit + "reprogramar/", None,
         {"scheduled_at": d2 + "T14:00", "notes": "Visita QA reprogramada"}, "Visita programada del workspace y nueva fecha futura.",
         "Visita reprogramada manteniendo estado scheduled.", "apps/agenda/forms.py", "class VisitRescheduleForm("),
        ("IQA-V03", "visits", "agenda.visits", "visit_cancel", "POST", visit + "cancelar/", None,
         {}, "Última visita programada; cancelación autorizada.", "Visita cancelada y retorno a seguimiento.", "apps/agenda/services/visits.py", "def cancel_visit("),
        ("IQA-A01", "agenda", "agenda.daily", "agenda_query", "GET", "/agenda/", {"date": d2}, None,
         "Visita QA reprogramada para la fecha consultada; zona de workspace declarada.", "Proyección diaria refleja la visita antes de su cancelación.", "apps/agenda/views.py", "def agenda_index("),
    ]
    result = []
    for identifier, family, group, operation, method, path, query, body, before, after, file, anchor in rows:
        raw_body = urlencode(body) if body is not None else None
        def field(raw):
            return {"state": "absent", "raw": None} if raw is None else {"state": "empty" if raw == "" else "present", "raw": raw}
        result.append({"scenario_id": identifier, "family": family, "dependency_group": group,
                       "semantic_http_operation_key": operation, "preconditions": before, "expected_functional_result": after,
                       "reference": {"label": "benign", "basis": "diseño funcional y fuente fijada", "prediction_used": False,
                                     "exact_payload_executed": False, "scope_ratification": "pending_tesista"},
                       "source_reference": {"path": file, "anchor": anchor},
                       "format": "http-query" if query else "http-get" if body is None else "form-business-projection" if body else "empty-business-projection",
                       "envelope": {"contract_version": "oe4.http.v1", "predictors": {
                           "method": field(method), "path": field(path), "query": field(urlencode(query) if query else None), "body": field(raw_body)}}})
    return result


def audit(cases):
    exact, canonical = set(), set()
    for case in cases:
        envelope = case["envelope"]
        parse_http_json(content(envelope), field_limits=FIELD_LIMITS, max_request_bytes=MAX_REQUEST_BYTES, max_message_bytes=MAX_MESSAGE_BYTES)
        exact.add(sha(content(envelope)))
        normalized = json.loads(content(envelope))
        for name in ("query", "body"):
            raw = normalized["predictors"][name]["raw"]
            if raw is not None:
                pairs = parse_qsl(raw, keep_blank_values=True, strict_parsing=True)
                if any(key.lower() in {"csrfmiddlewaretoken", "password", "username", "email", "phone", "form_context", "token"} for key, _ in pairs):
                    raise ValueError("Información prohibida en la proyección.")
                normalized["predictors"][name]["raw"] = sorted(pairs)
        canonical.add(sha(content(normalized)))
    if len(exact) != len(cases) or len(canonical) != len(cases) or len({c["scenario_id"] for c in cases}) != len(cases):
        raise ValueError("No se admiten duplicados en el banco.")
    return {"scenarios": len(cases), "unique_exact": len(exact), "unique_canonical": len(canonical),
            "families": dict(Counter(c["family"] for c in cases)), "formats": dict(Counter(c["format"] for c in cases)),
            "dependency_groups": dict(Counter(c["dependency_group"] for c in cases)),
            "statistical_independence": "not_established", "effective_sample_size": None,
            "collection_inference_executed": False}


def freeze(repository, reference_date):
    if TARGET.exists():
        raise ValueError("No se sobrescribe el banco congelado.")
    cases = catalogue(reference_date)
    sources = {}
    for case in cases:
        ref = case["source_reference"]
        if ref["path"] not in sources:
            sources[ref["path"]] = subprocess.run(["git", "-C", str(repository), "show", COMMIT + ":" + ref["path"]], capture_output=True, check=True).stdout
        ref["line"] = next(i for i, line in enumerate(sources[ref["path"]].decode().splitlines(), 1) if ref["anchor"] in line)
    data = {"collection_version": VERSION, "source_commit": COMMIT, "reference_date": reference_date,
            "population": "Banco intencional de descriptores explícitos de operaciones privadas QA, no tráfico observado ni reserva externa.",
            "symbolic_identifiers": "UUIDv7 ficticios por recurso; no son los UUID generados por PostgreSQL para la ejecución HTTP y no autorizan acceso.",
            "representation": "GET declarados y proyecciones URL-encoded de campos de negocio, con CSRF/sesión e identidad personal excluidos. No son mensajes POST completos ni replayables.",
            "reference_scope": "Referencia benigna previa a predicciones. La evidencia HTTP posterior corrobora ramas semánticas, no la ejecución exacta de estos sobres simbólicos. Alcance pendiente de ratificación.",
            "limitations": ["Una aplicación/versión, workspace y flujo relacionado; sin muestreo probabilístico ni independencia", "Contextos por escenario, no una secuencia ejecutable", "No cubre autenticación ni captura pública con tokens o datos personales", "No sustenta FAR poblacional ni monitorización transparente"],
            "scenarios": cases}
    encoded = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()
    manifest = {"collection_version": VERSION, "collection_sha256": sha(encoded), "builder_sha256": sha(Path(__file__).read_bytes()),
                "source_commit": COMMIT, "source_sha256": {name: sha(blob) for name, blob in sources.items()},
                "audit": audit(cases), "state": "frozen_not_inferred_pending_scope_ratification"}
    TARGET.mkdir()
    (TARGET / "collection.json").write_bytes(encoded)
    (TARGET / "freeze.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    return manifest


def check():
    manifest = json.loads((TARGET / "freeze.json").read_text())
    raw = (TARGET / "collection.json").read_bytes()
    if sha(raw) != manifest["collection_sha256"] or sha(Path(__file__).read_bytes()) != manifest["builder_sha256"]:
        raise ValueError("La colección/constructor no coincide con la congelación.")
    if audit(json.loads(raw)["scenarios"]) != manifest["audit"]:
        raise ValueError("La auditoría difiere de la congelación.")
    if any(name in sys.modules for name in ("src.artifacts", "src.inference", "numpy", "sklearn", "joblib")):
        raise RuntimeError("La colección debe comprobarse sin módulos ML.")
    return manifest


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "check"))
    parser.add_argument("--repository", type=Path)
    parser.add_argument("--reference-date")
    args = parser.parse_args()
    result = freeze(args.repository, args.reference_date) if args.action == "freeze" else check()
    print(json.dumps({"collection_sha256": result["collection_sha256"], "audit": result["audit"]}, ensure_ascii=False))

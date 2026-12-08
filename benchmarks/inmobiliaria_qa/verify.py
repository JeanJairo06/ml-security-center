"""Postcondiciones ORM de solo lectura en el workspace QA ficticio."""

import json
from django.conf import settings
from django.contrib.auth import get_user_model
from apps.agenda.models import Task, Visit
from apps.sales.models import Interaction, Opportunity, StageHistory
from apps.workspaces.models import WorkspaceMembership


def verify():
    if settings.APP_ENV != "oe604-qa" or settings.DATABASES["default"]["NAME"] != "inmobiliaria_oe604_qa":
        raise RuntimeError("La verificación requiere PostgreSQL QA.")
    opportunity = Opportunity.objects.get()
    user = get_user_model().objects.get(email="asesor.e2e@example.com")
    task = Task.objects.get()
    visit = Visit.objects.get()
    checks = {
        "single_active_membership": WorkspaceMembership.objects.filter(user=user, workspace=opportunity.workspace, is_active=True).count() == 1,
        "opportunity_open_follow_up": opportunity.stage_code == "follow_up" and opportunity.status == "open",
        "interaction_note": Interaction.objects.filter(opportunity=opportunity, type_code="note", notes="Nota QA OE6").count() == 1,
        "call_result_contacted": Interaction.objects.filter(opportunity=opportunity, type_code="call", outcome_code="contacted").count() == 1,
        "task_completed": task.status_code == "completed" and task.completed_at is not None,
        "task_rescheduled_notes": task.notes == "Reprogramación QA",
        "visit_cancelled": visit.status_code == "cancelled" and visit.cancelled_at is not None,
        "visit_rescheduled_notes": visit.notes == "Visita QA reprogramada",
        "workspace_consistency": task.workspace_id == visit.workspace_id == opportunity.workspace_id,
        "stage_history": StageHistory.objects.filter(opportunity=opportunity).count() == 4,
        "rate_limits_kept_active": settings.RATELIMIT_ENABLED,
    }
    return {"postconditions": checks, "all_passed": all(checks.values()),
            "counts": {"opportunities": 1, "tasks": 1, "visits": 1, "interactions": Interaction.objects.count(),
                       "stage_history": StageHistory.objects.count()}}


if __name__ == "__main__":
    report = verify()
    print(json.dumps(report))
    if not report["all_passed"]:
        raise SystemExit(1)

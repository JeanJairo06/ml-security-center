"""Se ejecuta desde manage.py shell en QA nuevo; reutiliza el fixture comercial original."""

from datetime import timedelta
from io import StringIO
import json
import os

from django.conf import settings
from django.core.management import call_command
from django.contrib.auth import get_user_model

from apps.e2e_support.management.commands.seed_e2e import E2E_USER_EMAIL
from apps.agenda.services.daily_agenda import get_workspace_today
from apps.projects.models import Project
from apps.sales.models import Opportunity


def prepare():
    if settings.APP_ENV != "oe604-qa" or settings.DATABASES["default"]["NAME"] != "inmobiliaria_oe604_qa" or str(settings.BASE_DIR) != "/workspace/inmobiliaria":
        raise RuntimeError("Solo QA PostgreSQL nuevo y autorizado.")
    if get_user_model().objects.exists() or len(os.environ.get("QA_HTTP_PASSWORD", "")) < 32:
        raise RuntimeError("No se sobrescriben usuarios existentes ni se usa una clave vacía.")
    call_command("prepare_e2e_opportunity", stdout=StringIO())
    user = get_user_model().objects.get(email=E2E_USER_EMAIL)
    user.set_password(os.environ["QA_HTTP_PASSWORD"])
    user.save(update_fields=["password"])
    opportunity = Opportunity.objects.select_related("workspace").get()
    today = get_workspace_today(workspace=opportunity.workspace)
    project = Project.objects.get()
    return {"opportunity_id": str(opportunity.pk), "project_id": str(project.pk),
            "reference_date": today.isoformat(), "day1": (today + timedelta(days=1)).isoformat(),
            "day2": (today + timedelta(days=2)).isoformat(),
            "controls": {"csrf_middleware": "django.middleware.csrf.CsrfViewMiddleware" in settings.MIDDLEWARE,
                         "auth_middleware": "django.contrib.auth.middleware.AuthenticationMiddleware" in settings.MIDDLEWARE,
                         "workspace_middleware": "apps.workspaces.middleware.WorkspaceContextMiddleware" in settings.MIDDLEWARE,
                         "rate_limit_enabled": settings.RATELIMIT_ENABLED,
                         "debug": settings.DEBUG, "csp_report_only": settings.CSP_REPORT_ONLY},
            "initial": {"opportunities": 1, "stage": opportunity.stage_code, "status": opportunity.status}}


if __name__ == "__main__":
    print(json.dumps(prepare()))

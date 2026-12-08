"""Cliente HTTP explícito Django; cookies/CSRF solo en memoria y sondas separadas."""

from collections import Counter
from html.parser import HTMLParser
import http.cookiejar
import json
import re
import sys
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, HTTPCookieProcessor, Request, build_opener

sys.path.insert(0, "/reuse")
from probe_client import submit_probe

BASE = "http://inmobiliaria.qa.test:8000"


class Tokens(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.csrf = None
        self.feed(content)

    def handle_starttag(self, tag, attributes):
        values = dict(attributes)
        if tag == "input" and values.get("name") == "csrfmiddlewaretoken":
            self.csrf = values.get("value")


class Redirects(HTTPRedirectHandler):
    def __init__(self):
        self.counts = Counter()

    def redirect_request(self, request, file, code, message, headers, newurl):
        if urlsplit(newurl).netloc not in {"", urlsplit(BASE).netloc}:
            raise RuntimeError("Se rechazó redirección fuera de QA.")
        self.counts[str(code)] += 1
        return super().redirect_request(request, file, code, message, headers, newurl)


class Client:
    def __init__(self):
        self.redirects = Redirects()
        self.jar = http.cookiejar.CookieJar()
        self.opener = build_opener(HTTPCookieProcessor(self.jar), self.redirects)
        self.csrf = None
        self.terminal = Counter()
        self.completed = []

    def send(self, path, data=None):
        if not path.startswith("/") or path.startswith("//"):
            raise ValueError("Solo rutas del entorno QA.")
        headers = {"Origin": BASE, "Referer": BASE + path}
        if data is not None:
            if not self.csrf:
                raise RuntimeError("Falta CSRF emitido por el servidor.")
            data = urlencode({"csrfmiddlewaretoken": self.csrf, **data}).encode()
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        with self.opener.open(Request(BASE + path, data=data, headers=headers), timeout=20) as response:
            content = response.read().decode()
            self.terminal[str(response.status)] += 1
            token = Tokens(content).csrf
            if token:
                self.csrf = token
            if response.status != 200:
                raise RuntimeError("Respuesta terminal no exitosa.")
            return urlsplit(response.geturl()).path, content


def main():
    context = json.load(sys.stdin)
    client = Client()
    opportunity = "/oportunidades/" + context["opportunity_id"] + "/"
    stage = "login"
    try:
        path, _ = client.send(opportunity)
        assert path == "/login/", "Falta protección de área privada"
        path, _ = client.send("/login/", {"username": "asesor.e2e@example.com", "password": context.pop("password")})
        assert path == "/", "Login no completado"
        stage = "projects_query"
        _, content = client.send("/proyectos/?" + urlencode({"q": "Residencial E2E"}))
        assert "Residencial E2E" in content
        client.completed.append(stage)
        stage = "commercial_detail"
        _, content = client.send(opportunity)
        assert "Prospecto Comercial E2E" in content
        client.completed.append(stage)
        stage = "commercial_profile"
        client.send(opportunity + "perfil/")
        client.completed.append(stage)
        stage = "stage_change"
        client.send(opportunity + "etapa/", {"to_stage_code": "follow_up", "reason": "Seguimiento QA OE6"})
        client.completed.append(stage)
        stage = "interaction_note"
        client.send(opportunity + "interacciones/", {"type_code": "note", "outcome_code": "", "notes": "Nota QA OE6", "occurred_at": ""})
        client.completed.append(stage)
        stage = "task_create"
        client.send(opportunity + "seguimientos/nuevo/")
        _, content = client.send(opportunity + "seguimientos/nuevo/", {
            "type_code": "call", "due_at": context["day1"] + "T10:00", "notes": "Llamada ficticia QA",
        })
        task = re.search(r"/tareas/([0-9a-f-]+)/completar/", content).group(1)
        client.completed.append(stage)
        stage = "task_reschedule"
        task_base = "/tareas/" + task + "/"
        client.send(task_base + "reprogramar/")
        client.send(task_base + "reprogramar/", {"due_at": context["day2"] + "T10:00", "notes": "Reprogramación QA"})
        client.completed.append(stage)
        stage = "task_complete_call"
        client.send(task_base + "completar/")
        client.send(task_base + "completar/", {"outcome_code": "contacted", "notes": "Contacto ficticio QA"})
        client.completed.append(stage)
        stage = "visit_schedule"
        client.send(opportunity + "visitas/nueva/")
        _, content = client.send(opportunity + "visitas/nueva/", {"scheduled_at": context["day1"] + "T11:00", "notes": "Visita ficticia QA"})
        visit = re.search(r"/visitas/([0-9a-f-]+)/reprogramar/", content).group(1)
        visit_base = "/visitas/" + visit + "/"
        client.completed.append(stage)
        stage = "visit_reschedule"
        client.send(visit_base + "reprogramar/")
        client.send(visit_base + "reprogramar/", {"scheduled_at": context["day2"] + "T14:00", "notes": "Visita QA reprogramada"})
        client.completed.append(stage)
        stage = "agenda_query"
        _, content = client.send("/agenda/?" + urlencode({"date": context["day2"]}))
        assert "Visita QA reprogramada" in content, "Agenda no refleja reprogramación"
        client.completed.append(stage)
        stage = "visit_cancel"
        client.send(visit_base + "cancelar/", {})
        client.completed.append(stage)
        stage = "commercial_history"
        _, content = client.send(opportunity + "historial/")
        assert "Nota QA OE6" in content and "Contacto ficticio QA" in content
        client.completed.append(stage)
        stage = "prospect_filter"
        client.send("/prospectos/?stage=follow_up&status=open")
        client.completed.append(stage)
        # La sonda proviene del plan histórico del perfil, jamás del HTML/request del negocio.
        probe = {"method": "GET", "uri": "/products?category=fictional", "observed_content_length": "0"}
        probes = [submit_probe(context, probe) for _ in range(3)]
        assert all(result["status"] == 202 for result in probes), "Sonda no recibida por circuito existente"
        print(json.dumps({"completed_operations": client.completed, "terminal_statuses": dict(client.terminal),
                          "redirect_statuses": dict(client.redirects.counts), "business_errors": 0,
                          "explicit_probe_acknowledgements": dict(Counter(str(p["status"]) for p in probes)),
                          "new_collection_inference": False}))
    except Exception as error:
        print(json.dumps({"completed_operations": client.completed, "failed_stage": stage,
                          "error_type": type(error).__name__, "business_errors": 1}))
        raise SystemExit(1)


if __name__ == "__main__":
    main()

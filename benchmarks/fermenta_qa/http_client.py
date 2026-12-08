"""Cliente funcional HTTP explícito; snapshots/cookies solo en memoria, nunca hacia F03."""

from datetime import date, timedelta
from html.parser import HTMLParser
import http.cookiejar
import json
import sys
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, Request, build_opener

BASE = "http://app.fermenta.test"


class Page(HTMLParser):
    def __init__(self, content):
        super().__init__(convert_charrefs=True)
        self.csrf = None
        self.snapshots = {}
        self.feed(content)

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if attributes.get("data-csrf"):
            self.csrf = attributes["data-csrf"]
        if tag == "meta" and attributes.get("name") == "csrf-token":
            self.csrf = attributes.get("content")
        if attributes.get("wire:snapshot"):
            encoded = attributes["wire:snapshot"]
            snapshot = json.loads(encoded)
            self.snapshots[snapshot["memo"]["name"]] = encoded


class FunctionalClient:
    def __init__(self):
        self.opener = build_opener(HTTPCookieProcessor(http.cookiejar.CookieJar()))
        self.snapshots = {}
        self.csrf = None
        self.counts = {"get_200": 0, "livewire_post_200": 0}

    def ingest(self, content):
        page = Page(content)
        if page.csrf:
            self.csrf = page.csrf
        self.snapshots.update(page.snapshots)

    def get(self, path):
        with self.opener.open(BASE + path, timeout=20) as response:
            assert response.status == 200, "GET no exitoso"
            self.ingest(response.read().decode())
            self.counts["get_200"] += 1
            return response.geturl()

    def update(self, component, updates=None, method=None, params=None):
        if component not in self.snapshots:
            raise AssertionError("Componente esperado no renderizado: " + component)
        payload = {"_token": self.csrf, "components": [{
            "snapshot": self.snapshots[component], "updates": updates or {},
            "calls": [{"path": "", "method": method, "params": params or []}] if method else [],
        }]}
        request = Request(BASE + "/livewire/update", data=json.dumps(payload).encode(), headers={
            "Content-Type": "application/json", "Accept": "application/json", "X-Livewire": "true",
            "Origin": BASE, "Referer": BASE,
        }, method="POST")
        with self.opener.open(request, timeout=20) as response:
            assert response.status == 200, "POST Livewire no exitoso"
            result = json.load(response)
        self.counts["livewire_post_200"] += 1
        returned = result["components"][0]
        self.snapshots[component] = returned["snapshot"]
        snapshot = json.loads(returned["snapshot"])
        assert not snapshot["memo"].get("errors"), "Validación de negocio no completada"
        effects = returned.get("effects", {})
        for event in effects.get("dispatches", []):
            parameters = event.get("params", {})
            assert not isinstance(parameters, dict) or parameters.get("type") != "error", "La operación reportó un error de negocio"
        self.ingest(effects.get("html", ""))
        return snapshot, effects

    def modal(self, name, arguments):
        self.update("livewire-ui-modal", method="openModal", params=[name, arguments])
        assert name in self.snapshots, "Modal de negocio no renderizado"

    def login(self, password):
        assert self.get("/products/purchase-sales").endswith("/login"), "Falta rechazo de acceso anónimo"
        self.update("auth.login", {"email": "qa-operator@example.test", "password": password}, "login")
        assert not self.get("/profile").endswith("/login"), "Login HTTP no completado"

    def perform_flow(self, stage):
        if stage == "products":
            self.get("/products/purchase-sales")
            self.modal("products.product-form", {"id": 1, "type": "purchase_sale"})
            self.update("products.product-form", {"state.name": "Producto QA A HTTP"}, "save")
        elif stage == "clients":
            self.get("/clients")
            self.modal("clients.client-form", {"clientId": 1})
            self.update("clients.client-form", {"state.last_name": "Ficticio HTTP"}, "save")
        elif stage == "orders":
            self.get("/orders/create")
            self.update("orders.order-form", {
                "state.client_id": 1, "state.pickup_date": (date.today() + timedelta(days=2)).isoformat(),
            }, "nextStep")
            self.update("orders.order-form", {"selectedProductId": 1, "calculatedQuantity": 2}, "confirmAddProduct")
            self.update("orders.order-form", method="nextStep")
            self.update("orders.order-form", {"state.delivery_type": "pickup"}, "save")
        elif stage == "inventory":
            self.get("/production/stock-movements")
            self.modal("products.stock-adjustment-form", {"productId": 1, "mode": "adjustment"})
            self.update("products.stock-adjustment-form", {
                "adjustmentMode": "direct", "quantity": "2.000", "reason": "Recuento ficticio HTTP QA",
            }, "save")
        elif stage == "sales":
            self.get("/sales-point")
            self.update("sales.sales-point", method="addProduct", params=[1])
            _, effects = self.update("sales.sales-point", method="confirmSale", params=["10.00", False, None])
            assert any(event["name"] == "sale-completed" for event in effects.get("dispatches", [])), "Venta no confirmada"
        elif stage == "queries":
            self.get("/sales/accounts-receivable")
            self.update("sales.accounts-receivable", {"search": "Cliente QA"})
        else:
            raise ValueError("Flujo fuera del protocolo")


def main():
    credentials = json.load(sys.stdin)
    client = FunctionalClient()
    completed = []
    stage = "login"
    try:
        client.login(credentials["password"])
        del credentials
        requested = sys.argv[1:] or ["products", "clients", "orders", "inventory", "sales", "queries"]
        for stage in requested:
            client.perform_flow(stage)
            completed.append(stage)
        print(json.dumps({"completed_flows": completed, "http_counts": client.counts, "errors": 0,
                          "controls": "login, sesión, CSRF, snapshots firmados y permisos originales; sin bypass"}))
    except Exception as error:
        print(json.dumps({"completed_flows": completed, "failed_stage": stage, "error_type": type(error).__name__,
                          "http_status": error.code if isinstance(error, HTTPError) else None,
                          "message": str(error) if isinstance(error, AssertionError) else "Fallo HTTP/cliente; sin volcar contenido ni credenciales",
                          "http_counts": client.counts}))
        raise SystemExit(1)


if __name__ == "__main__":
    main()

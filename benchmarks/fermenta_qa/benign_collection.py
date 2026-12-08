"""Catálogo explícito y congelación de un banco benigno; solo análisis estático y parser HTTP."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import parse_qsl, urlencode

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
DESTINATION = HERE / "benign_v1"
SOURCE_COMMIT = "fb7e385b4451a2ef5887d2fb9f2941d3ab2c6789"
VERSION = "oe604.fermenta.benign.bank.v1"
sys.path.insert(0, str(ROOT / "inference"))

from app.config import FIELD_LIMITS, MAX_MESSAGE_BYTES, MAX_REQUEST_BYTES
from src.validation import decode_json, parse_http_json

SOURCES = {
    "products.catalogue": "app/Livewire/Products/PurchaseSales/Index.php",
    "products.form": "app/Livewire/Products/ProductForm.php",
    "clients.index": "app/Livewire/Clients/Index.php",
    "orders.form": "app/Livewire/Orders/OrderForm.php",
    "sales.cart": "app/Livewire/Traits/WithCartManagement.php",
    "sales.confirm": "app/Livewire/Sales/SalesPoint.php",
    "inventory.history": "app/Livewire/Production/StockMovementsList.php",
    "inventory.form": "app/Livewire/Products/StockAdjustmentForm.php",
    "queries.receivables": "app/Livewire/Sales/AccountsReceivable.php",
    "product.rules": "app/Services/Products/Validation/ProductValidationService.php",
    "stock.types": "app/Models/Production/StockMovement.php",
}

COMPONENTS = {
    "products.catalogue": "products.purchase-sales",
    "products.form": "products.product-form",
    "clients.index": "clients.index",
    "orders.form": "orders.order-form",
    "sales.cart": "sales.sales-point",
    "inventory.history": "production.stock-movements-list",
    "inventory.form": "products.stock-adjustment-form",
    "queries.receivables": "sales.accounts-receivable",
}


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(content):
    return hashlib.sha256(content).hexdigest()


def observation(raw):
    return {"state": "present", "raw": raw} if raw is not None else {"state": "absent", "raw": None}


def scenario(identifier, family, group, intent, preconditions, oracle, source, anchor,
             *, path=None, query=None, updates=None, method=None, params=None):
    is_json = path is None
    raw_body = None
    if is_json:
        raw_body = encoded({"components": [{
            "updates": updates or {},
            "calls": [{"path": "", "method": method, "params": params or []}] if method else [],
        }]}).decode()
    return {
        "scenario_id": identifier, "family": family, "dependency_group": group,
        "source_component": COMPONENTS[group], "semantic_key": group + ":" + intent,
        "functional_intent": intent, "preconditions": preconditions,
        "expected_functional_result": oracle,
        "reference": {"label": "benign", "basis": "intención legítima y precondiciones declaradas, revisión estática del código fijado",
                      "prediction_used": False, "individual_scenario_executed": False,
                      "independent_functional_review": "pending_tesista"},
        "source_reference": {"path": SOURCES[source], "anchor": anchor},
        "format": "livewire-business-projection-json" if is_json else ("http-query" if query else "http-get"),
        "representation_scope": "updates/calls sin snapshot, memo, checksum ni CSRF; no es un mensaje Livewire completo" if is_json else "solicitud GET declarada, no capturada; autenticación fuera de los predictores",
        "envelope": {"contract_version": "oe4.http.v1", "predictors": {
            "method": observation("POST" if is_json else "GET"),
            "path": observation(path or "/livewire/update"),
            "query": observation(urlencode(query) if query else None), "body": observation(raw_body),
        }},
    }


def catalogue():
    """Una fila manual por intención: no productos cartesianos ni iteración de valores/fixtures previas."""
    c = scenario
    return [
        c("FQB-P01", "products", "products.catalogue", "buscar producto por denominación comercial ficticia",
          "Catálogo QA con producto Harina QA; permiso listar productos.",
          "El listado queda limitado por la búsqueda, sin escribir stock.", "products.catalogue", "public function updatingSearch(",
          path="/products/purchase-sales", query={"search": "Harina QA"}),
        c("FQB-P02", "products", "products.catalogue", "combinar categoría y proveedor de catálogo",
          "Categoría 1 y proveedor ficticio 1 del mismo tenant; productos en ambas condiciones.",
          "Se aplica la intersección de filtros de categoría/proveedor.", "products.catalogue", "public function updatingSupplier(",
          path="/products/purchase-sales", query={"category": 1, "supplier": 1}),
        c("FQB-P03", "products", "products.catalogue", "consultar productos desactivados",
          "Existen productos QA desactivados; permiso listar productos.",
          "Se consulta el subconjunto inactivo sin reactivar productos.", "products.catalogue", "public string $state",
          path="/products/purchase-sales", query={"state": "inactivos"}),
        c("FQB-P04", "products", "products.form", "actualizar precio comercial de venta",
          "Producto de compra/venta editable, compra 5, venta 10, proveedor 1 y resto del formulario válido; sin PII.",
          "Precio de venta 12.50, manteniendo proveedor y stock.", "products.form", "public function save(",
          updates={"state.sale_price": "12.50", "state.supplier_id": 1}, method="save"),
        c("FQB-P05", "products", "products.form", "configurar unidad de compra y conversión",
          "Producto editable sin transacciones, unidad base 1 y caja 2 válidas, proveedor 1, formulario restante válido.",
          "Unidad de compra 2 y factor 12 almacenados; no se registra una compra.", "product.rules", '"{$p}conversion_factor"',
          updates={"state.purchase_unit_of_measure_id": 2, "state.conversion_factor": "12"}, method="save"),
        c("FQB-P06", "products", "products.form", "ajustar umbral operativo de stock mínimo",
          "Producto editable con stock 100, proveedor 1 y resto del formulario válido.",
          "Stock mínimo 15, sin modificar el saldo 100.", "product.rules", '"{$p}minimum_stock"',
          updates={"state.minimum_stock": "15"}, method="save"),

        c("FQB-C01", "clients", "clients.index", "buscar cliente por alias empresarial ficticio",
          "Organización cliente ficticia con alias CLI-QA-A; sin nombres personales, contactos o documentos en la entrada.",
          "Se aplica la búsqueda al listado; no se consulta un proveedor documental externo.", "clients.index", "public function updatingSearch(",
          path="/clients", query={"search": "CLI-QA-A"}),
        c("FQB-C02", "clients", "clients.index", "filtrar clientes por tipo de catálogo documental incluyendo archivados",
          "Tipo de documento de catálogo 2 y clientes QA activos/archivados; no se transmite número documental.",
          "Se filtra por tipo 2 con ámbito de estado todos.", "clients.index", "public function updatingDocumentType(",
          path="/clients", query={"documentType": 2, "state": "todos"}),
        c("FQB-C03", "clients", "clients.index", "consultar clientes archivados",
          "Clientes QA archivados y permiso listar clientes.",
          "Solo se muestran clientes archivados sin restaurarlos.", "clients.index", "public string $state",
          path="/clients", query={"state": "inactivos"}),
        c("FQB-C04", "clients", "clients.index", "ordenar listado por identidad visible sin transmitir identidades",
          "Listado QA autorizado; orden distinto de display_name; sin datos personales en el sobre.",
          "Se solicita orden por display_name y reinicio de página; compatibilidad SQL no comprobada en este escenario nuevo.", "clients.index", "public function sortBy(",
          method="sortBy", params=["display_name"]),
        c("FQB-C05", "clients", "clients.index", "restablecer filtros de listado de clientes",
          "Listado con búsqueda/filtros no predeterminados; actor autorizado.",
          "Búsqueda y tipo vacíos, estado activos y orden por defecto.", "clients.index", "public function resetFilters(", method="resetFilters"),

        c("FQB-O01", "orders", "orders.form", "abrir creación de pedido único",
          "Tenant QA activo, cuenta con permiso crear pedidos y configuración MAIN válida.",
          "Wizard de pedido único disponible, sin guardar un pedido.", "orders.form", "public function mount(", path="/orders/create"),
        c("FQB-O02", "orders", "orders.form", "validar cliente y fecha de recogida para avanzar",
          "Wizard en paso 1, cliente ficticio 1 del tenant, reloj QA 2026-12-08 y formulario de pedido único.",
          "Avanza al paso 2 con recogida válida el 2026-12-10.", "orders.form", "public function nextStep(",
          updates={"state.client_id": 1, "state.pickup_date": "2026-12-10"}, method="nextStep"),
        c("FQB-O03", "orders", "orders.form", "volver al paso previo para revisar pedido",
          "Wizard en paso 3 con borrador y elementos QA válidos.",
          "Retorna al paso 2 y conserva el borrador, sin crear un pedido.", "orders.form", "public function previousStep(", method="previousStep"),
        c("FQB-O04", "orders", "orders.form", "aplicar descuento ordinario al pedido en borrador",
          "Borrador con subtotal 50, sin impuestos y descuento 0; descuento 3 por debajo del máximo de 10%.",
          "Descuento efectivo 3 y total 47, sin guardar todavía.", "orders.form", "public function updatedStateDiscount(", updates={"state.discount": "3.00"}),
        c("FQB-O05", "orders", "orders.form", "guardar pedido con recogida en tienda",
          "Wizard con cliente 1, dos unidades de panadería QA a precio 10, fecha válida, resto del estado válido y permiso crear pedidos.",
          "Se crea un pedido de recogida con total 20; no se transmite dirección ni identidad personal.", "orders.form", "public function save(",
          updates={"state.delivery_type": "pickup"}, method="save"),
        c("FQB-O06", "orders", "orders.form", "descartar borrador de pedido sin confirmar",
          "Wizard de creación con borrador no persistido; sesión QA válida.",
          "Se borra el borrador de sesión y se retorna al listado sin crear pedido.", "orders.form", "public function cancel(", method="cancel"),

        c("FQB-S01", "sales", "sales.cart", "incrementar cantidad de una línea del carrito",
          "POS autorizado, línea 0 con una unidad y precio 10.", "La cantidad de la línea pasa a dos y se conserva en la sesión QA.",
          "sales.cart", "public function incrementQuantity(", method="incrementQuantity", params=[0]),
        c("FQB-S02", "sales", "sales.cart", "reducir cantidad conservando la línea",
          "Línea 0 con tres unidades; producto y precios válidos.", "La cantidad pasa de tres a dos, sin eliminar la línea.",
          "sales.cart", "public function decrementQuantity(", method="decrementQuantity", params=[0]),
        c("FQB-S03", "sales", "sales.cart", "retirar una línea de un carrito con varios productos",
          "Carrito con dos líneas válidas; retirada autorizada de la primera.", "Se elimina la línea 0, se reindexa y se conserva la otra línea.",
          "sales.cart", "public function removeItem(", method="removeItem", params=[0]),
        c("FQB-S04", "sales", "sales.cart", "aplicar descuento comercial de línea",
          "Línea 0 con importe bruto 20 y descuento inicial 0.", "Descuento 2.50 y neto de línea 17.50, sin confirmar venta.",
          "sales.cart", "public function updateItemDiscount(", method="updateItemDiscount", params=[0, "2.50"]),
        c("FQB-S05", "sales", "sales.cart", "aplicar redondeo ordinario al total",
          "Carrito válido con total 20.75 y descuento previo 0.", "Se aplica descuento de redondeo 0.75 para obtener 20.",
          "sales.cart", "public function applyRounding(", method="applyRounding"),
        c("FQB-S06", "sales", "sales.cart", "vaciar carrito no confirmado",
          "Carrito con varias líneas y ninguna venta confirmada para ese borrador.", "Carrito vacío y estado de venta de borrador restablecido.",
          "sales.cart", "public function clearCart(", method="clearCart"),
        c("FQB-S07", "sales", "sales.cart", "confirmar venta al contado con caja abierta",
          "Caja QA abierta, empleado asociado, pago efectivo y comprobante válidos; dos unidades a precio 10, saldo inicial 100.",
          "Una venta confirmada y pagada de 20, stock 98 y movimiento correspondiente.",
          "sales.confirm", "public function confirmSale(", method="confirmSale", params=["20.00", False, None]),

        c("FQB-I01", "inventory", "inventory.history", "consultar movimientos de venta de un producto",
          "Movimientos QA de varios tipos, producto 1 del tenant; permiso listar productos.",
          "Se combinan los filtros de tipo sale y producto 1, sin modificar stock.", "inventory.history", "if ($this->movementType)",
          path="/production/stock-movements", query={"movementType": "sale", "productId": 1}),
        c("FQB-I02", "inventory", "inventory.history", "consultar auditoría de stock por periodo",
          "Movimientos QA dentro/fuera del 1 al 8 de diciembre; zona horaria empresarial fija.",
          "Se consulta el intervalo de fechas según la zona horaria de la empresa.", "inventory.history", "if ($this->dateFrom)",
          path="/production/stock-movements", query={"dateFrom": "2026-12-01", "dateTo": "2026-12-08"}),
        c("FQB-I03", "inventory", "inventory.form", "reconciliar stock mediante conteo físico",
          "Modal adjustment autorizado, producto con saldo 100 y clave operativa generada por el servidor.",
          "Conteo 103 implica ajuste +3 y saldo 103.", "inventory.form", "public function save(",
          updates={"adjustmentMode": "count", "countedStock": "103.000", "reason": "Recuento QA"}, method="save"),
        c("FQB-I04", "inventory", "inventory.form", "registrar disminución ordinaria con confirmación",
          "Modal adjustment autorizado, saldo 100 y clave operativa de servidor; disminución confirmada sin saldo negativo.",
          "Ajuste -2, saldo final 98 y trazabilidad del movimiento.", "inventory.form", "private function validateDecreaseConfirmation(",
          updates={"adjustmentMode": "direct", "quantity": "-2.000", "reason": "Salida QA", "confirmDecrease": True}, method="save"),
        c("FQB-I05", "inventory", "inventory.form", "registrar saldo inicial de producto sin actividad",
          "Modal montado con mode=opening, producto QA sin actividad y saldo 0, permiso registrar saldo inicial productos; modo no alterado por el sobre.",
          "Saldo inicial 12.500 y un movimiento de apertura.", "inventory.form", "public function mount(", updates={"quantity": "12.500"}, method="save"),
        c("FQB-I06", "inventory", "inventory.history", "restablecer filtros de auditoría de stock",
          "Filtros no predeterminados en auditoría QA.", "Filtros restablecidos sin cambios de stock.",
          "inventory.history", "public function resetFilters(", method="resetFilters"),

        c("FQB-Q01", "queries", "queries.receivables", "consultar deudas sin abonos",
          "Ventas QA confirmadas pendientes con y sin abonos; permiso de cuentas por cobrar.",
          "Solo aparecen cuentas que cumplen sin_abonos.", "queries.receivables", "private array $allowedSituations",
          path="/sales/accounts-receivable", query={"situation": "sin_abonos"}),
        c("FQB-Q02", "queries", "queries.receivables", "consultar deuda por antigüedad",
          "Reloj QA 2026-12-08 y deudas ficticias de distintas antigüedades.",
          "Se aplica el filtro documentado de antigüedad de 15 días.", "queries.receivables", "private array $allowedDebtAges",
          path="/sales/accounts-receivable", query={"debtAge": "15"}),
        c("FQB-Q03", "queries", "queries.receivables", "consultar saldos dentro de un intervalo monetario",
          "Saldos QA positivos de distintos importes, mínimo no mayor que máximo.",
          "Se filtra el saldo pendiente entre 50 y 500.", "queries.receivables", "private function sanitizeBalance(",
          path="/sales/accounts-receivable", query={"minimumBalance": "50.00", "maximumBalance": "500.00"}),
        c("FQB-Q04", "queries", "queries.receivables", "ordenar cuentas por saldo pendiente",
          "Listado QA ordenado inicialmente por pending_balance descendente.",
          "El orden cambia a ascendente y se restablece la página.", "queries.receivables", "public function sortBy(", method="sortBy", params=["pending_balance"]),
        c("FQB-Q05", "queries", "queries.receivables", "refrescar saldos después de un abono ficticio",
          "Abono QA ya registrado por un flujo autorizado y listado montado; no se envían datos del pagador.",
          "Se incrementa refreshKey y se vuelve a consultar el saldo actualizado.", "queries.receivables", "public function refresh(", method="refresh"),
        c("FQB-Q06", "queries", "queries.receivables", "restablecer filtros de cuentas por cobrar",
          "Filtros financieros no predeterminados en listado QA.", "Se restablecen filtros y orden inicial de saldos.",
          "queries.receivables", "public function resetFilters(", method="resetFilters"),
    ]


def fingerprint(envelope, normalized=False, template=False):
    predictors = json.loads(encoded(envelope["predictors"]))
    if normalized or template:
        for name in ("query", "body"):
            raw = predictors[name]["raw"]
            if raw is not None:
                predictors[name]["raw"] = sorted(parse_qsl(raw, keep_blank_values=True, strict_parsing=True)) if name == "query" else decode_json(raw.encode())
    if template:
        def mask(value, key=None):
            if isinstance(value, dict):
                return {name: mask(item, name) for name, item in value.items()}
            if isinstance(value, (list, tuple)):
                return [mask(item) for item in value]
            if key in {"method", "state"}:
                return value
            if isinstance(value, str):
                return "<text>"
            return "<bool>" if isinstance(value, bool) else "<number>" if isinstance(value, (int, float)) else None
        predictors["body"]["raw"] = mask(predictors["body"]["raw"])
        if predictors["query"]["raw"] is not None:
            predictors["query"]["raw"] = [[key, "<text>"] for key, _ in predictors["query"]["raw"]]
    return digest(encoded(predictors))


def select_candidates(candidates, previous):
    prior = {fingerprint(case["envelope"], normalized=True) for case in previous}
    selected, exclusions, seen, meanings = [], [], {}, set()
    for case in candidates:
        if case["semantic_key"] in meanings:
            raise ValueError("Intención repetida: no contar variaciones escalares como escenarios nuevos.")
        meanings.add(case["semantic_key"])
        key = fingerprint(case["envelope"], normalized=True)
        if key in prior or key in seen:
            exclusions.append({"scenario_id": case["scenario_id"], "family": case["family"],
                               "reason": "previously_exposed_input" if key in prior else "duplicate_projected_predictors",
                               "represented_by": seen.get(key), "functional_intent": case["functional_intent"]})
            continue
        seen[key] = case["scenario_id"]
        selected.append(case)
    return selected, exclusions


def validate_cases(cases):
    ids, exact, normalized, semantic = set(), set(), set(), set()
    forbidden = re.compile(r"(?:password|credential|authorization|cookie|session|csrf|snapshot|checksum|memo|token|email|phone|mobile|address|birth_date|first_name|last_name|document_number)", re.I)
    for case in cases:
        for value, seen in ((case["scenario_id"], ids), (case["semantic_key"], semantic),
                            (fingerprint(case["envelope"]), exact), (fingerprint(case["envelope"], normalized=True), normalized)):
            if value in seen:
                raise ValueError("La colección incluida contiene duplicados.")
            seen.add(value)
        parse_http_json(encoded(case["envelope"]), field_limits=FIELD_LIMITS,
                        max_request_bytes=MAX_REQUEST_BYTES, max_message_bytes=MAX_MESSAGE_BYTES)
        body = case["envelope"]["predictors"]["body"]["raw"]
        query = case["envelope"]["predictors"]["query"]["raw"]
        if body:
            component, = decode_json(body.encode())["components"]
            if set(component) != {"updates", "calls"}:
                raise ValueError("Proyección con campos de transporte no permitidos.")
            names = list(component["updates"])
        else:
            names = [key for key, _ in parse_qsl(query)] if query else []
        if any(forbidden.search(name) for name in names) or re.search(r"[\w.+-]+@[\w.-]+", body or query or ""):
            raise ValueError("La entrada incluye campos personales o credenciales fuera del alcance.")
        if case["reference"]["label"] != "benign" or case["reference"]["prediction_used"] or case["reference"]["individual_scenario_executed"]:
            raise ValueError("La referencia declarativa no corresponde a este corte sin ejecución.")
    return {
        "scenario_count": len(cases), "unique_semantic_intents": len(semantic),
        "unique_exact_predictors": len(exact), "unique_normalized_predictors": len(normalized),
        "families": dict(Counter(case["family"] for case in cases)),
        "formats": dict(Counter(case["format"] for case in cases)),
        "dependency_groups": dict(Counter(case["dependency_group"] for case in cases)),
        "transport_templates": dict(Counter(fingerprint(case["envelope"], template=True) for case in cases)),
        "shared_application_groups": 1,
        "statistical_independence": "not_established", "effective_sample_size": None,
        "model_loaded": False, "inference_executed": False,
    }


def policy():
    return {
        "population": "Banco finito intencional de predictores declarados para acciones ordinarias de seis flujos QA de Fermenta fb7e385; no tráfico ni población productiva SaaS.",
        "unit_of_analysis": "Un escenario/intención con una única proyección de predictores incluida, evaluable una vez si se autoriza posteriormente.",
        "inclusion": ["Operación ordinaria reconocida en código fijado", "Estado previo QA ficticio, tenant y permisos declarados", "Referencia benigna previa a toda predicción", "Contrato vigente y ausencia de datos prohibidos", "Proyección no duplicada ni ya evaluada en las doce fixtures históricas"],
        "exclusion": ["Credenciales, sesión, snapshots o valores personales", "Ataques o entradas orientadas a evasión", "Variantes repetitivas de IDs/textos/valores de una misma intención", "Referencia funcional ambigua sin precondiciones", "Otra versión, aplicación o módulo no seleccionado", "Predictores duplicados o ya expuestos"],
        "shared_preconditions": "Solo QA ficticio; mismo tenant para entidades; autenticación, autorización y CSRF conservados fuera de los predictores. Estado de contexto legítimo omitido de las proyecciones, nunca forjado.",
        "reference_clock": "2026-12-08; marco QA declarado, no ejecución en vivo",
        "reference_review": "Etiquetas benignas por diseño/revisión estática del autor; pendientes de validación funcional independiente del tesista. El asesor valida alineación metodológica.",
        "representation": "GET declarados y proyecciones updates/calls; las proyecciones no son mensajes Livewire completos ni equivalentes a su ejecución HTTP.",
        "limitations": ["Una aplicación/versión y selección intencional, sin muestreo poblacional", "Dependencia compartida por flujo, componente y transporte; ningún grupo equivale a observaciones IID", "No se verificó individualmente la ejecución de escenarios nuevos", "Clientes: solo consultas/controles de listado; altas con identidad personal fuera del alcance", "No cubre edición de producto sin proveedor, cuya incidencia conocida se conserva", "Los grupos y hashes detectan dependencias, no certifican independencia ni fidelidad"],
        "statistical_scope": "FAR descriptiva futura del banco finito y por estrato; sin cota binomial poblacional ni objetivo FAR<1% acreditable con este diseño.",
        "approval_and_inference": "frozen_for_review; not_authorized_to_execute_by_this_preparation",
        "changes_after_freeze": "Nueva versión y nuevas huellas, conservando esta; nunca editar para obtener predicciones favorables.",
    }


def source_blob(repository, path):
    return subprocess.run(["git", "-C", str(repository), "show", f"{SOURCE_COMMIT}:{path}"],
                          capture_output=True, check=True).stdout


def freeze(repository):
    if DESTINATION.exists():
        raise ValueError("No se sobrescribe una colección congelada.")
    previous_bytes = (HERE / "fixtures.json").read_bytes()
    previous = decode_json(previous_bytes)["cases"]
    candidates = catalogue()
    cases, exclusions = select_candidates(candidates, previous)
    sources = {}
    for case in candidates:
        reference = case["source_reference"]
        path, anchor = reference["path"], reference["anchor"]
        if path not in sources:
            sources[path] = source_blob(repository, path)
        lines = sources[path].decode().splitlines()
        reference["line"] = next((i for i, text in enumerate(lines, 1) if anchor in text), None)
        if reference["line"] is None:
            raise ValueError("No se encontró el anclaje funcional en la versión fijada: " + path + ":" + anchor)
    result = validate_cases(cases)
    collection = {"schema_version": 1, "collection_version": VERSION, "fermenta_commit": SOURCE_COMMIT,
                  "policy": policy(), "scenarios": cases}
    content = (json.dumps(collection, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()
    manifest = {"collection_version": VERSION, "collection_sha256": digest(content),
                "builder_sha256": digest(Path(__file__).read_bytes()),
                "previous_fixtures_sha256": digest(previous_bytes),
                "fermenta_commit": SOURCE_COMMIT, "source_sha256": {path: digest(blob) for path, blob in sorted(sources.items())},
                "candidate_count": len(candidates), "budget_maximum": 300,
                "exclusions": exclusions, "audit": result, "freeze_state": "frozen_for_review_before_inference"}
    DESTINATION.mkdir()
    with (DESTINATION / "collection.json").open("xb") as stream:
        stream.write(content)
    with (DESTINATION / "freeze.json").open("x") as stream:
        json.dump(manifest, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
    return manifest


def check(repository=None):
    manifest = decode_json((DESTINATION / "freeze.json").read_bytes())
    content = (DESTINATION / "collection.json").read_bytes()
    if digest(content) != manifest["collection_sha256"] or digest(Path(__file__).read_bytes()) != manifest["builder_sha256"]:
        raise ValueError("La colección o su constructor no coinciden con la congelación.")
    previous_bytes = (HERE / "fixtures.json").read_bytes()
    if digest(previous_bytes) != manifest["previous_fixtures_sha256"]:
        raise ValueError("Las fixtures históricas cambiaron.")
    collection = decode_json(content)
    result = validate_cases(collection["scenarios"])
    selected, excluded = select_candidates(catalogue(), decode_json(previous_bytes)["cases"])
    reproduced = json.loads(encoded(collection["scenarios"]))
    for case in reproduced:
        case["source_reference"].pop("line", None)
    if selected != reproduced or excluded != manifest["exclusions"]:
        raise ValueError("La selección no concuerda con el catálogo predefinido.")
    if collection["collection_version"] != VERSION or collection["fermenta_commit"] != SOURCE_COMMIT:
        raise ValueError("Versión o fuente no concuerda con el catálogo fijado.")
    if result != manifest["audit"] or collection["policy"] != policy():
        raise ValueError("Auditoría/política no coincide con la congelación.")
    if repository:
        for path, expected in manifest["source_sha256"].items():
            if digest(source_blob(repository, path)) != expected:
                raise ValueError("La evidencia de código no coincide: " + path)
    if any(name in sys.modules for name in ("src.artifacts", "src.inference", "joblib", "numpy", "sklearn")):
        raise RuntimeError("El análisis debe permanecer separado de la inferencia.")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "check"))
    parser.add_argument("--source-repository", type=Path)
    args = parser.parse_args()
    if args.action == "freeze" and not args.source_repository:
        parser.error("freeze requiere el repositorio autorizado para leer exclusivamente los blobs fijados.")
    manifest = freeze(args.source_repository) if args.action == "freeze" else check(args.source_repository)
    print(json.dumps({"collection_version": manifest["collection_version"], "collection_sha256": manifest["collection_sha256"],
                      "candidates": manifest["candidate_count"], "excluded": len(manifest["exclusions"]),
                      "audit": manifest["audit"]}, ensure_ascii=False))

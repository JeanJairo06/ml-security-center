from __future__ import annotations

import hashlib
import hmac
import json
import math
import os
import re
import secrets
import sqlite3
import sys
import time
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, parse_qsl, urlsplit
from urllib.request import Request, urlopen

import redis


CONTRACT_VERSION = "oe4.http.v1"
FIELD_LIMITS = {"method": 7, "path": 5131, "query": 2120, "body": 11033}
MAX_REQUEST_BYTES = 11077
MAX_MESSAGE_BYTES = MAX_REQUEST_BYTES * 6 + 4096
MAX_QUEUE_ITEMS = int(os.getenv("OE6_QUEUE_CAPACITY", "128"))
QUEUE_KEY = "oe6:observations"
DATABASE_PATH = os.getenv("OE6_DATABASE", "/var/lib/oe6-observation/observations.sqlite")
REDIS_URL = os.getenv("OE6_REDIS_URL", "redis://:missing@observation-redis:6379/0")
INFERENCE_URL = os.getenv("OE6_INFERENCE_URL", "http://inference:8000/api/v1/classify")
ADMIN_API_TOKEN = os.getenv("OE6_ADMIN_API_TOKEN", "")
FERMENTA_QA_INTEGRATION_ID = os.getenv("OE6_FERMENTA_QA_INTEGRATION_ID", "")
ADMIN_ACTOR = "local-admin"
ALLOWED_PATHS = frozenset({"/", "/products"})
FERMENTA_QA_STATIC_PATHS = frozenset({
    "/products/bakery",
    "/products/purchase-sales",
    "/products/raw-materials",
})
FERMENTA_QA_GET_PATHS = frozenset({
    *ALLOWED_PATHS,
    *FERMENTA_QA_STATIC_PATHS,
    "/clients",
    "/orders",
    "/orders/create",
    "/orders/packaging",
    "/orders/accounts-receivable",
    "/orders/recurring",
    "/sales-point",
    "/sales/history",
    "/sales/accounts-receivable",
    "/production/stock-movements",
})
FERMENTA_QA_EXCLUSION_REASONS = frozenset({
    "unsupported_route_or_method", "unsupported_method", "unsupported_path", "malformed_query", "duplicate_or_empty_query_key",
    "query_key_excluded", "query_value_excluded", "query_over_limit", "body_not_captured",
    "query_not_allowed", "livewire_content_type_not_json", "livewire_payload_invalid",
    "unsupported_livewire_component", "no_allowlisted_business_fields", "projection_invalid",
    "representation_over_limit", "invalid_observation_envelope", "collector_payload_over_limit",
})
REPRESENTATION_SCOPES = frozenset({"complete", "partial", "non_classifiable", "unknown"})
LIVEWIRE_COMPONENT_FIELDS = {
    "products.product-form": frozenset({
        "type", "state.name", "state.category_id", "state.minimum_stock", "state.unit_of_measure_id",
        "state.purchase_unit_of_measure_id", "state.conversion_factor", "state.measure", "state.supplier_id",
        "state.purchase_price", "state.sale_price", "state.daily_product", "state.duration_hours",
        "state.prices.*.price_type_id", "state.prices.*.price",
    }),
    "products.stock-adjustment-form": frozenset({"productId", "mode", "quantity", "countedStock", "adjustmentMode", "confirmDecrease"}),
    "products.purchase-sales.index": frozenset({"state", "category", "supplier", "limit", "page", "sortField", "sortDirection"}),
    "products.raw-materials.index": frozenset({"state", "category", "supplier", "limit", "page", "sortField", "sortDirection"}),
    "products.bakery.index": frozenset({"state", "category", "dailyProduct", "selectedPriceType", "limit", "page", "sortField", "sortDirection"}),
    "clients.client-form": frozenset({"state.document_type_id"}),
    "clients.index": frozenset({"documentType", "state", "limit", "page", "sortField", "sortDirection"}),
    "sales.cancel-sale-modal": frozenset({"saleId", "refundPaymentMethodId"}),
    "orders.order-form": frozenset({
        "entryContext", "orderType", "step", "state.pickup_date", "state.pickup_time", "state.production_date",
        "state.delivery_type", "state.discount", "state.taxes", "price_type_id", "items.*.bakery_product_id",
        "items.*.quantity", "items.*.unit_price", "recurrence.start_date", "recurrence.end_date",
        "recurrence.weekdays.*", "recurrence.production_offset_days",
    }),
    "orders.index": frozenset({"status", "limit", "page", "sortField", "sortDirection", "dateFrom", "dateTo"}),
    "sales.sales-point": frozenset({
        "cart.*.product_id", "cart.*.quantity", "cart.*.unit_price", "cart.*.discount", "discount",
        "paymentMethodId", "receiptTypeId", "receivedAmount", "isCreditSale", "initialPaymentAmount",
    }),
    "sales.accounts-receivable": frozenset({
        "situation", "debtAge", "minimumBalance", "maximumBalance", "limit", "page", "sortField", "sortDirection",
    }),
    "production.stock-movements-list": frozenset({
        "movementType", "productId", "dateFrom", "dateTo", "limit", "page", "sortField", "sortDirection",
    }),
}
LIVEWIRE_COMPONENT_CALLS = {
    "products.product-form": frozenset({"save"}),
    "products.stock-adjustment-form": frozenset({"save"}),
    "products.purchase-sales.index": frozenset({"sortBy", "resetFilters", "toggleStatus"}),
    "products.raw-materials.index": frozenset({"sortBy", "resetFilters", "toggleStatus"}),
    "products.bakery.index": frozenset({"sortBy", "resetFilters", "toggleStatus"}),
    "clients.client-form": frozenset({"save"}),
    "clients.index": frozenset({"sortBy", "resetFilters", "toggleStatus"}),
    "orders.order-form": frozenset({"save", "cancel", "nextStep", "previousStep", "goToStep", "confirmCancel"}),
    "orders.index": frozenset({"sortBy", "resetFilters"}),
    "sales.sales-point": frozenset({
        "addProduct", "incrementQuantity", "decrementQuantity", "removeItem", "updateItemQuantity",
        "updateItemDiscount", "clearCart", "confirmSale",
    }),
    "sales.cancel-sale-modal": frozenset({"confirmCancel"}),
    "sales.accounts-receivable": frozenset({"sortBy", "resetFilters"}),
    "production.stock-movements-list": frozenset({"sortBy"}),
}
LIVEWIRE_COMPONENT_OPERATIONS = {
    "products.product-form": frozenset({"create", "update"}),
    "products.stock-adjustment-form": frozenset({"opening-stock", "stock-adjustment"}),
    "clients.client-form": frozenset({"save-client"}),
    "sales.cancel-sale-modal": frozenset({"cancel-sale"}),
    "orders.order-form": frozenset({"create-order", "update-order", "cancel-order"}),
}
LIVEWIRE_CALL_PARAM_TYPES = {
    "products.purchase-sales.index": {"sortBy": ["product_sort"], "toggleStatus": ["integer", "product_type"]},
    "products.raw-materials.index": {"sortBy": ["product_sort"], "toggleStatus": ["integer", "product_type"]},
    "products.bakery.index": {"sortBy": ["bakery_sort"], "toggleStatus": ["integer", "product_type"]},
    "clients.index": {"sortBy": ["client_sort"], "toggleStatus": ["integer"]},
    "orders.order-form": {"goToStep": ["step"]},
    "orders.index": {"sortBy": ["order_sort"]},
    "sales.sales-point": {
        "addProduct": ["integer"], "incrementQuantity": ["integer"], "decrementQuantity": ["integer"],
        "removeItem": ["integer"], "updateItemQuantity": ["integer", "decimal"],
        "updateItemDiscount": ["integer", "decimal"], "confirmSale": ["decimal", "boolean", "decimal"],
    },
    "sales.accounts-receivable": {"sortBy": ["receivable_sort"]},
    "production.stock-movements-list": {"sortBy": ["stock_sort"]},
}
STATIC_QUERY_FIELDS = {
    "/": {"page"}, "/products": {"page", "category", "sort"},
    "/products/bakery": {"page", "limit", "state", "category", "dailyProduct", "selectedPriceType", "sortField", "sortDirection"},
    "/products/purchase-sales": {"page", "limit", "state", "category", "supplier", "sortField", "sortDirection"},
    "/products/raw-materials": {"page", "limit", "state", "category", "supplier", "sortField", "sortDirection"},
    "/clients": {"page", "limit", "state", "documentType", "sortField", "sortDirection", "search"},
    "/orders": {"page", "limit", "status", "sortField", "sortDirection", "dateFrom", "dateTo", "search"},
    "/orders/create": set(), "/orders/packaging": set(),
    "/orders/accounts-receivable": {"page", "limit", "situation", "debtAge", "minimumBalance", "maximumBalance", "sortField", "sortDirection", "search"},
    "/orders/recurring": {"page", "limit", "status", "sortField", "sortDirection", "search"},
    "/sales-point": set(), "/sales/history": {"page", "limit", "sortField", "sortDirection", "search"},
    "/sales/accounts-receivable": {"page", "limit", "situation", "debtAge", "minimumBalance", "maximumBalance", "sortField", "sortDirection", "search"},
    "/production/stock-movements": {"page", "limit", "movementType", "productId", "dateFrom", "dateTo", "sortField", "sortDirection"},
}
ALLOWED_QUERY_KEYS = {"page", "category", "sort"}
SAFE_QUERY_VALUES = {
    "page": re.compile(r"[1-9][0-9]{0,3}"),
    "category": re.compile(r"(?:demo|fictional)"),
    "sort": re.compile(r"(?:name|newest|price_asc|price_desc)"),
}
SECRET_KEY = re.compile(r"(?:pass(?:word)?|token|secret|auth(?:orization)?|cookie|session|email|phone|mobile|user(?:name)?|credential|api[_-]?key)", re.I)
SECRET_VALUE = re.compile(r"(?:bearer\s+\S+|eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,})", re.I)
DETAIL_PERIODS_SECONDS = {"24h": 86_400, "7d": 604_800, "30d": 2_592_000, "90d": 7_776_000, "all": None}
DETAIL_PAGE_SIZE = 50
RESULT_STATUSES = ("queued", "processing", "succeeded", "inference_failed", "invalid_response", "discarded", "excluded")
PREDICTION_LABELS = ("benign", "sqli", "xss")
ERROR_CODES = ("queue_full", "queue_unavailable", "inference_unavailable", "inference_rejected", "invalid_inference_response")
LATENCY_FIELDS = ("inference_ms", "queue_ms", "processing_ms", "worker_ms", "observation_ms")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


@contextmanager
def open_database() -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(DATABASE_PATH, timeout=0.5)
    try:
        os.chmod(DATABASE_PATH, 0o600)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA busy_timeout = 500")
        yield connection
        connection.commit()
    except BaseException:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database() -> None:
    directory = os.path.dirname(DATABASE_PATH)
    os.makedirs(directory, mode=0o700, exist_ok=True)
    os.chmod(directory, 0o700)
    with open_database() as connection:
        connection.execute("PRAGMA journal_mode = WAL")
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS observation_results (
                event_id TEXT PRIMARY KEY,
                integration_id TEXT NOT NULL,
                occurred_at TEXT NOT NULL,
                completed_at TEXT,
                status TEXT NOT NULL CHECK (status IN (
                    'queued', 'processing', 'succeeded', 'inference_failed',
                    'invalid_response', 'discarded'
                )),
                representation_scope TEXT NOT NULL DEFAULT 'unknown' CHECK (representation_scope IN (
                    'complete', 'partial', 'non_classifiable', 'unknown'
                )),
                prediction TEXT CHECK (prediction IS NULL OR prediction IN ('benign', 'sqli', 'xss')),
                candidate_id TEXT,
                bundle_version TEXT,
                model_id TEXT,
                contract_version TEXT,
                inference_ms REAL,
                processing_ms REAL,
                queue_ms REAL,
                worker_ms REAL,
                observation_ms REAL,
                error_code TEXT CHECK (error_code IS NULL OR error_code IN (
                    'queue_full', 'queue_unavailable', 'inference_unavailable',
                    'inference_rejected', 'invalid_inference_response'
                ))
            );
            CREATE INDEX IF NOT EXISTS observation_results_occurred_at
                ON observation_results (occurred_at, event_id);
            CREATE TABLE IF NOT EXISTS observation_counters (
                name TEXT PRIMARY KEY,
                count INTEGER NOT NULL DEFAULT 0 CHECK (count >= 0)
            );
            CREATE TABLE IF NOT EXISTS observation_exclusions (
                event_id TEXT PRIMARY KEY,
                integration_id TEXT NOT NULL,
                occurred_at TEXT NOT NULL,
                reason_code TEXT NOT NULL,
                representation_scope TEXT NOT NULL CHECK (representation_scope = 'non_classifiable')
            );
            CREATE INDEX IF NOT EXISTS observation_exclusions_integration_time
                ON observation_exclusions (integration_id, occurred_at, event_id);
            CREATE TABLE IF NOT EXISTS integration_applications (
                integration_id TEXT PRIMARY KEY,
                display_name TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('active', 'inactive', 'revoked')),
                key_sha256 TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS application_audit (
                audit_id TEXT PRIMARY KEY,
                integration_id TEXT NOT NULL,
                actor_id TEXT NOT NULL,
                action TEXT NOT NULL CHECK (action IN ('registered', 'status_changed')),
                occurred_at TEXT NOT NULL,
                previous_status TEXT,
                new_status TEXT NOT NULL CHECK (new_status IN ('active', 'inactive', 'revoked'))
            );
            """
        )
        columns = {row["name"] for row in connection.execute("PRAGMA table_info(observation_results)")}
        if "representation_scope" not in columns:
            connection.execute(
                "ALTER TABLE observation_results ADD COLUMN representation_scope "
                "TEXT NOT NULL DEFAULT 'unknown'"
            )
        legacy_ids = connection.execute(
            "SELECT DISTINCT integration_id FROM observation_results WHERE integration_id IS NOT NULL"
        ).fetchall()
        for row in legacy_ids:
            now = utc_now()
            connection.execute(
                "INSERT OR IGNORE INTO integration_applications "
                "(integration_id, display_name, status, key_sha256, created_at, updated_at) "
                "VALUES (?, ?, 'inactive', ?, ?, ?)",
                (row["integration_id"], row["integration_id"], "0" * 64, now, now),
            )


def increment_counter(name: str) -> None:
    with open_database() as connection:
        connection.execute(
            "INSERT INTO observation_counters(name, count) VALUES (?, 1) "
            "ON CONFLICT(name) DO UPDATE SET count = count + 1",
            (name,),
        )


def list_applications() -> dict[str, object]:
    with open_database() as connection:
        rows = connection.execute(
            "SELECT a.integration_id, a.display_name, a.status, a.created_at, a.updated_at, "
            "COUNT(o.event_id) + (SELECT COUNT(*) FROM observation_exclusions x WHERE x.integration_id = a.integration_id) AS observations, "
            "SUM(CASE WHEN o.status = 'succeeded' AND o.prediction IS NOT NULL THEN 1 ELSE 0 END) AS classifications, "
            "SUM(CASE WHEN o.status IN ('inference_failed', 'invalid_response', 'discarded') THEN 1 ELSE 0 END) AS errors, "
            "SUM(CASE WHEN o.status IN ('queued', 'processing') THEN 1 ELSE 0 END) AS pending, "
            "(SELECT COUNT(*) FROM observation_exclusions x WHERE x.integration_id = a.integration_id) AS excluded, "
            "MAX(COALESCE(o.completed_at, o.occurred_at)) AS last_result_at, "
            "(SELECT MAX(x.occurred_at) FROM observation_exclusions x WHERE x.integration_id = a.integration_id) AS last_excluded_at "
            "FROM integration_applications a LEFT JOIN observation_results o "
            "ON o.integration_id = a.integration_id GROUP BY a.integration_id ORDER BY a.created_at, a.integration_id"
        ).fetchall()
        audit = connection.execute(
            "SELECT integration_id, actor_id, action, occurred_at, previous_status, new_status "
            "FROM application_audit ORDER BY occurred_at DESC, audit_id DESC LIMIT 100"
        ).fetchall()
    return {
            "applications": [
            {
                "integration_id": row["integration_id"],
                "display_name": row["display_name"],
                "status": row["status"],
                "availability": "habilitada" if row["status"] == "active" else "no habilitada",
                "observations": row["observations"],
                "classifications": row["classifications"] or 0,
                "errors": row["errors"] or 0,
                "pending": row["pending"] or 0,
                "excluded": row["excluded"] or 0,
                "last_observation_at": max(
                    (value for value in (row["last_result_at"], row["last_excluded_at"]) if value is not None),
                    default=None,
                ),
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
            }
            for row in rows
        ],
        "audit": [dict(row) for row in audit],
    }


def application_observation_detail(integration_id: str, period: str, page: int) -> dict[str, object] | None:
    """Return minimized aggregates and one page of records for one authorized application."""
    if period not in DETAIL_PERIODS_SECONDS or isinstance(page, bool) or not isinstance(page, int) or not 1 <= page <= 100_000:
        raise ValueError("Invalid observation detail filter")
    seconds = DETAIL_PERIODS_SECONDS[period]
    cutoff = (datetime.now(timezone.utc) - timedelta(seconds=seconds)).isoformat(timespec="microseconds") if seconds else None
    where = "integration_id = ?" + (" AND occurred_at >= ?" if cutoff else "")
    parameters: tuple[object, ...] = (integration_id, cutoff) if cutoff else (integration_id,)
    offset = (page - 1) * DETAIL_PAGE_SIZE

    with open_database() as connection:
        application = connection.execute(
            "SELECT integration_id, display_name, status, created_at, updated_at "
            "FROM integration_applications WHERE integration_id = ?", (integration_id,),
        ).fetchone()
        if application is None:
            return None

        result_total = int(connection.execute(f"SELECT COUNT(*) FROM observation_results WHERE {where}", parameters).fetchone()[0])
        exclusion_where = "integration_id = ?" + (" AND occurred_at >= ?" if cutoff else "")
        exclusion_parameters: tuple[object, ...] = (integration_id, cutoff) if cutoff else (integration_id,)
        exclusion_total = int(connection.execute(
            f"SELECT COUNT(*) FROM observation_exclusions WHERE {exclusion_where}", exclusion_parameters,
        ).fetchone()[0])
        total = result_total + exclusion_total
        statuses = {row["status"]: int(row["count"]) for row in connection.execute(
            f"SELECT status, COUNT(*) AS count FROM observation_results WHERE {where} GROUP BY status", parameters,
        )}
        statuses["excluded"] = exclusion_total
        predictions = {row["prediction"]: int(row["count"]) for row in connection.execute(
            f"SELECT prediction, COUNT(*) AS count FROM observation_results "
            f"WHERE {where} AND status = 'succeeded' AND prediction IS NOT NULL GROUP BY prediction", parameters,
        )}
        error_codes = {row["error_code"]: int(row["count"]) for row in connection.execute(
            f"SELECT error_code, COUNT(*) AS count FROM observation_results "
            f"WHERE {where} AND error_code IS NOT NULL GROUP BY error_code", parameters,
        )}
        exclusion_reasons = {row["reason_code"]: int(row["count"]) for row in connection.execute(
            f"SELECT reason_code, COUNT(*) AS count FROM observation_exclusions WHERE {exclusion_where} GROUP BY reason_code",
            exclusion_parameters,
        )}
        representation_scopes = {scope: 0 for scope in REPRESENTATION_SCOPES}
        for row in connection.execute(
            f"SELECT representation_scope, COUNT(*) AS count FROM observation_results WHERE {where} GROUP BY representation_scope",
            parameters,
        ):
            representation_scopes[row["representation_scope"]] = int(row["count"])
        for row in connection.execute(
            f"SELECT representation_scope, COUNT(*) AS count FROM observation_exclusions WHERE {exclusion_where} GROUP BY representation_scope",
            exclusion_parameters,
        ):
            representation_scopes[row["representation_scope"]] = representation_scopes.get(row["representation_scope"], 0) + int(row["count"])
        latency = {}
        for field in LATENCY_FIELDS:
            aggregate = connection.execute(
                f"SELECT COUNT({field}) AS samples, AVG({field}) AS mean, "
                f"MIN({field}) AS min, MAX({field}) AS max "
                f"FROM observation_results WHERE {where}", parameters,
            ).fetchone()
            latency[field] = {
                "samples": int(aggregate["samples"]),
                "mean_ms": round(float(aggregate["mean"]), 4) if aggregate["mean"] is not None else None,
                "min_ms": round(float(aggregate["min"]), 4) if aggregate["min"] is not None else None,
                "max_ms": round(float(aggregate["max"]), 4) if aggregate["max"] is not None else None,
            }
        history_rows = connection.execute(
            "SELECT occurred_at, completed_at, status, prediction, candidate_id, model_id, "
            "bundle_version, contract_version, inference_ms, queue_ms, processing_ms, worker_ms, "
            "observation_ms, error_code, representation_scope FROM ("
            "SELECT event_id, occurred_at, completed_at, status, prediction, candidate_id, model_id, "
            "bundle_version, contract_version, inference_ms, queue_ms, processing_ms, worker_ms, "
            "observation_ms, error_code, representation_scope FROM observation_results "
            "WHERE integration_id = ?" + (" AND occurred_at >= ?" if cutoff else "") + " UNION ALL "
            "SELECT event_id, occurred_at, occurred_at AS completed_at, 'excluded' AS status, NULL AS prediction, "
            "NULL AS candidate_id, NULL AS model_id, NULL AS bundle_version, ? AS contract_version, "
            "NULL AS inference_ms, NULL AS queue_ms, NULL AS processing_ms, NULL AS worker_ms, "
            "NULL AS observation_ms, reason_code AS error_code, representation_scope "
            "FROM observation_exclusions WHERE integration_id = ?" + (" AND occurred_at >= ?" if cutoff else "") + ") "
            "ORDER BY occurred_at DESC, event_id DESC LIMIT ? OFFSET ?",
            (*parameters, CONTRACT_VERSION, *exclusion_parameters, DETAIL_PAGE_SIZE, offset),
        ).fetchall()

    counts = {status: statuses.get(status, 0) for status in RESULT_STATUSES}
    classified = sum(predictions.get(label, 0) for label in PREDICTION_LABELS)
    errors = counts["inference_failed"] + counts["invalid_response"] + counts["discarded"]
    return {
        "application": dict(application),
        "period": period,
        "summary": {
            "observations": total,
            "classifications": classified,
            "errors": errors,
            "excluded": counts["excluded"],
            "pending": counts["queued"] + counts["processing"],
            "states": counts,
            "predictions": {label: predictions.get(label, 0) for label in PREDICTION_LABELS},
            "error_codes": {code: error_codes.get(code, 0) for code in ERROR_CODES},
            "exclusion_reasons": exclusion_reasons,
            "representation_scopes": representation_scopes,
            "latency_ms": latency,
        },
        "history": [dict(row) for row in history_rows],
        "pagination": {
            "page": page,
            "per_page": DETAIL_PAGE_SIZE,
            "total": total,
            "has_previous": page > 1,
            "has_next": offset + len(history_rows) < total,
        },
    }


def persist_queued(event_id: str, integration_id: str, representation_scope: str = "unknown") -> None:
    if representation_scope not in REPRESENTATION_SCOPES - {"non_classifiable"}:
        raise ValueError("Invalid representation scope for a queued observation")
    with open_database() as connection:
        connection.execute(
            "INSERT INTO observation_results "
            "(event_id, integration_id, occurred_at, status, contract_version, representation_scope) "
            "VALUES (?, ?, ?, 'queued', ?, ?)",
            (event_id, integration_id, utc_now(), CONTRACT_VERSION, representation_scope),
        )


def persist_exclusion(integration_id: str, reason_code: str) -> None:
    if reason_code not in FERMENTA_QA_EXCLUSION_REASONS:
        reason_code = "invalid_observation_envelope"
    event_id = str(uuid.uuid4())
    with open_database() as connection:
        connection.execute(
            "INSERT INTO observation_exclusions "
            "(event_id, integration_id, occurred_at, reason_code, representation_scope) "
            "VALUES (?, ?, ?, ?, 'non_classifiable')",
            (event_id, integration_id, utc_now(), reason_code),
        )
        connection.execute(
            "INSERT INTO observation_counters(name, count) VALUES (?, 1) "
            "ON CONFLICT(name) DO UPDATE SET count = count + 1",
            (f"excluded_{reason_code}",),
        )


def update_result(event_id: str, *, counter: str | None = None,
                  expected_status: str | None = None, **values: object) -> bool:
    allowed = {
        "completed_at", "status", "prediction", "candidate_id", "bundle_version",
        "model_id", "contract_version", "inference_ms", "processing_ms",
        "queue_ms", "worker_ms", "observation_ms", "error_code",
    }
    if not values or set(values) - allowed:
        raise ValueError("Invalid observation result fields")
    fields = ", ".join(f"{field} = ?" for field in values)
    with open_database() as connection:
        cursor = connection.execute(
            f"UPDATE observation_results SET {fields} WHERE event_id = ?"
            + (" AND status = ?" if expected_status else ""),
            (*values.values(), event_id, *((expected_status,) if expected_status else ())),
        )
        if cursor.rowcount and counter:
            connection.execute(
                "INSERT INTO observation_counters(name, count) VALUES (?, 1) "
                "ON CONFLICT(name) DO UPDATE SET count = count + 1", (counter,),
            )
        return bool(cursor.rowcount)


def recover_interrupted_results() -> int:
    with open_database() as connection:
        cursor = connection.execute(
            "UPDATE observation_results SET status = 'inference_failed', "
            "completed_at = ?, error_code = 'inference_unavailable' "
            "WHERE status = 'processing'",
            (utc_now(),),
        )
        recovered = cursor.rowcount
        if recovered:
            connection.execute(
                "INSERT INTO observation_counters(name, count) VALUES ('discarded_worker_interruption', ?) "
                "ON CONFLICT(name) DO UPDATE SET count = count + excluded.count",
                (recovered,),
            )
        return recovered


ENQUEUE_SCRIPT = """
local count = redis.call('LLEN', KEYS[1])
if count >= tonumber(ARGV[1]) then return 0 end
redis.call('RPUSH', KEYS[1], ARGV[2])
return 1
"""


class ObservationQueue:
    def __init__(self, client: object):
        self.client = client
        self.enqueue_script = client.register_script(ENQUEUE_SCRIPT)

    def enqueue(self, payload: str) -> bool:
        return bool(self.enqueue_script(keys=[QUEUE_KEY], args=[MAX_QUEUE_ITEMS, payload]))

    def dequeue(self, timeout: int = 2) -> str | None:
        item = self.client.blpop(QUEUE_KEY, timeout=timeout)
        return item[1] if item else None


def inspect_observation(
    method: str,
    uri: str,
    content_length: str,
    transfer_encoding: str,
    upgrade: str = "",
    integration_id: str = "",
) -> tuple[str, dict[str, dict[str, str | None]] | None]:
    if content_length not in ("", "0") or transfer_encoding:
        return "body_not_captured", None
    if upgrade:
        return "websocket_excluded", None
    if method not in {"GET", "HEAD"}:
        return "method_excluded", None
    try:
        parsed = urlsplit(uri)
        path, query = parsed.path, parsed.query
        pairs = parse_qsl(query, keep_blank_values=True, strict_parsing=True) if query else []
    except ValueError:
        return "malformed_uri", None
    if path in FERMENTA_QA_STATIC_PATHS and (
        not FERMENTA_QA_INTEGRATION_ID or integration_id != FERMENTA_QA_INTEGRATION_ID
    ):
        return "path_excluded", None
    if path not in ALLOWED_PATHS and path not in FERMENTA_QA_STATIC_PATHS:
        return "path_excluded", None
    if len(path.encode("utf-8")) > FIELD_LIMITS["path"]:
        return "path_over_limit", None
    if len(query.encode("utf-8")) > FIELD_LIMITS["query"]:
        return "query_over_limit", None
    if any(SECRET_KEY.search(key) or SECRET_VALUE.search(value) for key, value in pairs):
        return "sensitive_query", None
    if path in FERMENTA_QA_STATIC_PATHS and pairs:
        return "qa_static_query_excluded", None
    if any(key not in ALLOWED_QUERY_KEYS for key, _ in pairs):
        return "query_key_excluded", None
    keys = [key for key, _ in pairs]
    if len(keys) != len(set(keys)):
        return "duplicate_query_key", None
    if any(not SAFE_QUERY_VALUES[key].fullmatch(value) for key, value in pairs):
        return "query_value_excluded", None
    method_bytes = len(method.encode("utf-8"))
    request_bytes = method_bytes + len(path.encode("utf-8")) + len(query.encode("utf-8"))
    if method_bytes > FIELD_LIMITS["method"] or request_bytes > MAX_REQUEST_BYTES:
        return "request_over_limit", None

    predictors = {
        "method": {"state": "present", "raw": method},
        "path": {"state": "present", "raw": path},
        "query": {"state": "present", "raw": query} if query else {"state": "absent", "raw": None},
        "body": {"state": "not_captured", "raw": None},
    }
    envelope = {"contract_version": CONTRACT_VERSION, "predictors": predictors}
    if len(json.dumps(envelope, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) > MAX_MESSAGE_BYTES:
        return "message_over_limit", None
    return "eligible", predictors


def safe_qa_query_value(path: str, key: str, value: str) -> bool:
    if SECRET_KEY.search(key) or SECRET_VALUE.search(value):
        return False
    if key in {"page", "limit", "category", "supplier", "selectedPriceType", "documentType", "productId"}:
        return re.fullmatch(r"[1-9][0-9]{0,7}", value) is not None or (key == "category" and value in {"demo", "fictional"})
    if key in {"minimumBalance", "maximumBalance"}:
        return re.fullmatch(r"(?:0|[1-9][0-9]{0,7})(?:\.[0-9]{1,2})?", value) is not None
    if key in {"dateFrom", "dateTo"}:
        return re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value) is not None
    if key == "dailyProduct":
        return value in {"0", "1"}
    if key == "state":
        return value in {"activos", "inactivos", "todos", "all"}
    if key == "status":
        return value in {"all", "pending", "approved", "in_production", "ready", "delivered", "cancelled"}
    if key == "sortDirection":
        return value in {"asc", "desc"}
    if key == "sort":
        return value in {"name", "newest", "price_asc", "price_desc"}
    if key == "sortField":
        return value in {
            "name", "purchase_price", "sale_price", "stock", "display_name", "email", "order_number",
            "ordered_at", "total_amount", "pickup_date", "client", "pending_sales_count", "total_paid",
            "pending_balance", "created_at", "product_name", "movement_type", "quantity",
        }
    if key == "situation":
        return value in {"", "sin_abonos", "con_abonos"}
    if key == "debtAge":
        return value in {"", "7", "15", "30"}
    if key == "movementType":
        return value in {"", "in", "out", "adjustment", "opening_balance"}
    if key == "search":
        return value == ""
    return False


def livewire_field_allowed(component: str, field: str) -> bool:
    allowed = LIVEWIRE_COMPONENT_FIELDS.get(component, frozenset())
    for pattern in allowed:
        regex = "^" + re.escape(pattern).replace(r"\*", r"[0-9]+") + "$"
        if re.fullmatch(regex, field):
            return True
    return False


def safe_projected_value(value: object) -> bool:
    if not isinstance(value, (str, int, float, bool)) or isinstance(value, float) and not math.isfinite(value):
        return False
    string = str(value)
    if len(string.encode("utf-8")) > 96 or SECRET_VALUE.search(string):
        return False
    if isinstance(value, str) and re.search(r"(?:\+?\d[\d .()\-]{7,}\d)", value):
        return False
    return True


def validate_qa_body_projection(raw: str) -> bool:
    if len(raw.encode("utf-8")) > FIELD_LIMITS["body"] or SECRET_VALUE.search(raw):
        return False
    try:
        projection = json.loads(raw)
    except (json.JSONDecodeError, RecursionError):
        return False
    if not isinstance(projection, dict) or set(projection) != {"components"}:
        return False
    components = projection["components"]
    if not isinstance(components, list) or not 1 <= len(components) <= 5:
        return False
    for component in components:
        if not isinstance(component, dict) or set(component) != {"component", "operation", "updates", "calls"}:
            return False
        name = component["component"]
        operation = component["operation"]
        updates = component["updates"]
        calls = component["calls"]
        if not isinstance(name, str) or name not in LIVEWIRE_COMPONENT_FIELDS or not isinstance(operation, str):
            return False
        allowed_operations = LIVEWIRE_COMPONENT_OPERATIONS.get(name, LIVEWIRE_COMPONENT_CALLS[name] | {"update-fields"})
        if operation not in allowed_operations:
            return False
        if not isinstance(updates, dict) or not isinstance(calls, list) or len(calls) > 10:
            return False
        if any(not isinstance(field, str) or not livewire_field_allowed(name, field) or not safe_projected_value(value) for field, value in updates.items()):
            return False
        for call in calls:
            if not isinstance(call, dict) or set(call) != {"method", "params"} or not isinstance(call["method"], str):
                return False
            method = call["method"]
            params = call["params"]
            if method not in LIVEWIRE_COMPONENT_CALLS[name] or not isinstance(params, list) or len(params) > 3:
                return False
            expected_types = LIVEWIRE_CALL_PARAM_TYPES.get(name, {}).get(method, [])
            if len(params) != len(expected_types):
                return False
            if any(not safe_qa_call_param(value, expected_types[index]) for index, value in enumerate(params)):
                return False
    return True


def safe_qa_call_param(value: object, kind: str) -> bool:
    if kind == "integer":
        return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= 99_999_999
    if kind == "decimal":
        return safe_projected_value(value) and re.fullmatch(r"-?(?:0|[1-9][0-9]{0,7})(?:\.[0-9]{1,4})?", str(value)) is not None
    if kind == "boolean":
        return isinstance(value, bool)
    if kind == "step":
        return isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= 4
    if kind == "product_type":
        return value in {"purchase_sale", "bakery", "raw_material"}
    if kind == "product_sort":
        return value in {"name", "purchase_price", "sale_price", "stock"}
    if kind == "bakery_sort":
        return value in {"name", "stock"}
    if kind == "client_sort":
        return value in {"display_name", "email"}
    if kind == "order_sort":
        return value in {"order_number", "ordered_at", "total_amount", "pickup_date"}
    if kind == "receivable_sort":
        return value in {"client", "pending_sales_count", "total_amount", "total_paid", "pending_balance"}
    if kind == "stock_sort":
        return value in {"created_at", "product_name", "movement_type", "quantity"}
    return False


def validate_fermenta_qa_event(payload: object, integration_id: str) -> tuple[str, dict[str, dict[str, str | None]] | None, str]:
    if integration_id != FERMENTA_QA_INTEGRATION_ID or not isinstance(payload, dict):
        return "invalid_observation_envelope", None, "non_classifiable"

    kind = payload.get("kind")
    scope = payload.get("representation_scope")
    if kind == "exclude":
        if set(payload) != {"kind", "representation_scope", "reason"} or scope != "non_classifiable":
            return "invalid_observation_envelope", None, "non_classifiable"
        reason = payload.get("reason")
        if not isinstance(reason, str) or reason not in FERMENTA_QA_EXCLUSION_REASONS:
            return "invalid_observation_envelope", None, "non_classifiable"
        return reason, None, "non_classifiable"

    if kind != "classify" or set(payload) != {"kind", "contract_version", "representation_scope", "predictors"}:
        return "invalid_observation_envelope", None, "non_classifiable"
    if payload.get("contract_version") != CONTRACT_VERSION or not isinstance(scope, str) or scope not in {"complete", "partial"}:
        return "invalid_observation_envelope", None, "non_classifiable"

    predictors = payload.get("predictors")
    if not isinstance(predictors, dict) or set(predictors) != {"method", "path", "query", "body"}:
        return "invalid_observation_envelope", None, "non_classifiable"
    for field in predictors.values():
        if not isinstance(field, dict) or set(field) != {"state", "raw"}:
            return "invalid_observation_envelope", None, "non_classifiable"
        state, raw = field["state"], field["raw"]
        if state not in {"present", "empty", "absent", "not_captured", "redacted"}:
            return "invalid_observation_envelope", None, "non_classifiable"
        if state in {"present", "empty"} and not isinstance(raw, str):
            return "invalid_observation_envelope", None, "non_classifiable"
        if state in {"absent", "not_captured", "redacted"} and raw is not None:
            return "invalid_observation_envelope", None, "non_classifiable"

    method = predictors["method"]["raw"]
    path = predictors["path"]["raw"]
    query = predictors["query"]
    body = predictors["body"]
    if predictors["method"]["state"] != "present" or predictors["path"]["state"] != "present":
        return "invalid_observation_envelope", None, "non_classifiable"
    if method in {"GET", "HEAD"} and path in FERMENTA_QA_GET_PATHS:
        if body["state"] != "absent" or scope != "complete":
            return "invalid_observation_envelope", None, "non_classifiable"
        raw_query = query["raw"] if query["state"] == "present" else ""
        if query["state"] not in {"present", "absent"} or not isinstance(raw_query, str):
            return "invalid_observation_envelope", None, "non_classifiable"
        if len(raw_query.encode("utf-8")) > FIELD_LIMITS["query"]:
            return "query_over_limit", None, "non_classifiable"
        try:
            pairs = parse_qsl(raw_query, keep_blank_values=True, strict_parsing=True) if raw_query else []
        except ValueError:
            return "malformed_query", None, "non_classifiable"
        keys = [key for key, _ in pairs]
        if len(keys) != len(set(keys)) or any(key not in STATIC_QUERY_FIELDS.get(path, set()) for key in keys):
            return "query_key_excluded", None, "non_classifiable"
        if any(not safe_qa_query_value(path, key, value) for key, value in pairs):
            return "query_value_excluded", None, "non_classifiable"
    elif method == "POST" and path == "/livewire/update":
        if query["state"] != "absent" or scope != "partial" or body["state"] != "present" or not isinstance(body["raw"], str):
            return "invalid_observation_envelope", None, "non_classifiable"
        if not validate_qa_body_projection(body["raw"]):
            return "invalid_observation_envelope", None, "non_classifiable"
    else:
        return "unsupported_route_or_method", None, "non_classifiable"

    if any(len((field["raw"] or "").encode("utf-8")) > FIELD_LIMITS[name] for name, field in predictors.items()):
        return "representation_over_limit", None, "non_classifiable"
    total = sum(len((field["raw"] or "").encode("utf-8")) for field in predictors.values())
    if total > MAX_REQUEST_BYTES:
        return "representation_over_limit", None, "non_classifiable"
    return "eligible", predictors, scope


def validate_observation_field(value: object) -> bool:
    if not isinstance(value, dict) or set(value) != {"state", "raw"}:
        return False
    state, raw = value["state"], value["raw"]
    if not isinstance(state, str) or state not in {"present", "empty", "absent", "not_captured", "redacted"}:
        return False
    if state in {"present", "empty"}:
        return isinstance(raw, str)
    return raw is None


def validate_qa_query(path: str, query: dict[str, str | None]) -> str | None:
    if query["state"] == "absent" and query["raw"] is None:
        return None
    if query["state"] != "present" or not isinstance(query["raw"], str):
        return "invalid_observation_envelope"
    if len(query["raw"].encode("utf-8")) > FIELD_LIMITS["query"]:
        return "query_over_limit"
    try:
        pairs = parse_qsl(query["raw"], keep_blank_values=True, strict_parsing=True) if query["raw"] else []
    except ValueError:
        return "malformed_query"
    keys = [key for key, _ in pairs]
    if len(keys) != len(set(keys)) or any(key not in STATIC_QUERY_FIELDS.get(path, set()) for key in keys):
        return "query_key_excluded"
    if any(not safe_qa_query_value(path, key, value) for key, value in pairs):
        return "query_value_excluded"
    return None


def validate_fermenta_qa_payload(
    payload: object, integration_id: str,
) -> tuple[str, dict[str, dict[str, str | None]] | None, str]:
    if integration_id != FERMENTA_QA_INTEGRATION_ID or not isinstance(payload, dict):
        return "invalid_observation_envelope", None, "non_classifiable"

    kind = payload.get("kind")
    if kind == "exclude":
        reason, predictors, scope = validate_fermenta_qa_event(payload, integration_id)
        return reason, predictors, scope

    if kind != "classify" or set(payload) != {"kind", "contract_version", "representation_scope", "predictors"}:
        return "invalid_observation_envelope", None, "non_classifiable"
    if payload.get("contract_version") != CONTRACT_VERSION:
        return "invalid_observation_envelope", None, "non_classifiable"
    scope = payload.get("representation_scope")
    if scope not in {"complete", "partial"}:
        return "invalid_observation_envelope", None, "non_classifiable"
    predictors = payload.get("predictors")
    if not isinstance(predictors, dict) or set(predictors) != {"method", "path", "query", "body"}:
        return "invalid_observation_envelope", None, "non_classifiable"
    if any(not validate_observation_field(field) for field in predictors.values()):
        return "invalid_observation_envelope", None, "non_classifiable"

    method = predictors["method"]["raw"]
    path = predictors["path"]["raw"]
    query = predictors["query"]
    body = predictors["body"]
    if predictors["method"]["state"] != "present" or predictors["path"]["state"] != "present":
        return "invalid_observation_envelope", None, "non_classifiable"
    if not isinstance(method, str) or not isinstance(path, str):
        return "invalid_observation_envelope", None, "non_classifiable"

    if method in {"GET", "HEAD"} and path in FERMENTA_QA_GET_PATHS:
        if scope != "complete" or body["state"] != "absent":
            return "invalid_observation_envelope", None, "non_classifiable"
        query_reason = validate_qa_query(path, query)
        if query_reason:
            return query_reason, None, "non_classifiable"
    elif method == "POST" and path == "/livewire/update":
        if scope != "partial" or query["state"] != "absent" or body["state"] != "present" or not isinstance(body["raw"], str):
            return "invalid_observation_envelope", None, "non_classifiable"
        if not validate_qa_body_projection(body["raw"]):
            return "invalid_observation_envelope", None, "non_classifiable"
    else:
        return "unsupported_route_or_method", None, "non_classifiable"

    for name, field in predictors.items():
        raw = field["raw"]
        if raw is not None and len(raw.encode("utf-8")) > FIELD_LIMITS[name]:
            return "representation_over_limit", None, "non_classifiable"
    total = sum(len(field["raw"].encode("utf-8")) for field in predictors.values() if field["raw"] is not None)
    if total > MAX_REQUEST_BYTES:
        return "representation_over_limit", None, "non_classifiable"
    encoded = json.dumps(
        {"contract_version": CONTRACT_VERSION, "predictors": predictors},
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    if len(encoded) > MAX_MESSAGE_BYTES:
        return "representation_over_limit", None, "non_classifiable"
    return "eligible", predictors, scope


class CollectorHandler(BaseHTTPRequestHandler):
    server_version = ""
    sys_version = ""

    def log_message(self, format: str, *args: object) -> None:
        return

    def respond(self, status: int) -> None:
        self.send_response(status)
        self.send_header("Content-Length", "0")
        self.send_header("Connection", "close")
        self.end_headers()

    def do_GET(self) -> None:
        if self.path == "/health":
            self.respond(204)
            return
        if self.path == "/v1/admin/applications":
            if not self.authorize_admin():
                return
            self.respond_json(200, list_applications())
            return
        detail_match = re.fullmatch(r"/v1/admin/applications/([A-Za-z0-9_-]{1,80})/observations", urlsplit(self.path).path)
        if detail_match is not None:
            if not self.authorize_admin():
                return
            try:
                query = parse_qs(urlsplit(self.path).query, keep_blank_values=True, strict_parsing=True, max_num_fields=2)
                if set(query) - {"period", "page"} or any(len(values) != 1 for values in query.values()):
                    raise ValueError("Invalid detail filter")
                period = query.get("period", ["7d"])[0]
                page_value = query.get("page", ["1"])[0]
                if not re.fullmatch(r"[1-9][0-9]{0,5}", page_value) or int(page_value) > 100_000:
                    raise ValueError("Invalid page")
                detail = application_observation_detail(detail_match.group(1), period, int(page_value))
            except ValueError:
                self.respond_json(400, {"error": "invalid_detail_filter"})
                return
            except sqlite3.Error:
                self.respond_json(503, {"error": "observation_store_unavailable"})
                return
            if detail is None:
                self.respond(404)
                return
            self.respond_json(200, detail)
            return
        self.respond(404)

    def respond_json(self, status: int, payload: object) -> None:
        content = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(content)

    def authorize_admin(self) -> bool:
        supplied = self.headers.get("X-OE6-Admin-Key", "")
        if not ADMIN_API_TOKEN or not hmac.compare_digest(supplied.encode("utf-8"), ADMIN_API_TOKEN.encode("utf-8")):
            self.respond(401)
            return False
        return True

    def enqueue_prediction(self, integration_id: str, predictors: dict[str, dict[str, str | None]], representation_scope: str) -> None:
        increment_counter("eligible")
        event_id = str(uuid.uuid4())
        event = {
            "event_id": event_id,
            "integration_id": integration_id,
            "accepted_at": utc_now(),
            "contract_version": CONTRACT_VERSION,
            "representation_scope": representation_scope,
            "predictors": predictors,
        }
        try:
            persist_queued(event_id, integration_id, representation_scope)
            admitted = self.server.queue.enqueue(json.dumps(event, separators=(",", ":")))
        except Exception:
            try:
                update_result(event_id, expected_status="queued", counter="discarded_queue_unavailable",
                              status="discarded", completed_at=utc_now(), error_code="queue_unavailable")
            except sqlite3.Error:
                pass
            self.respond(202)
            return
        if not admitted:
            update_result(event_id, expected_status="queued", counter="discarded_queue_full",
                          status="discarded", completed_at=utc_now(), error_code="queue_full")
            self.respond(202)
            return
        increment_counter("admitted")
        self.respond(202)

    def exclude_request(self, integration_id: str, reason: str) -> None:
        if integration_id == FERMENTA_QA_INTEGRATION_ID:
            try:
                persist_exclusion(integration_id, reason)
            except sqlite3.Error:
                self.respond(503)
                return
        else:
            increment_counter(f"excluded_{reason}")
        self.respond(202)

    def read_admin_json(self) -> dict[str, object] | None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 4096:
                return None
            payload = json.loads(self.rfile.read(length))
        except (ValueError, json.JSONDecodeError, RecursionError):
            return None
        return payload if isinstance(payload, dict) else None

    def do_POST(self) -> None:
        if self.path == "/v1/admin/applications":
            if not self.authorize_admin():
                return
            payload = self.read_admin_json()
            name = payload.get("display_name") if payload else None
            if (
                not isinstance(name, str)
                or not re.fullmatch(r"[\w][\w .-]{1,99}", name.strip(), re.UNICODE)
                or re.search(r"\d{8,}", name)
                or payload.get("authorization_confirmed") is not True
            ):
                self.respond_json(422, {"error": "invalid_application_name"})
                return
            integration_id = f"int_{uuid.uuid4().hex}"
            token = secrets.token_hex(32)
            now = utc_now()
            with open_database() as connection:
                connection.execute(
                    "INSERT INTO integration_applications "
                    "(integration_id, display_name, status, key_sha256, created_at, updated_at) "
                    "VALUES (?, ?, 'active', ?, ?, ?)",
                    (integration_id, name.strip(), hashlib.sha256(token.encode()).hexdigest(), now, now),
                )
                connection.execute(
                    "INSERT INTO application_audit "
                    "(audit_id, integration_id, actor_id, action, occurred_at, previous_status, new_status) "
                    "VALUES (?, ?, ?, 'registered', ?, NULL, 'active')",
                    (str(uuid.uuid4()), integration_id, ADMIN_ACTOR, now),
                )
            self.respond_json(201, {"integration_id": integration_id, "display_name": name.strip(), "status": "active", "integration_key": token})
            return
        if urlsplit(self.path).path != "/v1/observations":
            self.respond(404)
            return
        increment_counter("receiver_calls")
        integration_id = self.headers.get("X-Integration-ID", "")
        supplied = self.headers.get("X-Integration-Key", "")
        credential_hash = hashlib.sha256(supplied.encode()).hexdigest()
        with open_database() as connection:
            integration = connection.execute(
                "SELECT status, key_sha256 FROM integration_applications WHERE integration_id = ?",
                (integration_id,),
            ).fetchone()
        if (
            integration is None
            or integration["status"] != "active"
            or not hmac.compare_digest(credential_hash, integration["key_sha256"])
        ):
            increment_counter("rejected_unauthorized")
            self.respond(401)
            return
        content_length = self.headers.get("Content-Length", "0")
        transfer_encoding = self.headers.get("Transfer-Encoding", "")
        if content_length not in ("", "0") or transfer_encoding:
            if integration_id != FERMENTA_QA_INTEGRATION_ID:
                self.exclude_request(integration_id, "body_not_captured")
                return
            if transfer_encoding or not content_length.isdigit():
                self.exclude_request(integration_id, "invalid_observation_envelope")
                return
            length = int(content_length)
            if length <= 0 or length > MAX_MESSAGE_BYTES:
                self.exclude_request(integration_id, "collector_payload_over_limit")
                return
            if "application/json" not in self.headers.get("Content-Type", "").lower():
                self.exclude_request(integration_id, "invalid_observation_envelope")
                return
            try:
                payload = json.loads(self.rfile.read(length))
            except (ValueError, json.JSONDecodeError, RecursionError):
                self.exclude_request(integration_id, "invalid_observation_envelope")
                return
            try:
                reason, predictors, scope = validate_fermenta_qa_payload(payload, integration_id)
            except (TypeError, ValueError, RecursionError):
                reason, predictors, scope = "invalid_observation_envelope", None, "non_classifiable"
            if predictors is None:
                self.exclude_request(integration_id, reason)
                return
            self.enqueue_prediction(integration_id, predictors, scope)
            return

        reason, predictors = inspect_observation(
            self.headers.get("X-Observed-Method", ""),
            self.headers.get("X-Observed-URI", ""),
            self.headers.get("X-Observed-Content-Length", ""),
            self.headers.get("X-Observed-Transfer-Encoding", ""),
            self.headers.get("X-Observed-Upgrade", ""),
            integration_id,
        )
        if predictors is None:
            self.exclude_request(integration_id, reason)
            return

        self.enqueue_prediction(integration_id, predictors, "partial")

    def do_PATCH(self) -> None:
        match = re.fullmatch(r"/v1/admin/applications/([A-Za-z0-9_-]{1,80})", self.path)
        if not self.authorize_admin():
            return
        if match is None:
            self.respond(404)
            return
        payload = self.read_admin_json()
        requested_status = payload.get("status") if payload else None
        if not isinstance(requested_status, str) or requested_status not in {"active", "inactive", "revoked"}:
            self.respond_json(422, {"error": "invalid_status"})
            return
        integration_id = match.group(1)
        now = utc_now()
        with open_database() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT status FROM integration_applications WHERE integration_id = ?",
                (integration_id,),
            ).fetchone()
            if row is None:
                self.respond(404)
                return
            previous_status = row["status"]
            if previous_status == "revoked" or previous_status == requested_status:
                self.respond_json(409, {"error": "invalid_status_transition"})
                return
            connection.execute(
                "UPDATE integration_applications SET status = ?, updated_at = ? WHERE integration_id = ?",
                (requested_status, now, integration_id),
            )
            connection.execute(
                "INSERT INTO application_audit "
                "(audit_id, integration_id, actor_id, action, occurred_at, previous_status, new_status) "
                "VALUES (?, ?, ?, 'status_changed', ?, ?, ?)",
                (str(uuid.uuid4()), integration_id, ADMIN_ACTOR, now, previous_status, requested_status),
            )
        self.respond_json(200, {"integration_id": integration_id, "status": requested_status})


def run_collector() -> None:
    if not re.fullmatch(r"[0-9a-f]{64}", ADMIN_API_TOKEN):
        raise RuntimeError("OE6_ADMIN_API_TOKEN must be 64 lowercase hexadecimal characters")
    initialize_database()
    client = redis.Redis.from_url(REDIS_URL, decode_responses=True, socket_connect_timeout=0.2, socket_timeout=0.5)
    client.ping()
    server = ThreadingHTTPServer(("0.0.0.0", 8090), CollectorHandler)
    server.queue = ObservationQueue(client)
    server.serve_forever()


def finite_nonnegative(value: object) -> float | None:
    if isinstance(value, (int, float)) and not isinstance(value, bool) and 0 <= value <= 86_400_000:
        return round(float(value), 4)
    return None


def elapsed_since(accepted_at: str) -> float:
    accepted = datetime.fromisoformat(accepted_at)
    if accepted.tzinfo is None:
        raise ValueError("Event timestamp must include timezone")
    return round(max(0.0, (datetime.now(timezone.utc) - accepted).total_seconds() * 1000), 4)


def infer(event: dict[str, object]) -> dict[str, object]:
    envelope = {"contract_version": event["contract_version"], "predictors": event["predictors"]}
    content = json.dumps(envelope, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    request = Request(
        INFERENCE_URL,
        data=content,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=3.0) as response:
        if response.status != 200:
            raise RuntimeError("inference_rejected")
        result = json.loads(response.read(16_384))
    if not isinstance(result, dict) or (
        result.get("status") != "ok"
        or result.get("candidate_id") != "F03"
        or result.get("model_id") != "M02"
        or result.get("bundle_version") != "1.2"
        or result.get("contract_version") != CONTRACT_VERSION
        or result.get("prediction") not in {"benign", "sqli", "xss"}
        or not isinstance(result.get("timing"), dict)
    ):
        raise ValueError("invalid_inference_response")
    timing = result["timing"]
    return {
        "prediction": result["prediction"],
        "candidate_id": "F03",
        "bundle_version": "1.2",
        "model_id": "M02",
        "contract_version": CONTRACT_VERSION,
        "inference_ms": finite_nonnegative(timing.get("inference_ms")),
        "processing_ms": finite_nonnegative(timing.get("processing_ms")),
    }


def process_event(encoded: str) -> str:
    started = time.monotonic()
    event_id = ""
    try:
        event = json.loads(encoded)
        event_id = str(uuid.UUID(event["event_id"]))
        queue_ms = elapsed_since(event["accepted_at"])
        if not update_result(event_id, expected_status="queued", status="processing"):
            return "ignored"
        result = infer(event)
        worker_ms = round((time.monotonic() - started) * 1000, 4)
        update_result(
            event_id,
            expected_status="processing", counter="processed",
            status="succeeded",
            completed_at=utc_now(),
            queue_ms=queue_ms,
            worker_ms=worker_ms,
            observation_ms=elapsed_since(event["accepted_at"]),
            **result,
        )
        return "succeeded"
    except HTTPError as error:
        error_code = "inference_rejected" if 400 <= error.code < 500 else "inference_unavailable"
        if event_id:
            update_result(event_id, expected_status="processing", counter="discarded_inference_failure",
                          status="inference_failed", completed_at=utc_now(), error_code=error_code)
        return "inference_failed"
    except (URLError, TimeoutError, ConnectionError, RuntimeError):
        if event_id:
            update_result(event_id, expected_status="processing", counter="discarded_inference_failure",
                          status="inference_failed", completed_at=utc_now(), error_code="inference_unavailable")
        return "inference_failed"
    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        if event_id:
            update_result(event_id, expected_status="processing", counter="discarded_invalid_response",
                          status="invalid_response", completed_at=utc_now(), error_code="invalid_inference_response")
        return "invalid_response"
    except Exception:
        try:
            increment_counter("worker_internal_failure")
        except sqlite3.Error:
            pass
        return "internal_failure"


def run_worker() -> None:
    initialize_database()
    recover_interrupted_results()
    client = redis.Redis.from_url(REDIS_URL, decode_responses=True, socket_connect_timeout=0.2, socket_timeout=3.0)
    client.ping()
    queue = ObservationQueue(client)
    while True:
        try:
            event = queue.dequeue()
            if event is not None:
                process_event(event)
        except (redis.RedisError, sqlite3.Error):
            time.sleep(1)


if __name__ == "__main__":
    initialize_database()
    if len(sys.argv) != 2 or sys.argv[1] not in {"collector", "worker"}:
        raise SystemExit("usage: app.py collector|worker")
    run_collector() if sys.argv[1] == "collector" else run_worker()

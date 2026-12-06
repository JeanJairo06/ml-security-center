from __future__ import annotations

import hmac
import json
import os
import re
import sqlite3
import sys
import time
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qsl, urlsplit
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
INTEGRATION_TOKEN = os.getenv("OE6_INTEGRATION_TOKEN", "")
INTEGRATION_ID = os.getenv("OE6_INTEGRATION_ID", "local-qa")
ALLOWED_PATHS = frozenset({"/", "/products"})
ALLOWED_QUERY_KEYS = {"page", "category", "sort"}
SAFE_QUERY_VALUES = {
    "page": re.compile(r"[1-9][0-9]{0,3}"),
    "category": re.compile(r"(?:demo|fictional)"),
    "sort": re.compile(r"(?:name|newest|price_asc|price_desc)"),
}
SECRET_KEY = re.compile(r"(?:pass(?:word)?|token|secret|auth(?:orization)?|cookie|session|email|phone|mobile|user(?:name)?|credential|api[_-]?key)", re.I)
SECRET_VALUE = re.compile(r"(?:bearer\s+\S+|eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,})", re.I)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def open_database() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH, timeout=0.5)
    os.chmod(DATABASE_PATH, 0o600)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA busy_timeout = 500")
    return connection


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
            """
        )


def increment_counter(name: str) -> None:
    with open_database() as connection:
        connection.execute(
            "INSERT INTO observation_counters(name, count) VALUES (?, 1) "
            "ON CONFLICT(name) DO UPDATE SET count = count + 1",
            (name,),
        )


def persist_queued(event_id: str) -> None:
    with open_database() as connection:
        connection.execute(
            "INSERT INTO observation_results "
            "(event_id, integration_id, occurred_at, status, contract_version) "
            "VALUES (?, ?, ?, 'queued', ?)",
            (event_id, INTEGRATION_ID, utc_now(), CONTRACT_VERSION),
        )


def update_result(event_id: str, **values: object) -> None:
    allowed = {
        "completed_at", "status", "prediction", "candidate_id", "bundle_version",
        "model_id", "contract_version", "inference_ms", "processing_ms",
        "queue_ms", "worker_ms", "observation_ms", "error_code",
    }
    if not values or set(values) - allowed:
        raise ValueError("Invalid observation result fields")
    fields = ", ".join(f"{field} = ?" for field in values)
    with open_database() as connection:
        connection.execute(
            f"UPDATE observation_results SET {fields} WHERE event_id = ?",
            (*values.values(), event_id),
        )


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
    if path not in ALLOWED_PATHS:
        return "path_excluded", None
    if len(path.encode("utf-8")) > FIELD_LIMITS["path"]:
        return "path_over_limit", None
    if len(query.encode("utf-8")) > FIELD_LIMITS["query"]:
        return "query_over_limit", None
    if any(SECRET_KEY.search(key) or SECRET_VALUE.search(value) for key, value in pairs):
        return "sensitive_query", None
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
        self.respond(204 if self.path == "/health" else 404)

    def do_POST(self) -> None:
        if urlsplit(self.path).path != "/v1/observations":
            self.respond(404)
            return
        increment_counter("receiver_calls")
        supplied = self.headers.get("X-Integration-Key", "")
        if not INTEGRATION_TOKEN or not hmac.compare_digest(supplied, INTEGRATION_TOKEN):
            increment_counter("rejected_unauthorized")
            self.respond(401)
            return
        if self.headers.get("Content-Length", "0") not in ("", "0"):
            increment_counter("excluded_body_not_captured")
            self.respond(202)
            return

        reason, predictors = inspect_observation(
            self.headers.get("X-Observed-Method", ""),
            self.headers.get("X-Observed-URI", ""),
            self.headers.get("X-Observed-Content-Length", ""),
            self.headers.get("X-Observed-Transfer-Encoding", ""),
            self.headers.get("X-Observed-Upgrade", ""),
        )
        if predictors is None:
            increment_counter(f"excluded_{reason}")
            self.respond(202)
            return

        increment_counter("eligible")
        event_id = str(uuid.uuid4())
        event = {
            "event_id": event_id,
            "accepted_at": utc_now(),
            "contract_version": CONTRACT_VERSION,
            "predictors": predictors,
        }
        try:
            persist_queued(event_id)
            admitted = self.server.queue.enqueue(json.dumps(event, separators=(",", ":")))
        except Exception:
            try:
                update_result(event_id, status="discarded", completed_at=utc_now(), error_code="queue_unavailable")
                increment_counter("discarded_queue_unavailable")
            except sqlite3.Error:
                pass
            self.respond(202)
            return
        if not admitted:
            update_result(event_id, status="discarded", completed_at=utc_now(), error_code="queue_full")
            increment_counter("discarded_queue_full")
            self.respond(202)
            return
        increment_counter("admitted")
        self.respond(202)


def run_collector() -> None:
    if not re.fullmatch(r"[0-9a-f]{64}", INTEGRATION_TOKEN):
        raise RuntimeError("OE6_INTEGRATION_TOKEN must be 64 lowercase hexadecimal characters")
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
        update_result(event_id, status="processing")
        result = infer(event)
        worker_ms = round((time.monotonic() - started) * 1000, 4)
        update_result(
            event_id,
            status="succeeded",
            completed_at=utc_now(),
            queue_ms=queue_ms,
            worker_ms=worker_ms,
            observation_ms=elapsed_since(event["accepted_at"]),
            **result,
        )
        increment_counter("processed")
        return "succeeded"
    except HTTPError as error:
        error_code = "inference_rejected" if 400 <= error.code < 500 else "inference_unavailable"
        if event_id:
            update_result(event_id, status="inference_failed", completed_at=utc_now(), error_code=error_code)
        increment_counter("discarded_inference_failure")
        return "inference_failed"
    except (URLError, TimeoutError, ConnectionError, RuntimeError):
        if event_id:
            update_result(event_id, status="inference_failed", completed_at=utc_now(), error_code="inference_unavailable")
        increment_counter("discarded_inference_failure")
        return "inference_failed"
    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        if event_id:
            update_result(event_id, status="invalid_response", completed_at=utc_now(), error_code="invalid_inference_response")
        increment_counter("discarded_invalid_response")
        return "invalid_response"
    except Exception:
        increment_counter("worker_internal_failure")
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
        except redis.RedisError:
            time.sleep(1)


if __name__ == "__main__":
    initialize_database()
    if len(sys.argv) != 2 or sys.argv[1] not in {"collector", "worker"}:
        raise SystemExit("usage: app.py collector|worker")
    run_collector() if sys.argv[1] == "collector" else run_worker()

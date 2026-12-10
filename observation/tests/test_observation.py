import hashlib
import json
import os
import sqlite3
import sys
import tempfile
import threading
import unittest
from contextlib import closing
from datetime import datetime, timezone
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app


class FakeQueue:
    def __init__(self, accepted=True):
        self.accepted = accepted
        self.items = []

    def enqueue(self, payload):
        if self.accepted:
            self.items.append(payload)
        return self.accepted


class ObservationCollectorTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.database = os.path.join(self.tempdir.name, "observations.sqlite")
        self.patches = [
            patch.object(app, "DATABASE_PATH", self.database),
            patch.object(app, "ADMIN_API_TOKEN", "b" * 64),
        ]
        for item in self.patches:
            item.start()
        app.initialize_database()
        self.integration_token = "a" * 64
        self.integration_id = "local-qa"
        now = app.utc_now()
        with app.open_database() as connection:
            connection.execute(
                "INSERT INTO integration_applications "
                "(integration_id, display_name, status, key_sha256, created_at, updated_at) "
                "VALUES (?, ?, 'active', ?, ?, ?)",
                (self.integration_id, "QA ficticia", hashlib.sha256(self.integration_token.encode()).hexdigest(), now, now),
            )
        self.queue = FakeQueue()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), app.CollectorHandler)
        self.server.queue = self.queue
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f"http://127.0.0.1:{self.server.server_port}/v1/observations"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        for item in reversed(self.patches):
            item.stop()
        self.tempdir.cleanup()

    def send(self, headers, payload=None):
        headers.setdefault("X-Integration-ID", self.integration_id)
        content = json.dumps(payload, separators=(",", ":")).encode() if payload is not None else b""
        request_headers = headers.copy()
        if payload is not None:
            request_headers["Content-Type"] = "application/json"
        request = Request(self.url, data=content, headers=request_headers, method="POST")
        with urlopen(request, timeout=2) as response:
            return response.status

    def admin_request(self, method, path, data=None, key="b" * 64):
        content = json.dumps(data).encode() if data is not None else None
        request = Request(
            f"http://127.0.0.1:{self.server.server_port}{path}",
            data=content,
            headers={"X-OE6-Admin-Key": key, "Content-Type": "application/json"},
            method=method,
        )
        with urlopen(request, timeout=2) as response:
            return response.status, json.loads(response.read())

    def query(self, sql):
        with closing(sqlite3.connect(self.database)) as connection:
            return connection.execute(sql).fetchall()

    def test_contract_marks_body_not_captured(self):
        reason, predictors = app.inspect_observation("GET", "/products?category=fictional", "", "")
        self.assertEqual(reason, "eligible")
        self.assertEqual(predictors["body"], {"state": "not_captured", "raw": None})
        encoded = json.dumps({"contract_version": app.CONTRACT_VERSION, "predictors": predictors})
        self.assertLessEqual(len(encoded.encode()), app.MAX_MESSAGE_BYTES)

    def test_schema_upgrade_preserves_existing_results_and_adds_scope_and_exclusion_store(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(app, "DATABASE_PATH", os.path.join(directory, "legacy.sqlite")):
            with closing(sqlite3.connect(app.DATABASE_PATH)) as connection, connection:
                connection.execute(
                    "CREATE TABLE observation_results (event_id TEXT PRIMARY KEY, integration_id TEXT NOT NULL, "
                    "occurred_at TEXT NOT NULL, completed_at TEXT, status TEXT NOT NULL, prediction TEXT, "
                    "candidate_id TEXT, bundle_version TEXT, model_id TEXT, contract_version TEXT, "
                    "inference_ms REAL, processing_ms REAL, queue_ms REAL, worker_ms REAL, observation_ms REAL, error_code TEXT)"
                )
                connection.execute(
                    "INSERT INTO observation_results(event_id,integration_id,occurred_at,status,prediction) VALUES(?,?,?,?,?)",
                    ("legacy-event", "legacy-integration", "2026-12-09T00:00:00+00:00", "succeeded", "benign"),
                )

            app.initialize_database()

            with app.open_database() as connection:
                row = connection.execute(
                    "SELECT status,prediction,representation_scope FROM observation_results WHERE event_id='legacy-event'"
                ).fetchone()
                tables = {item["name"] for item in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            self.assertEqual(tuple(row), ("succeeded", "benign", "unknown"))
            self.assertIn("observation_exclusions", tables)

    def test_contract_current_policy_excludes_post_and_livewire_route(self):
        for method, uri in (("POST", "/products"), ("POST", "/livewire/update"), ("GET", "/orders")):
            with self.subTest(method=method, uri=uri):
                reason, predictors = app.inspect_observation(method, uri, "", "")
                self.assertIsNone(predictors)
                self.assertIn(reason, {"method_excluded", "path_excluded"})

    def test_fermenta_static_business_get_stores_complete_scope_for_dedicated_identity(self):
        payload = {
            "kind": "classify",
            "contract_version": app.CONTRACT_VERSION,
            "representation_scope": "complete",
            "predictors": {
                "method": {"state": "present", "raw": "GET"},
                "path": {"state": "present", "raw": "/products/purchase-sales"},
                "query": {"state": "absent", "raw": None},
                "body": {"state": "absent", "raw": None},
            },
        }
        with patch.object(app, "FERMENTA_QA_INTEGRATION_ID", self.integration_id):
            self.assertEqual(self.send({"X-Integration-Key": "a" * 64}, payload), 202)

        event = json.loads(self.queue.items[-1])
        self.assertEqual(event["representation_scope"], "complete")
        self.assertEqual(event["predictors"]["path"]["raw"], "/products/purchase-sales")
        self.assertEqual(self.query("SELECT status,representation_scope FROM observation_results"), [("queued", "complete")])

    def test_livewire_partial_projection_is_classified_but_snapshot_and_unapproved_fields_are_rejected(self):
        safe_projection = {"components": [{
            "component": "products.product-form",
            "operation": "create",
            "updates": {"state.name": "QA pan", "state.sale_price": "12.50"},
            "calls": [{"method": "save", "params": []}],
        }]}
        payload = {
            "kind": "classify",
            "contract_version": app.CONTRACT_VERSION,
            "representation_scope": "partial",
            "predictors": {
                "method": {"state": "present", "raw": "POST"},
                "path": {"state": "present", "raw": "/livewire/update"},
                "query": {"state": "absent", "raw": None},
                "body": {"state": "present", "raw": json.dumps(safe_projection, separators=(",", ":"))},
            },
        }
        with patch.object(app, "FERMENTA_QA_INTEGRATION_ID", self.integration_id):
            reason, predictors, scope = app.validate_fermenta_qa_payload(payload, self.integration_id)
            self.assertEqual((reason, scope), ("eligible", "partial"))
            self.assertEqual(self.send({"X-Integration-Key": "a" * 64}, payload), 202)

            bad_projection = dict(safe_projection)
            bad_projection["snapshot"] = "must-not-be-forwarded"
            payload["predictors"]["body"]["raw"] = json.dumps(bad_projection)
            reason, predictors, scope = app.validate_fermenta_qa_payload(payload, self.integration_id)
        self.assertEqual(reason, "invalid_observation_envelope")
        self.assertIsNone(predictors)
        self.assertEqual(scope, "non_classifiable")
        event = json.loads(self.queue.items[0])
        self.assertNotIn("snapshot", json.dumps(event))
        self.assertEqual(self.query("SELECT status,representation_scope FROM observation_results"), [("queued", "partial")])

    def test_sale_cancellation_projection_allows_only_minimized_synthetic_fields(self):
        projection = {"components": [{
            "component": "sales.cancel-sale-modal",
            "operation": "cancel-sale",
            "updates": {"saleId": 22, "refundPaymentMethodId": 1},
            "calls": [{"method": "confirmCancel", "params": []}],
        }]}
        self.assertTrue(app.validate_qa_body_projection(json.dumps(projection)))
        projection["components"][0]["updates"]["reason"] = "sensitive free text"
        self.assertFalse(app.validate_qa_body_projection(json.dumps(projection)))

    def test_excluded_request_is_counted_per_integration_without_original_request_fields(self):
        payload = {
            "kind": "exclude",
            "representation_scope": "non_classifiable",
            "reason": "unsupported_route_or_method",
        }
        with patch.object(app, "FERMENTA_QA_INTEGRATION_ID", self.integration_id):
            self.assertEqual(self.send({"X-Integration-Key": "a" * 64}, payload), 202)
        self.assertEqual(self.query("SELECT reason_code,representation_scope FROM observation_exclusions"), [("unsupported_route_or_method", "non_classifiable")])
        detail = app.application_observation_detail(self.integration_id, "all", 1)
        self.assertEqual(detail["summary"]["observations"], 1)
        self.assertEqual(detail["summary"]["excluded"], 1)
        self.assertEqual(detail["summary"]["representation_scopes"]["non_classifiable"], 1)
        self.assertEqual(detail["history"][0]["status"], "excluded")
        application = next(row for row in app.list_applications()["applications"] if row["integration_id"] == self.integration_id)
        self.assertEqual((application["observations"], application["excluded"], application["pending"]), (1, 1, 0))

    def test_qa_profile_is_bound_to_fermenta_integration_and_rejects_real_delete_method(self):
        payload = {
            "kind": "classify",
            "contract_version": app.CONTRACT_VERSION,
            "representation_scope": "complete",
            "predictors": {
                "method": {"state": "present", "raw": "DELETE"},
                "path": {"state": "present", "raw": "/products/purchase-sales"},
                "query": {"state": "absent", "raw": None},
                "body": {"state": "absent", "raw": None},
            },
        }
        with patch.object(app, "FERMENTA_QA_INTEGRATION_ID", self.integration_id):
            reason, predictors, scope = app.validate_fermenta_qa_payload(payload, "other-integration")
            self.assertEqual((reason, predictors, scope), ("invalid_observation_envelope", None, "non_classifiable"))
            reason, predictors, scope = app.validate_fermenta_qa_payload(payload, self.integration_id)
        self.assertEqual(reason, "unsupported_route_or_method")
        self.assertIsNone(predictors)
        self.assertEqual(scope, "non_classifiable")

    def test_fermenta_qa_static_profile_admits_only_exact_get_head_paths_without_query(self):
        paths = (
            "/products/bakery",
            "/products/purchase-sales",
            "/products/raw-materials",
        )
        for path in paths:
            for method in ("GET", "HEAD"):
                with self.subTest(path=path, method=method):
                    with patch.object(app, "FERMENTA_QA_INTEGRATION_ID", "fermenta-qa"):
                        reason, predictors = app.inspect_observation(
                            method, path, "", "", integration_id="fermenta-qa"
                        )
                    self.assertEqual(reason, "eligible")
                    self.assertEqual(predictors["method"]["raw"], method)
                    self.assertEqual(predictors["path"]["raw"], path)
                    self.assertEqual(predictors["query"], {"state": "absent", "raw": None})
                    self.assertEqual(predictors["body"], {"state": "not_captured", "raw": None})

        with patch.object(app, "FERMENTA_QA_INTEGRATION_ID", "fermenta-qa"):
            reason, predictors = app.inspect_observation(
                "GET", paths[0], "", "", integration_id="different-integration"
            )
        self.assertEqual(reason, "path_excluded")
        self.assertIsNone(predictors)

        with patch.object(app, "FERMENTA_QA_INTEGRATION_ID", ""):
            reason, predictors = app.inspect_observation("GET", paths[0], "", "", integration_id="fermenta-qa")
        self.assertEqual(reason, "path_excluded")
        self.assertIsNone(predictors)

        for method, path, query, content_length, expected in (
            ("POST", "/products/bakery", "", "0", "method_excluded"),
            ("GET", "/products/bakery/42", "", "0", "path_excluded"),
            ("GET", "/products/bakery", "?page=1", "0", "qa_static_query_excluded"),
            ("GET", "/products/raw-materials", "", "5", "body_not_captured"),
        ):
            with self.subTest(method=method, path=path, query=query):
                if path in app.FERMENTA_QA_STATIC_PATHS:
                    with patch.object(app, "FERMENTA_QA_INTEGRATION_ID", "fermenta-qa"):
                        reason, predictors = app.inspect_observation(
                            method, path + query, content_length, "", integration_id="fermenta-qa"
                        )
                else:
                    reason, predictors = app.inspect_observation(method, path + query, content_length, "")
                self.assertEqual(reason, expected)
                self.assertIsNone(predictors)

    def test_fermenta_static_path_requires_dedicated_identity_to_enqueue(self):
        with patch.object(app, "FERMENTA_QA_INTEGRATION_ID", self.integration_id):
            self.assertEqual(self.send({
                "X-Integration-Key": "a" * 64,
                "X-Observed-Method": "GET",
                "X-Observed-URI": "/products/purchase-sales",
            }), 202)
        event = json.loads(self.queue.items[-1])
        self.assertEqual(event["predictors"]["path"], {"state": "present", "raw": "/products/purchase-sales"})
        self.assertEqual(event["predictors"]["query"], {"state": "absent", "raw": None})
        self.assertEqual(event["predictors"]["body"], {"state": "not_captured", "raw": None})

    def test_excludes_body_websocket_sensitive_and_unapproved_data(self):
        cases = [
            ("POST", "/products", "5", "", "", "body_not_captured"),
            ("GET", "/products", "", "", "websocket", "websocket_excluded"),
            ("GET", "/products?token=fictional", "", "", "", "sensitive_query"),
            ("GET", "/products?customer=fictional", "", "", "", "query_key_excluded"),
            ("GET", "/products?category=demo&category=fictional", "", "", "", "duplicate_query_key"),
            ("GET", "/products?category=someone", "", "", "", "query_value_excluded"),
            ("GET", "/login", "", "", "", "path_excluded"),
        ]
        for method, uri, length, transfer, upgrade, expected in cases:
            with self.subTest(uri=uri, method=method):
                reason, predictors = app.inspect_observation(method, uri, length, transfer, upgrade)
                self.assertEqual(reason, expected)
                self.assertIsNone(predictors)

    def test_unauthorized_sender_is_rejected_without_enqueue(self):
        with self.assertRaises(HTTPError) as error:
            self.send({"X-Integration-Key": "wrong", "X-Observed-Method": "GET", "X-Observed-URI": "/products"})
        self.assertEqual(error.exception.code, 401)
        self.assertEqual(self.queue.items, [])
        self.assertEqual(self.query("SELECT name, count FROM observation_counters ORDER BY name"), [("receiver_calls", 1), ("rejected_unauthorized", 1)])

    def test_authorized_event_is_queued_and_raw_fields_are_not_persisted(self):
        self.assertEqual(self.send({
            "X-Integration-Key": "a" * 64,
            "X-Observed-Method": "GET",
            "X-Observed-URI": "/products?category=fictional",
        }), 202)
        event = json.loads(self.queue.items[0])
        self.assertEqual(event["predictors"]["query"]["raw"], "category=fictional")
        self.assertEqual(self.query("SELECT status, contract_version, prediction FROM observation_results"), [("queued", app.CONTRACT_VERSION, None)])
        with closing(sqlite3.connect(self.database)) as connection, connection:
            columns = {row[1] for row in connection.execute("PRAGMA table_info(observation_results)")}
        self.assertFalse(columns & {"path", "query", "body", "cookie", "authorization"})

    def test_queue_saturation_discards_and_counts_event(self):
        self.queue.accepted = False
        self.assertEqual(self.send({
            "X-Integration-Key": "a" * 64,
            "X-Observed-Method": "GET",
            "X-Observed-URI": "/products",
        }), 202)
        self.assertEqual(self.query("SELECT status, error_code FROM observation_results"), [("discarded", "queue_full")])
        self.assertEqual(self.query("SELECT count FROM observation_counters WHERE name = 'discarded_queue_full'"), [(1,)])

    def test_event_counters_reconcile_deltas_across_admit_exclude_discard_and_reject(self):
        before = dict(self.query("SELECT name, count FROM observation_counters"))

        authorized_headers = {
            "X-Integration-Key": "a" * 64,
            "X-Observed-Method": "GET",
            "X-Observed-URI": "/products?category=fictional",
        }
        self.assertEqual(self.send(authorized_headers), 202)

        excluded_headers = authorized_headers.copy()
        excluded_headers["X-Observed-URI"] = "/outside-fixture"
        self.assertEqual(self.send(excluded_headers), 202)

        self.queue.accepted = False
        self.assertEqual(self.send(authorized_headers), 202)

        with self.assertRaises(HTTPError) as error:
            self.send({
                "X-Integration-Key": "unauthorized-test-identity",
                "X-Observed-Method": "GET",
                "X-Observed-URI": "/products",
            })
        self.assertEqual(error.exception.code, 401)

        after = dict(self.query("SELECT name, count FROM observation_counters"))
        expected_deltas = {
            "receiver_calls": 4,
            "eligible": 2,
            "admitted": 1,
            "excluded_path_excluded": 1,
            "discarded_queue_full": 1,
            "rejected_unauthorized": 1,
        }
        for name, expected in expected_deltas.items():
            with self.subTest(counter=name):
                self.assertEqual(after.get(name, 0) - before.get(name, 0), expected)

        self.assertEqual(self.query("SELECT status, COUNT(*) FROM observation_results GROUP BY status ORDER BY status"), [
            ("discarded", 1),
            ("queued", 1),
        ])

    def test_admin_registers_hashes_credentials_and_lists_aggregates_by_application(self):
        status, first = self.admin_request("POST", "/v1/admin/applications", {"display_name": "QA Ficticia A", "authorization_confirmed": True})
        self.assertEqual(status, 201)
        status, second = self.admin_request("POST", "/v1/admin/applications", {"display_name": "QA Ficticia B", "authorization_confirmed": True})
        self.assertEqual(status, 201)
        self.assertNotEqual(first["integration_key"], second["integration_key"])
        with closing(sqlite3.connect(self.database)) as connection, connection:
            rows = connection.execute("SELECT integration_id, key_sha256 FROM integration_applications ORDER BY integration_id").fetchall()
            connection.executemany(
                "INSERT INTO observation_results (event_id, integration_id, occurred_at, completed_at, status, prediction) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                [
                    ("evt-a", first["integration_id"], "2026-12-06T00:00:00+00:00", "2026-12-06T00:00:01+00:00", "succeeded", "benign"),
                    ("evt-b", second["integration_id"], "2026-12-06T00:00:00+00:00", "2026-12-06T00:00:01+00:00", "inference_failed", None),
                ],
            )
        stored = {integration_id: digest for integration_id, digest in rows}
        self.assertNotIn(first["integration_key"], stored.values())
        self.assertNotIn(second["integration_key"], stored.values())
        status, result = self.admin_request("GET", "/v1/admin/applications")
        self.assertEqual(status, 200)
        by_id = {item["integration_id"]: item for item in result["applications"]}
        self.assertEqual((by_id[first["integration_id"]]["observations"], by_id[first["integration_id"]]["classifications"], by_id[first["integration_id"]]["errors"]), (1, 1, 0))
        self.assertEqual((by_id[second["integration_id"]]["observations"], by_id[second["integration_id"]]["classifications"], by_id[second["integration_id"]]["errors"]), (1, 0, 1))
        self.assertEqual(len(result["audit"]), 2)
        self.assertNotIn(first["integration_key"], json.dumps(result))
        self.assertNotIn(second["integration_key"], json.dumps(result))

    def test_admin_credentials_required_and_revocation_rejects_integration(self):
        with self.assertRaises(HTTPError) as error:
            self.admin_request("GET", "/v1/admin/applications", key="invalid")
        self.assertEqual(error.exception.code, 401)
        with self.assertRaises(HTTPError) as error:
            self.admin_request("POST", "/v1/admin/applications", {"display_name": "QA sin autorización"})
        self.assertEqual(error.exception.code, 422)
        _, application = self.admin_request("POST", "/v1/admin/applications", {"display_name": "QA Revocable", "authorization_confirmed": True})
        headers = {
            "X-Integration-ID": application["integration_id"],
            "X-Integration-Key": application["integration_key"],
            "X-Observed-Method": "GET",
            "X-Observed-URI": "/products",
        }
        self.assertEqual(self.send(headers.copy()), 202)
        self.admin_request("PATCH", f"/v1/admin/applications/{application['integration_id']}", {"status": "inactive"})
        with self.assertRaises(HTTPError) as error:
            self.send(headers.copy())
        self.assertEqual(error.exception.code, 401)
        self.admin_request("PATCH", f"/v1/admin/applications/{application['integration_id']}", {"status": "active"})
        self.assertEqual(self.send(headers.copy()), 202)
        self.admin_request("PATCH", f"/v1/admin/applications/{application['integration_id']}", {"status": "revoked"})
        with self.assertRaises(HTTPError) as error:
            self.send(headers.copy())
        self.assertEqual(error.exception.code, 401)
        with self.assertRaises(HTTPError) as error:
            self.admin_request("PATCH", f"/v1/admin/applications/{application['integration_id']}", {"status": "active"})
        self.assertEqual(error.exception.code, 409)


class WorkerTests(unittest.TestCase):
    def test_worker_sends_contract_and_accepts_only_f03_metadata(self):
        response_body = json.dumps({
            "status": "ok", "prediction": "benign", "candidate_id": "F03",
            "model_id": "M02", "bundle_version": "1.2",
            "contract_version": app.CONTRACT_VERSION,
            "timing": {"inference_ms": 1.25, "processing_ms": 2.5},
        }).encode()

        class Response:
            status = 200

            def __enter__(self):
                return self

            def __exit__(self, *_):
                return False

            def read(self, _size):
                return response_body

        predictors = {
            "method": {"state": "present", "raw": "GET"},
            "path": {"state": "present", "raw": "/products"},
            "query": {"state": "absent", "raw": None},
            "body": {"state": "not_captured", "raw": None},
        }
        event = {"contract_version": app.CONTRACT_VERSION, "representation_scope": "partial", "predictors": predictors}
        with patch.object(app, "urlopen", return_value=Response()) as open_url:
            result = app.infer(event)
        self.assertEqual(json.loads(open_url.call_args.args[0].data), {"contract_version": app.CONTRACT_VERSION, "predictors": predictors})
        self.assertEqual((result["candidate_id"], result["model_id"], result["inference_ms"]), ("F03", "M02", 1.25))

    def test_worker_rejects_unexpected_model(self):
        class Response:
            status = 200

            def __enter__(self):
                return self

            def __exit__(self, *_):
                return False

            def read(self, _size):
                return json.dumps({"status": "ok", "candidate_id": "T1"}).encode()

        with patch.object(app, "urlopen", return_value=Response()):
            with self.assertRaises(ValueError):
                app.infer({"contract_version": app.CONTRACT_VERSION, "predictors": {}})

    def test_inference_unavailability_is_recorded_without_retry(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(app, "DATABASE_PATH", os.path.join(directory, "observations.sqlite")):
            app.initialize_database()
            event_id = "0d8db6d5-76ec-4f15-9ccd-fb0d2f105781"
            predictors = {"method": {"state": "present", "raw": "GET"}, "path": {"state": "present", "raw": "/products"}, "query": {"state": "absent", "raw": None}, "body": {"state": "not_captured", "raw": None}}
            app.persist_queued(event_id, "local-qa")
            event = {"event_id": event_id, "accepted_at": datetime.now(timezone.utc).isoformat(), "contract_version": app.CONTRACT_VERSION, "predictors": predictors}
            with patch.object(app, "infer", side_effect=URLError("not persisted")) as infer:
                self.assertEqual(app.process_event(json.dumps(event)), "inference_failed")
            infer.assert_called_once_with(event)
            with closing(sqlite3.connect(app.DATABASE_PATH)) as connection:
                row = connection.execute("SELECT status, error_code FROM observation_results WHERE event_id = ?", (event_id,)).fetchone()
            self.assertEqual(row, ("inference_failed", "inference_unavailable"))

    def test_worker_startup_accounts_interrupted_records(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(app, "DATABASE_PATH", os.path.join(directory, "observations.sqlite")):
            app.initialize_database()
            event_id = "0d8db6d5-76ec-4f15-9ccd-fb0d2f105781"
            app.persist_queued(event_id, "local-qa")
            app.update_result(event_id, status="processing")
            self.assertEqual(app.recover_interrupted_results(), 1)
            with closing(sqlite3.connect(app.DATABASE_PATH)) as connection:
                row = connection.execute("SELECT status, error_code FROM observation_results WHERE event_id = ?", (event_id,)).fetchone()
            self.assertEqual(row, ("inference_failed", "inference_unavailable"))


if __name__ == "__main__":
    unittest.main()

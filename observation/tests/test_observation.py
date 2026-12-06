import json
import os
import sqlite3
import sys
import tempfile
import threading
import unittest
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
            patch.object(app, "INTEGRATION_TOKEN", "a" * 64),
        ]
        for item in self.patches:
            item.start()
        app.initialize_database()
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

    def send(self, headers):
        request = Request(self.url, data=b"", headers=headers, method="POST")
        with urlopen(request, timeout=2) as response:
            return response.status

    def query(self, sql):
        with sqlite3.connect(self.database) as connection:
            return connection.execute(sql).fetchall()

    def test_contract_marks_body_not_captured(self):
        reason, predictors = app.inspect_observation("GET", "/products?category=fictional", "", "")
        self.assertEqual(reason, "eligible")
        self.assertEqual(predictors["body"], {"state": "not_captured", "raw": None})
        encoded = json.dumps({"contract_version": app.CONTRACT_VERSION, "predictors": predictors})
        self.assertLessEqual(len(encoded.encode()), app.MAX_MESSAGE_BYTES)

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
        with sqlite3.connect(self.database) as connection:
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

        event = {"contract_version": app.CONTRACT_VERSION, "predictors": {
            "method": {"state": "present", "raw": "GET"},
            "path": {"state": "present", "raw": "/products"},
            "query": {"state": "absent", "raw": None},
            "body": {"state": "not_captured", "raw": None},
        }}
        with patch.object(app, "urlopen", return_value=Response()) as open_url:
            result = app.infer(event)
        self.assertEqual(json.loads(open_url.call_args.args[0].data), event)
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
            app.persist_queued(event_id)
            event = {"event_id": event_id, "accepted_at": datetime.now(timezone.utc).isoformat(), "contract_version": app.CONTRACT_VERSION, "predictors": predictors}
            with patch.object(app, "infer", side_effect=URLError("not persisted")) as infer:
                self.assertEqual(app.process_event(json.dumps(event)), "inference_failed")
            infer.assert_called_once_with(event)
            with sqlite3.connect(app.DATABASE_PATH) as connection:
                row = connection.execute("SELECT status, error_code FROM observation_results WHERE event_id = ?", (event_id,)).fetchone()
            self.assertEqual(row, ("inference_failed", "inference_unavailable"))

    def test_worker_startup_accounts_interrupted_records(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(app, "DATABASE_PATH", os.path.join(directory, "observations.sqlite")):
            app.initialize_database()
            event_id = "0d8db6d5-76ec-4f15-9ccd-fb0d2f105781"
            app.persist_queued(event_id)
            app.update_result(event_id, status="processing")
            self.assertEqual(app.recover_interrupted_results(), 1)
            with sqlite3.connect(app.DATABASE_PATH) as connection:
                row = connection.execute("SELECT status, error_code FROM observation_results WHERE event_id = ?", (event_id,)).fetchone()
            self.assertEqual(row, ("inference_failed", "inference_unavailable"))


if __name__ == "__main__":
    unittest.main()

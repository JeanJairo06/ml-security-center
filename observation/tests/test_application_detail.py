"""Detalles minimizados por integración: SQLite temporal y API administrativa local."""

import hashlib
import json
import os
import sqlite3
import sys
import tempfile
import threading
import unittest
from datetime import datetime, timedelta, timezone
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app


class ApplicationDetailTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.database = str(Path(self.directory.name) / "detail.sqlite")
        self.patches = [
            patch.object(app, "DATABASE_PATH", self.database),
            patch.object(app, "ADMIN_API_TOKEN", "c" * 64),
        ]
        for item in self.patches:
            item.start()
        app.initialize_database()
        with app.open_database() as db:
            for integration_id, name in (("app-a", "QA A"), ("app-b", "QA B")):
                db.execute("INSERT INTO integration_applications VALUES (?, ?, 'active', ?, ?, ?)",
                    (integration_id, name, hashlib.sha256((integration_id + "-key").encode()).hexdigest(), app.utc_now(), app.utc_now()))
            recent = datetime.now(timezone.utc)
            rows = [
                ("a-success-1", "app-a", recent, "succeeded", "benign", 1.0, 2.0, 3.0, None),
                ("a-success-2", "app-a", recent - timedelta(minutes=1), "succeeded", "sqli", 3.0, 4.0, 5.0, None),
                ("a-failed", "app-a", recent - timedelta(minutes=2), "inference_failed", None, None, 7.0, None, "inference_unavailable"),
                ("a-old", "app-a", recent - timedelta(days=40), "succeeded", "xss", 9.0, 11.0, 13.0, None),
                ("b-success", "app-b", recent, "succeeded", "xss", 100.0, 200.0, 300.0, None),
            ]
            for event_id, integration_id, occurred, status, prediction, inference, queue, worker, error in rows:
                db.execute(
                    "INSERT INTO observation_results "
                    "(event_id,integration_id,occurred_at,completed_at,status,prediction,candidate_id,model_id,bundle_version,contract_version,inference_ms,queue_ms,worker_ms,processing_ms,observation_ms,error_code) "
                    "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (event_id, integration_id, occurred.isoformat(timespec="microseconds"), occurred.isoformat(timespec="microseconds"),
                     status, prediction, "F03" if status == "succeeded" else None, "M02" if status == "succeeded" else None,
                     "1.2" if status == "succeeded" else None, app.CONTRACT_VERSION, inference, queue, worker,
                     worker, worker, error),
                )
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), app.CollectorHandler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"
        self.addCleanup(self.cleanup)

    def cleanup(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        for item in reversed(self.patches):
            item.stop()
        self.directory.cleanup()

    def request(self, integration_id, query="", token="c" * 64):
        request = Request(self.base + f"/v1/admin/applications/{integration_id}/observations" + query,
            headers={"X-OE6-Admin-Key": token})
        with urlopen(request, timeout=2) as response:
            return response.status, json.loads(response.read()), response.headers

    def test_detail_aggregates_and_history_are_scoped_and_minimized(self):
        status, detail, headers = self.request("app-a", "?period=7d&page=1")
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("Cache-Control"), "no-store")
        self.assertEqual(detail["application"]["integration_id"], "app-a")
        self.assertEqual(detail["summary"]["observations"], 3)
        self.assertEqual(detail["summary"]["classifications"], 2)
        self.assertEqual(detail["summary"]["errors"], 1)
        self.assertEqual(detail["summary"]["predictions"], {"benign": 1, "sqli": 1, "xss": 0})
        self.assertEqual(detail["summary"]["states"]["inference_failed"], 1)
        self.assertEqual(detail["summary"]["error_codes"]["inference_unavailable"], 1)
        self.assertEqual(detail["summary"]["latency_ms"]["inference_ms"]["samples"], 2)
        self.assertEqual(detail["summary"]["latency_ms"]["inference_ms"]["mean_ms"], 2.0)
        self.assertEqual(detail["pagination"], {"page": 1, "per_page": 50, "total": 3, "has_previous": False, "has_next": False})
        encoded = json.dumps(detail)
        for forbidden in ("a-old", "b-success", "event_id", "raw", "predictors", "request_uri", "cookie", "headers"):
            self.assertNotIn(forbidden, encoded)

    def test_date_filter_and_unknown_integration_are_constrained(self):
        _, all_period, _ = self.request("app-a", "?period=all")
        self.assertEqual(all_period["summary"]["observations"], 4)
        _, thirty_days, _ = self.request("app-a", "?period=30d")
        self.assertEqual(thirty_days["summary"]["observations"], 3)
        with self.assertRaises(HTTPError) as error:
            self.request("missing", "?period=7d")
        self.assertEqual(error.exception.code, 404)

    def test_admin_authorization_and_filter_validation_precede_detail(self):
        with self.assertRaises(HTTPError) as error:
            self.request("app-a", "?period=7d", token="wrong")
        self.assertEqual(error.exception.code, 401)
        for query in ("?period=7d&period=30d", "?period=7d&unexpected=x", "?period=bad", "?page=0", "?page=1oops", "?period"):
            with self.subTest(query=query):
                with self.assertRaises(HTTPError) as error:
                    self.request("app-a", query)
                self.assertEqual(error.exception.code, 400)

    def test_history_is_paged_at_fifty_rows(self):
        with app.open_database() as db:
            for index in range(55):
                occurred = datetime.now(timezone.utc).isoformat(timespec="microseconds")
                db.execute("INSERT INTO observation_results (event_id,integration_id,occurred_at,status,contract_version) VALUES (?,?,?,?,?)",
                    (f"page-{index:02d}", "app-a", occurred, "queued", app.CONTRACT_VERSION))
        _, first, _ = self.request("app-a", "?period=7d&page=1")
        _, second, _ = self.request("app-a", "?period=7d&page=2")
        self.assertEqual(len(first["history"]), 50)
        self.assertTrue(first["pagination"]["has_next"])
        self.assertEqual(len(second["history"]), 8)
        self.assertTrue(second["pagination"]["has_previous"])
        self.assertFalse(second["pagination"]["has_next"])


if __name__ == "__main__":
    unittest.main()

"""Fallos deterministas: SQLite temporal y dependencias dobles, sin sockets ni F03."""

import hashlib
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from urllib.error import URLError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app


class RobustnessTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.database = str(Path(self.directory.name) / "events.sqlite")
        self.patch = patch.object(app, "DATABASE_PATH", self.database)
        self.patch.start()
        self.addCleanup(self.patch.stop)
        app.initialize_database()
        with app.open_database() as db:
            db.execute("INSERT INTO integration_applications VALUES (?, ?, 'active', ?, ?, ?)",
                ("fictional", "Fixture", hashlib.sha256(b"fictional-key").hexdigest(), app.utc_now(), app.utc_now()))

    def event(self, number=1):
        identifier = f"00000000-0000-4000-8000-{number:012d}"
        app.persist_queued(identifier, "fictional")
        return {"event_id": identifier, "accepted_at": app.utc_now(), "integration_id": "fictional",
            "contract_version": app.CONTRACT_VERSION,
            "predictors": app.inspect_observation("GET", "/products?category=fictional", "0", "")[1]}

    def rows(self, sql):
        with app.open_database() as db:
            return [tuple(r) for r in db.execute(sql)]

    def success(self):
        return {"prediction": "benign", "candidate_id": "F03", "model_id": "M02", "bundle_version": "1.2",
            "contract_version": app.CONTRACT_VERSION, "inference_ms": 1, "processing_ms": 2}

    def trigger(self, name, table, condition):
        with app.open_database() as db:
            db.execute(f"CREATE TRIGGER {name} BEFORE INSERT ON {table} WHEN {condition} BEGIN SELECT RAISE(ABORT, 'injected'); END")

    def test_duplicate_terminal_delivery_does_not_repeat_inference_or_count(self):
        encoded = json.dumps(self.event())
        with patch.object(app, "infer", return_value=self.success()) as infer:
            self.assertEqual(app.process_event(encoded), "succeeded")
            self.assertEqual(app.process_event(encoded), "ignored")
            infer.assert_called_once()
        self.assertEqual(self.rows("SELECT count FROM observation_counters WHERE name='processed'"), [(1,)])

    def test_terminal_counter_failure_rolls_back_success_and_recovers_once(self):
        encoded = json.dumps(self.event())
        self.trigger("fail_count", "observation_counters", "NEW.name='processed'")
        with patch.object(app, "infer", return_value=self.success()) as infer:
            self.assertEqual(app.process_event(encoded), "internal_failure")
            infer.assert_called_once()
        self.assertEqual(self.rows("SELECT status,prediction FROM observation_results"), [("processing", None)])
        self.assertEqual(app.recover_interrupted_results(), 1)
        self.assertEqual(app.recover_interrupted_results(), 0)
        self.assertEqual(self.rows("SELECT status,prediction FROM observation_results"), [("inference_failed", None)])

    def test_recovery_counter_failure_rolls_back_whole_recovery(self):
        event = self.event()
        app.update_result(event["event_id"], status="processing")
        self.trigger("fail_recovery", "observation_counters", "NEW.name='discarded_worker_interruption'")
        with self.assertRaises(sqlite3.Error):
            app.recover_interrupted_results()
        self.assertEqual(self.rows("SELECT status FROM observation_results"), [("processing",)])
        with app.open_database() as db:
            db.execute("DROP TRIGGER fail_recovery")
        self.assertEqual(app.recover_interrupted_results(), 1)
        self.assertEqual(app.recover_interrupted_results(), 0)

    def test_inference_unavailable_and_invalid_response_are_terminal_without_retry(self):
        for number, failure, expected in ((1, URLError("synthetic"), "inference_failed"), (2, ValueError("synthetic"), "invalid_response")):
            with self.subTest(expected=expected):
                event = self.event(number)
                with patch.object(app, "infer", side_effect=failure) as infer:
                    self.assertEqual(app.process_event(json.dumps(event)), expected)
                    infer.assert_called_once()
        self.assertEqual(self.rows("SELECT status,COUNT(*) FROM observation_results GROUP BY status ORDER BY status"), [("inference_failed", 1), ("invalid_response", 1)])

    def test_missing_persisted_event_never_reaches_inference(self):
        event = self.event()
        with app.open_database() as db:
            db.execute("DELETE FROM observation_results")
        with patch.object(app, "infer", return_value=self.success()) as infer:
            self.assertEqual(app.process_event(json.dumps(event)), "ignored")
            infer.assert_not_called()

    def test_full_capacity_state_uses_queue_double_without_network(self):
        class Client:
            def register_script(self, script):
                self.script = script
                return lambda **kw: 0
        client = Client()
        self.assertFalse(app.ObservationQueue(client).enqueue("synthetic"))
        self.assertIn("count >= tonumber(ARGV[1])", client.script)

    def test_total_persistence_failure_never_calls_inference(self):
        encoded = json.dumps(self.event())
        with patch.object(app, "open_database", side_effect=sqlite3.OperationalError("synthetic")), patch.object(app, "infer") as infer:
            self.assertEqual(app.process_event(encoded), "internal_failure")
            infer.assert_not_called()
        # Sin claim confirmado no se inventa procesamiento: queda queued, no recuperable
        # por la rutina processing. La pérdida entre BLPOP/claim sigue explícitamente abierta.
        self.assertEqual(self.rows("SELECT status FROM observation_results"), [("queued",)])
        self.assertEqual(app.recover_interrupted_results(), 0)

    def test_failure_terminal_persistence_remains_recoverable_without_inference_retry(self):
        event = self.event()
        self.trigger("fail_failure", "observation_counters", "NEW.name='discarded_inference_failure'")
        with patch.object(app, "infer", side_effect=URLError("synthetic")) as infer:
            with self.assertRaises(sqlite3.Error):
                app.process_event(json.dumps(event))
            infer.assert_called_once()
        self.assertEqual(self.rows("SELECT status FROM observation_results"), [("processing",)])
        self.assertEqual(app.recover_interrupted_results(), 1)
        with patch.object(app, "infer") as infer:
            self.assertEqual(app.process_event(json.dumps(event)), "ignored")
            infer.assert_not_called()

    def test_mixed_terminal_states_reconcile_once_and_preserve_pending(self):
        outcomes = [self.success(), URLError("synthetic"), ValueError("synthetic")]
        for number, outcome in enumerate(outcomes, 1):
            event = self.event(number)
            with patch.object(app, "infer", **({"side_effect": outcome} if isinstance(outcome, Exception) else {"return_value": outcome})):
                app.process_event(json.dumps(event))
        interrupted = self.event(4)
        app.update_result(interrupted["event_id"], status="processing")
        self.event(5)
        self.assertEqual(app.recover_interrupted_results(), 1)
        self.assertEqual(app.recover_interrupted_results(), 0)
        rows = dict(self.rows("SELECT status,COUNT(*) FROM observation_results GROUP BY status"))
        counters = dict(self.rows("SELECT name,count FROM observation_counters"))
        self.assertEqual(rows, {"succeeded": 1, "inference_failed": 2, "invalid_response": 1, "queued": 1})
        self.assertEqual(sum(rows.values()), counters["processed"] + counters["discarded_inference_failure"] + counters["discarded_invalid_response"] + counters["discarded_worker_interruption"] + rows["queued"])

    def test_collector_capacity_and_queue_unavailability_reconcile_discard(self):
        for number, outcome in enumerate((False, RuntimeError("synthetic")), 1):
            queue = SimpleNamespace(enqueue=lambda payload: outcome)
            if isinstance(outcome, Exception):
                def fail(payload):
                    raise RuntimeError("synthetic")
                queue.enqueue = fail
            handler = object.__new__(app.CollectorHandler)
            handler.path = "/v1/observations"
            handler.headers = {"X-Integration-ID": "fictional", "X-Integration-Key": "fictional-key",
                "X-Observed-Method": "GET", "X-Observed-URI": "/products"}
            handler.server = SimpleNamespace(queue=queue)
            statuses = []
            handler.respond = statuses.append
            handler.do_POST()
            self.assertEqual(statuses, [202])
        self.assertEqual(self.rows("SELECT status,error_code FROM observation_results ORDER BY error_code"), [("discarded", "queue_full"), ("discarded", "queue_unavailable")])
        counters = dict(self.rows("SELECT name,count FROM observation_counters"))
        self.assertEqual(counters["eligible"], counters["discarded_queue_full"] + counters["discarded_queue_unavailable"])


if __name__ == "__main__":
    unittest.main()

"""Guardas definitivas con dobles y métricas sintéticas; no levanta servicios ni ejecuta negocio."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import json
import tempfile
import time
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from proxy_campaign import Campaign, CampaignStop
from proxy_campaign_metrics import criteria, resource_windows
from proxy_cost_analysis import PLAN
import proxy_cost_client
from operational_run import Resources


class CampaignGuardTests(unittest.TestCase):
    def test_existing_attempt_is_rejected_before_any_command(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "results.json"
            target.write_text("{}")
            campaign = Campaign()
            with patch("proxy_campaign.RESULT", target), patch.object(campaign, "command") as command:
                with self.assertRaisesRegex(CampaignStop, "existing_attempt"):
                    campaign.preflight()
                command.assert_not_called()

    def test_expired_deadline_does_not_start_another_command(self):
        campaign = Campaign()
        campaign.deadline = time.monotonic() - 1
        with patch("proxy_campaign.subprocess.run") as command:
            with self.assertRaisesRegex(CampaignStop, "wall_budget"):
                campaign.command(["never-executed"])
            command.assert_not_called()

    def test_first_failed_flow_stops_without_sleep_or_further_business_calls(self):
        calls = []
        class Client:
            def __init__(self):
                self.measurements = []
                self.counts = {"get_200": 0, "livewire_post_200": 0}
            def login(self, password):
                pass
            def perform_flow(self, flow):
                calls.append(flow)
                raise RuntimeError("synthetic")
        output = StringIO()
        with patch.object(proxy_cost_client, "TimedClient", Client), patch.object(proxy_cost_client.sys, "stdin", StringIO('{"password":"synthetic","mode":"E4"}')), patch.object(proxy_cost_client.socket, "gethostbyname", return_value="127.0.0.1"), patch.object(proxy_cost_client.time, "sleep") as sleep, redirect_stdout(output):
            proxy_cost_client.main(fail_fast=True)
        self.assertEqual(calls, ["products"])
        self.assertEqual(json.loads(output.getvalue())["business_errors"], 1)
        sleep.assert_not_called()


class ResourceWindowTests(unittest.TestCase):
    def test_temporarily_stopped_service_does_not_kill_sampler(self):
        sampler = Resources.__new__(Resources)
        sampler.rows, sampler.decode_errors = [], 0
        sampler.process = SimpleNamespace(stdout=iter([
            json.dumps({"MemUsage": "-- / --", "CPUPerc": "--", "Name": "queue"}),
            json.dumps({"MemUsage": "10MiB / 128MiB", "CPUPerc": "1.00%", "Name": "queue"}),
        ]))
        sampler.collect()
        self.assertEqual(sampler.decode_errors, 1)
        self.assertEqual(len(sampler.rows), 1)

    def test_restoration_and_warmup_outliers_do_not_enter_measured_windows(self):
        rows = [{"service": "p", "at": base + tick / 2, "cpu_percent": 10, "used_mib": 20}
                for base in (0, 100) for tick in range(1, 8)]
        rows.append({"service": "p", "at": 50, "cpu_percent": 100000, "used_mib": 999999})
        result = resource_windows(rows, [(0, 4), (100, 104)], {"php": "p"})
        self.assertTrue(result["coverage_criterion_met"])
        self.assertEqual(result["stack_mean_cpu_cores"], .1)
        self.assertEqual(result["stack_mean_ram_mib"], 20)
        self.assertEqual(result["services"]["php"]["maximum_within_window_gap_seconds"], .5)
        self.assertEqual(result["services"]["php"]["observed_interval_seconds"], 6)

    def test_stack_maximum_is_not_sum_of_nonsimultaneous_service_maxima(self):
        rows = [{"service": service, "at": at, "cpu_percent": 0, "used_mib": value}
                for at, pair in ((1, (100, 1)), (2, (1, 100)))
                for service, value in zip(("a", "b"), pair)]
        result = resource_windows(rows, [(0, 3)], {"one": "a", "two": "b"})
        self.assertEqual(result["stack_max_sampled_ram_mib"], 101)
        self.assertFalse(result["coverage_criterion_met"])

    def test_empty_resource_capture_is_not_zero_consumption(self):
        result = resource_windows([], [(0, 4)], {"php": "p"})
        self.assertFalse(result["coverage_criterion_met"])
        self.assertIsNone(result["stack_mean_cpu_cores"])


class CriterionTests(unittest.TestCase):
    def test_small_point_estimate_without_valid_interval_is_inconclusive(self):
        report = {"cells": [], "experiment_wall_seconds": 1,
            "paired_analysis": {"mean_paired_p95_difference_ms": 1, "mean_paired_relative_percent": 1,
                                "conditional_interval_ms": None, "conditional_interval_relative_percent": None}}
        result = criteria(report, PLAN)
        self.assertEqual(result["absolute_p95_overhead"]["status"], "inconcluso")
        self.assertEqual(result["relative_p95_overhead"]["status"], "inconcluso")
        self.assertEqual(result["gateway_mean_cpu_cores"]["status"], "no_evaluable")

    def test_valid_interval_above_budget_is_incompatible(self):
        report = {"cells": [], "experiment_wall_seconds": 1,
            "paired_analysis": {"mean_paired_p95_difference_ms": 30, "mean_paired_relative_percent": 25,
                "conditional_interval_ms": {"lower": 25, "upper": 35, "half_width": 5},
                "conditional_interval_relative_percent": {"lower": 20, "upper": 30}}}
        self.assertEqual(criteria(report, PLAN)["absolute_p95_overhead"]["status"], "incompatible")


if __name__ == "__main__":
    unittest.main()

# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'tools')))

from l2_telemetry_alert_engine import L2TelemetryAlertEngine
from security_hardening_scanner import SecurityHardeningScanner
from cost_and_scaling_optimizer import CostAndScalingOptimizer


class TestMilestones168To170Suite(unittest.TestCase):
    # Milestone 168
    def test_m168_l2_telemetry_alerting(self):
        engine = L2TelemetryAlertEngine()
        # Normal
        norm = engine.evaluate_l2_link_health({"node_id": "L2", "entanglement_fidelity": 0.9988, "doppler_jitter_ps": 0.38})
        self.assertEqual(norm["severity"], "P4_NOMINAL")
        self.assertFalse(norm["has_anomaly"])

        # Anomaly
        anom = engine.evaluate_l2_link_health({"node_id": "L2", "entanglement_fidelity": 0.9820, "doppler_jitter_ps": 0.88})
        self.assertEqual(anom["severity"], "P1_CRITICAL_EMERGENCY")
        self.assertTrue(anom["has_anomaly"])
        self.assertIsNotNone(anom["pagerduty_dispatch"])
        self.assertTrue(anom["self_healing_action"].startswith("RECALIBRATE_"))

    # Milestone 169
    def test_m169_security_hardening(self):
        scanner = SecurityHardeningScanner()
        sast = scanner.run_snyk_and_bandit_sast()
        self.assertEqual(sast["cve_vulnerabilities"]["critical"], 0)
        self.assertEqual(sast["cve_vulnerabilities"]["high"], 0)

        ca = scanner.verify_trusted_ca_and_mtls()
        self.assertEqual(ca["status"], "CERTIFICATE_CHAIN_VALID")

        dast = scanner.run_owasp_zap_dast_pentest()
        self.assertEqual(dast["max_cvss_score"], 0.0)
        self.assertEqual(dast["status"], "OWASP_ZAP_HARDENING_100_PERCENT_PASSED")

    # Milestone 170
    def test_m170_cost_and_scaling(self):
        optimizer = CostAndScalingOptimizer()
        hpa = optimizer.tune_hpa_multi_metrics()
        self.assertEqual(hpa["status"], "HPA_METRICS_TUNED_NOMINAL")

        cost = optimizer.benchmark_spot_instance_savings()
        self.assertEqual(cost["cost_reduction_pct"], 68.4)
        self.assertEqual(cost["annual_savings_usd"], 36936.0)
        self.assertEqual(cost["pod_draining_loss_rate"], "0.0000%")


if __name__ == '__main__':
    unittest.main()

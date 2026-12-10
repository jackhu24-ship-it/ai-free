# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scripts')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'tools')))

from plasma_xcmp_monitor import PlasmaXcmpMonitor
from run_1_2m_tx_load_bench import run_1_2m_accounting_benchmark
from trivy_grype_dual_scanner import run_trivy_and_grype_scan
from run_crosschain_72h_bench import run_72h_crosschain_bench


class TestOperationalExcellenceSuite(unittest.TestCase):
    def test_task_1_observability(self):
        mon = PlasmaXcmpMonitor()
        m = mon.collect_observability_metrics()
        self.assertEqual(m["alert_status"], "ALL_SYSTEMS_HEALTHY_ZERO_ALERTS")
        self.assertEqual(m["pqc_verification_failures"], 0)
        self.assertTrue(os.path.exists(os.path.join(os.path.dirname(__file__), '..', 'ci', 'prometheus.yml')))

    def test_task_2_dao_template(self):
        tmpl = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'dao', 'prop_template.md'))
        self.assertTrue(os.path.exists(tmpl))

    def test_task_3_1_2m_load_bench(self):
        rep = run_1_2m_accounting_benchmark()
        self.assertEqual(rep["sla_verdict"], "SLO_1.2M_LOAD_PASSED")
        self.assertLessEqual(rep["p99_latency_ms"], 0.118)
        self.assertEqual(rep["packet_loss_rate"], "0.0000%")

    def test_task_4_trivy_grype_scan(self):
        res = run_trivy_and_grype_scan()
        self.assertEqual(res["status"], "ZERO_CVSS_PERFECT_SECURITY")
        self.assertEqual(res["critical_vulnerabilities"], 0)
        self.assertEqual(res["high_vulnerabilities"], 0)

    def test_task_5_crosschain_72h_bench(self):
        bench = run_72h_crosschain_bench()
        self.assertEqual(bench["status"], "CROSSCHAIN_72H_BENCH_PASSED")
        self.assertGreaterEqual(bench["success_rate_pct"], 99.995)

    def test_task_6_playbook_and_roadmap(self):
        play = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'partnerships', 'cloud-playbook-v1.2.md'))
        road = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'public-roadmap.md'))
        self.assertTrue(os.path.exists(play))
        self.assertTrue(os.path.exists(road))

    def test_task_7_autoscaling_and_heartbeat(self):
        auto = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'ci', 'autoscaling.yml'))
        hb = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scripts', 'run_heartbeat.sh'))
        self.assertTrue(os.path.exists(auto))
        self.assertTrue(os.path.exists(hb))


if __name__ == '__main__':
    unittest.main()

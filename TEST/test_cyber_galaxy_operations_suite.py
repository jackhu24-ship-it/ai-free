# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'tools')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scripts')))

from deploy_cyber_galaxy_helm import deploy_cyber_galaxy_stack
from cyber_galaxy_metrics_exporter import CyberGalaxyMetricsExporter
from qstark_contract_security_auditor import QStarkContractSecurityAuditor


class TestCyberGalaxyOperationsSuite(unittest.TestCase):
    def test_helm_deployment_simulation(self):
        log = deploy_cyber_galaxy_stack()
        self.assertEqual(log["status"], "CYBER_GALAXY_STACK_LIVE_AND_VERIFIED")
        self.assertGreaterEqual(log["quantum_gateway"]["measured_throughput_gbps"], 70.0)
        self.assertGreaterEqual(log["quantum_dh_8way_loop"]["measured_tps"], 100000.0)

    def test_prometheus_metrics_exporter(self):
        exporter = CyberGalaxyMetricsExporter()
        txt = exporter.export_metrics_text()
        self.assertIn("quantum_gateway_throughput_gbps 71.45", txt)
        self.assertIn("green_staking_kwh_per_1k_nodes 0.88", txt)
        self.assertIn("qstark_verification_latency_ms 0.42", txt)

    def test_qstark_security_auditor(self):
        auditor = QStarkContractSecurityAuditor()
        res = auditor.audit_qstark_contract()
        self.assertEqual(res["audit_verdict"], "QSTARK_CONTRACT_VERIFIED_SECURE_ZERO_VULNERABILITY")
        self.assertEqual(res["max_cvss_score"], 0.0)

    def test_mkdocs_and_api_docs_exist(self):
        mk = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'mkdocs.yml'))
        api = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'cyber_galaxy_api_reference.md'))
        self.assertTrue(os.path.exists(mk))
        self.assertTrue(os.path.exists(api))


if __name__ == '__main__':
    unittest.main()

# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'tools')))

from e2e_field_trial_pipeline import E2EFieldTrialPipeline
from phase4_e2e_resource_tracker import track_phase4_resource_allocations


class TestE2EFieldTrial(unittest.TestCase):
    def setUp(self):
        self.pipeline = E2EFieldTrialPipeline(enable_anomaly_webhook=True)

    def test_01_embodied_observation_cycle(self):
        res = self.pipeline.run_embodied_observation_cycle("Target_Supernova_SN2026A")
        self.assertEqual(res["status"], "E2E_TRIAL_SUCCESS")
        self.assertTrue(res["source_tx_hash"].startswith("0x"))
        self.assertTrue(res["cross_chain_msg_id"].startswith("0x"))
        self.assertTrue(res["compliance_proof"].startswith("0x"))
        self.assertTrue(res["latency_pass"])
        self.assertLessEqual(res["e2e_latency_ms"], 300.0)
        self.assertLessEqual(res["query_latency_ms"], 200.0)
        self.assertEqual(res["validator_attestation"]["status"], "ATTESTATION_VALIDATED_RE_SIGNED")

    def test_02_phase4_resource_allocations(self):
        alloc = track_phase4_resource_allocations()
        self.assertEqual(alloc["status"], "PHASE_4_PRODUCTION_RESOURCES_LOCKED_100_PERCENT")
        self.assertEqual(alloc["resources"]["Agent_DeepAlgo_小深"]["gpu_hours"], 800)
        self.assertEqual(alloc["resources"]["Agent_Domain_小馬"]["sample_data_size_tb"], 2.0)
        self.assertEqual(alloc["resources"]["Agent_Security_小Ｏ"]["verdict"], "PIA_COMPLIANT_ZERO_PII")
        self.assertTrue(alloc["feature_flags"]["EMERGENCY_SPECTRAL_WEBHOOK_ENABLED"])

    def test_03_gdpr_privacy_compliance_check(self):
        clean_obs = {"target": "M87_Black_Hole", "spectra": [128.5, 450.2]}
        meta = self.pipeline.validate_privacy_and_gdpr_compliance(clean_obs)
        self.assertTrue(meta["gdpr_article_30_ropa_compliant"])
        self.assertTrue(meta["anonymization_verified"])

        # Test PII rejection
        violation_obs = {"user_id": "test_user_123", "email": "test@domain.com"}
        with self.assertRaises(ValueError):
            self.pipeline.validate_privacy_and_gdpr_compliance(violation_obs)

    def test_04_spectral_anomaly_webhook_trigger(self):
        alert_obs = {"spectra_wavelengths_nm": [450.0, 1950.0], "target": "Gamma_Ray_Burst_260830"}
        wh = self.pipeline.trigger_spectral_anomaly_webhook(alert_obs)
        self.assertTrue(wh["webhook_triggered"])
        self.assertEqual(wh["priority_level"], "P1_URGENT")
        self.assertEqual(wh["event_type"], "SPECTRAL_ANOMALY_EMERGENCY_ALERT")

    def test_05_large_scale_stability_batch_24h(self):
        batch_rep = self.pipeline.run_large_scale_stability_batch(iterations=25)
        self.assertEqual(batch_rep["successful_notarizations"], 25)
        self.assertEqual(batch_rep["success_rate_pct"], 100.0)
        self.assertTrue(batch_rep["zero_loss_verified"])
        self.assertLessEqual(batch_rep["average_latency_ms"], 50.0)


if __name__ == '__main__':
    unittest.main()

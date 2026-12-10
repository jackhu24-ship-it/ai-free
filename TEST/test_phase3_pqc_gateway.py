# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'tools')))

from pqc_gateway_contract_engine import PqcGatewayContractEngine
from phase3_pqc_resource_tracker import track_phase3_resource_allocations


class TestPhase3PqcGateway(unittest.TestCase):
    def setUp(self):
        self.engine = PqcGatewayContractEngine(network="mumbai_testnet")

    def test_01_gateway_contract_deployment(self):
        res = self.engine.deploy_gateway_contract()
        self.assertEqual(res["status"], "DEPLOYED_SUCCESS")
        self.assertTrue(res["tx_hash"].startswith("0x"))
        self.assertTrue(res["contract_address"].startswith("0x"))
        self.assertEqual(res["network"], "mumbai_testnet")
        self.assertEqual(res["security_level"], "NIST Level 3 & Level 5")

    def test_02_fips203_ml_kem_latency_and_security(self):
        kem_res = self.engine.execute_fips203_ml_kem_exchange(client_id="Agent_Embodied_DeepAlgo")
        self.assertEqual(kem_res["protocol"], "FIPS_203_ML_KEM_768")
        self.assertTrue(kem_res["shared_secret_established"])
        self.assertTrue(kem_res["latency_pass"])
        self.assertLessEqual(kem_res["latency_ms"], 5.0)
        self.assertEqual(kem_res["security_level"], "NIST Level 3")

    def test_03_fips204_and_fips205_signatures(self):
        payload = {
            "mission": "DeepSpace_Spectroscopy",
            "target": "M31_Andromeda",
            "peak_emission": "H_Alpha_656nm"
        }
        # Test ML-DSA (FIPS 204)
        dsa_res = self.engine.execute_fips204_ml_dsa_sign_and_verify(payload)
        self.assertEqual(dsa_res["protocol"], "FIPS_204_ML_DSA_65")
        self.assertTrue(dsa_res["is_valid"])
        self.assertTrue(dsa_res["latency_pass"])
        self.assertLessEqual(dsa_res["latency_ms"], 10.0)

        # Test SLH-DSA (FIPS 205 Fallback)
        slh_res = self.engine.execute_fips205_slh_dsa_sign_and_verify(payload)
        self.assertEqual(slh_res["protocol"], "FIPS_205_SLH_DSA_128s")
        self.assertTrue(slh_res["is_valid"])
        self.assertTrue(slh_res["latency_pass"])
        self.assertLessEqual(slh_res["latency_ms"], 10.0)

    def test_04_embodied_astronomical_notarization(self):
        obs_sample = {
            "target": "NGC-4038",
            "spectra_peak_nm": 656.28,
            "temperature_k": 45.2,
            "coords": {"ra": "12h01m53s", "dec": "-18d52m10s"},
            "annotation": "Star-Burst Antennae Galaxy Collision"
        }
        rec = self.engine.notarize_embodied_observation(obs_sample, signer_id="Agent_DeepAlgo")
        self.assertEqual(rec["status"], "NOTARIZED_CONFIRMED")
        self.assertTrue(rec["tx_hash"].startswith("0x"))
        self.assertEqual(rec["signer_id"], "Agent_DeepAlgo")
        self.assertIn("pqc_meta", rec)
        self.assertLessEqual(rec["pqc_meta"]["fips203_kem_latency_ms"], 5.0)
        self.assertLessEqual(rec["pqc_meta"]["fips204_dsa_latency_ms"], 10.0)
        self.assertEqual(len(self.engine.notarized_records), 1)

    def test_05_resource_allocations_lock(self):
        alloc = track_phase3_resource_allocations()
        self.assertEqual(alloc["status"], "PHASE_3_RESOURCES_LOCKED_100_PERCENT")
        self.assertEqual(alloc["resources"]["Agent_Coder_小開"]["dev_hours"], 250)
        self.assertEqual(alloc["resources"]["Agent_Security_小Ｏ"]["cvss_target"], "< 4.0")
        self.assertTrue(alloc["resources"]["Agent_Domain_小馬"]["test_vectors_ready"])


if __name__ == '__main__':
    unittest.main()

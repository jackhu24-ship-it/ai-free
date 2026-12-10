# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
from pqc_gateway_contract_engine import PqcGatewayContractEngine


class TestPqcSignature(unittest.TestCase):
    def setUp(self):
        self.engine = PqcGatewayContractEngine()

    def test_ml_dsa_65_signature(self):
        payload = {"spectrum": [656.28, 486.13, 434.05], "flux": 142.5}
        res = self.engine.execute_fips204_ml_dsa_sign_and_verify(payload)
        self.assertEqual(res["protocol"], "FIPS_204_ML_DSA_65")
        self.assertTrue(res["is_valid"])
        self.assertLessEqual(res["latency_ms"], 10.0)
        self.assertEqual(res["security_level"], "NIST Level 3")

    def test_slh_dsa_128s_fallback_signature(self):
        payload = {"temperature_k": 32.4, "alert": False}
        res = self.engine.execute_fips205_slh_dsa_sign_and_verify(payload)
        self.assertEqual(res["protocol"], "FIPS_205_SLH_DSA_128s")
        self.assertTrue(res["is_valid"])
        self.assertLessEqual(res["latency_ms"], 10.0)
        self.assertIn("Level 5", res["security_level"])


if __name__ == '__main__':
    unittest.main()

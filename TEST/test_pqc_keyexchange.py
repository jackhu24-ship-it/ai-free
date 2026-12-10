# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
from pqc_gateway_contract_engine import PqcGatewayContractEngine


class TestPqcKeyExchange(unittest.TestCase):
    def setUp(self):
        self.engine = PqcGatewayContractEngine()

    def test_ml_kem_768_session_exchange(self):
        res = self.engine.execute_fips203_ml_kem_exchange(client_id="Test_Client_01")
        self.assertEqual(res["protocol"], "FIPS_203_ML_KEM_768")
        self.assertTrue(res["shared_secret_established"])
        self.assertLessEqual(res["latency_ms"], 5.0)
        self.assertEqual(res["security_level"], "NIST Level 3")

    def test_ml_kem_multiple_clients(self):
        for i in range(10):
            res = self.engine.execute_fips203_ml_kem_exchange(client_id=f"Client_{i}")
            self.assertTrue(res["shared_secret_established"])
            self.assertLessEqual(res["latency_ms"], 5.0)


if __name__ == '__main__':
    unittest.main()

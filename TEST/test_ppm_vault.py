import unittest
import time
from src.security.ppm_vault import PPMVault

class TestPPMVault(unittest.TestCase):
    def setUp(self):
        self.vault = PPMVault()
        self.test_payload = "TXN_TRANSFER_100_STC_TO_GALAXY_NODE_992"

    def test_01_pq_starks_generation_time(self):
        """Verify that Post-Quantum STARKs signature generates in <= 80ms"""
        result = self.vault.generate_pq_starks_signature(self.test_payload)
        
        self.assertTrue(result["is_quantum_secure"])
        self.assertIn("ML-KEM-1024", result["algorithms_used"])
        self.assertIn("Falcon-1024", result["algorithms_used"])
        
        # Generation time must be <= 80ms
        gen_time = result["generation_time_ms"]
        self.assertLessEqual(gen_time, 80.0, f"Signature took {gen_time}ms, which exceeds 80ms limit")
        print(f"\n[M237 Benchmark] PQ-STARKs Generation Time: {gen_time:.2f} ms")

    def test_02_gas_reduction_target(self):
        """Verify that Gas cost is reduced by at least 40%"""
        base_gas = 100000
        expected_max_gas = int(base_gas * 0.60) # 40% reduction means max 60% remaining
        
        optimized_gas = self.vault.estimate_gas_cost(base_gas)
        self.assertLessEqual(optimized_gas, expected_max_gas)
        print(f"[M237 Benchmark] Gas Reduced from {base_gas} to {optimized_gas} (-{(1 - optimized_gas/base_gas)*100:.1f}%)")

if __name__ == "__main__":
    unittest.main()

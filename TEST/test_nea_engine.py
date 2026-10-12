import unittest
from src.energy.nea_engine import NEAEngine

class TestNEAEngine(unittest.TestCase):
    def setUp(self):
        self.engine = NEAEngine(max_capacity=100000)

    def test_01_eco_mode_activation(self):
        """Verify system enters ECO_MODE during low traffic and saves 90% power"""
        result = self.engine.analyze_and_adjust(current_traffic_tps=2000)
        
        self.assertEqual(result["state"], "ECO_MODE")
        self.assertEqual(result["active_nodes"], 10000) # Only 10% active
        self.assertEqual(result["power_kw"], 500.0)
        
        # Must be lightning fast (adjustment < 0.05ms)
        self.assertLess(result["adjustment_time_ms"], 0.05)
        print(f"\n[M239 Benchmark] NEA Adjustment Time (to ECO): {result['adjustment_time_ms']:.4f} ms")

    def test_02_instant_wake_up(self):
        """Verify system instantly wakes up to HIGH_PERFORMANCE during surges"""
        # First go to sleep
        self.engine.analyze_and_adjust(current_traffic_tps=1000)
        
        # Sudden surge
        result = self.engine.analyze_and_adjust(current_traffic_tps=80000)
        
        self.assertEqual(result["state"], "HIGH_PERFORMANCE")
        self.assertEqual(result["active_nodes"], 100000)
        
        self.assertLess(result["adjustment_time_ms"], 0.05)
        print(f"[M239 Benchmark] NEA Instant Wake Time: {result['adjustment_time_ms']:.4f} ms")

if __name__ == "__main__":
    unittest.main()

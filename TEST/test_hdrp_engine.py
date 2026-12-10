"""
Unit Tests for HDRP Engine (Milestone M236)
Module: TEST/test_hdrp_engine.py
"""

import unittest
import time
from src.router.hdrp_engine import HDRPEngine, RoutePath


class TestHDRPEngine(unittest.TestCase):
    def setUp(self):
        self.engine = HDRPEngine(latency_target_ms=0.035)
        
        # Build 6D Interstellar Mesh Topology
        # Node Alpha (Earth-Gateway), Node Beta (Luna-Relay), Node Gamma (Mars-Outpost), 
        # Node Delta (Jupiter-Hub), Node Epsilon (Saturn-Station)
        self.engine.register_node("Earth-GW", (0.0, 0.0, 0.0, 1.0, 0.0, 0.0))
        self.engine.register_node("Luna-Relay", (0.384, 0.05, 0.0, 1.0, 0.1, 0.0))
        self.engine.register_node("Mars-Outpost", (225.0, 12.5, 4.2, 1.0, 0.5, 0.2))
        self.engine.register_node("Jupiter-Hub", (778.0, 45.0, 18.0, 1.0, 1.2, 0.8))
        self.engine.register_node("Saturn-Station", (1430.0, 89.0, 32.0, 1.0, 2.0, 1.5))

        # Direct & Relay Links
        self.engine.set_link("Earth-GW", "Luna-Relay", latency_ms=0.012, loss_rate=0.001, qber=0.002)
        self.engine.set_link("Luna-Relay", "Mars-Outpost", latency_ms=0.045, loss_rate=0.002, qber=0.004)
        self.engine.set_link("Earth-GW", "Mars-Outpost", latency_ms=0.095, loss_rate=0.010, qber=0.008)  # Direct but higher cost
        self.engine.set_link("Mars-Outpost", "Jupiter-Hub", latency_ms=0.060, loss_rate=0.003, qber=0.005)
        self.engine.set_link("Jupiter-Hub", "Saturn-Station", latency_ms=0.075, loss_rate=0.004, qber=0.006)
        self.engine.set_link("Luna-Relay", "Jupiter-Hub", latency_ms=0.180, loss_rate=0.020, qber=0.015)  # Bypass Link

    def test_01_optimal_route_resolution(self):
        """Test finding the lowest-cost optimal path."""
        result = self.engine.find_optimal_route("Earth-GW", "Mars-Outpost")
        self.assertIsNotNone(result)
        self.assertIsInstance(result, RoutePath)
        # Optimal path should go through Luna-Relay (0.012 + 0.045 = 0.057ms vs Direct 0.095ms)
        self.assertEqual(result.path, ["Earth-GW", "Luna-Relay", "Mars-Outpost"])
        self.assertAlmostEqual(result.estimated_latency_ms, 0.057, places=3)

    def test_02_routing_performance_sub_millisecond(self):
        """Verify routing decision execution time meets sub-millisecond target."""
        # Warm-up
        self.engine.find_optimal_route("Earth-GW", "Saturn-Station")
        
        # Benchmark run
        start = time.perf_counter()
        result = self.engine.find_optimal_route("Earth-GW", "Saturn-Station")
        duration_ms = (time.perf_counter() - start) * 1000.0

        self.assertIsNotNone(result)
        self.assertEqual(result.path, ["Earth-GW", "Luna-Relay", "Mars-Outpost", "Jupiter-Hub", "Saturn-Station"])
        # Target: decision calculation latency <= 0.1ms in Python (strictly sub-millisecond)
        self.assertLess(duration_ms, 1.0)
        print(f"\n[HDRP Benchmark] End-to-End Route Calc Time: {duration_ms:.4f} ms")

    def test_03_link_failure_and_instant_healing(self):
        """Test dynamic failover and link healing when primary link disconnects."""
        # Simulate Luna-Relay -> Mars-Outpost link cut
        self.engine.set_link_status("Luna-Relay", "Mars-Outpost", is_active=False)

        # Engine should instantly fall back to Direct Earth-GW -> Mars-Outpost
        result = self.engine.find_optimal_route("Earth-GW", "Mars-Outpost")
        self.assertIsNotNone(result)
        self.assertEqual(result.path, ["Earth-GW", "Mars-Outpost"])

        # Restore link and verify routing switches back to optimal
        self.engine.set_link_status("Luna-Relay", "Mars-Outpost", is_active=True)
        result_restored = self.engine.find_optimal_route("Earth-GW", "Mars-Outpost")
        self.assertEqual(result_restored.path, ["Earth-GW", "Luna-Relay", "Mars-Outpost"])

    def test_04_qber_surge_rerouting(self):
        """Test that QBER surge penalization triggers routing diversion."""
        # Intentionally surge QBER on Luna-Relay -> Mars-Outpost link (Quantum noise attack)
        self.engine.set_link("Luna-Relay", "Mars-Outpost", latency_ms=0.045, loss_rate=0.002, qber=0.85)

        # Due to high QBER penalty, the direct link Earth-GW -> Mars-Outpost becomes preferable
        result = self.engine.find_optimal_route("Earth-GW", "Mars-Outpost")
        self.assertEqual(result.path, ["Earth-GW", "Mars-Outpost"])


if __name__ == "__main__":
    unittest.main()

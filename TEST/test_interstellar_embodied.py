import unittest
import time
from src.ai.interstellar_embodied import (
    NeuralEnergyArbiter,
    ComputeNodeTelemetry,
    ClusterThermalState,
    SchedulingDecision
)


class TestNeuralEnergyArbiter(unittest.TestCase):
    def setUp(self):
        self.arbiter = NeuralEnergyArbiter(energy_threshold_kwh=0.55, max_scale_latency_s=3.5)

        # Cluster Alpha: Luna High-Density Solar Computing Array (80% Green Energy)
        self.luna_nodes = [
            ComputeNodeTelemetry(
                node_id=f"Luna-Node-{i:02d}",
                active_gpus=8,
                load_ratio=0.65,
                power_draw_kw=3.2,
                green_energy_ratio=0.85,
                thermal_state=ClusterThermalState.WARM_ECO
            )
            for i in range(8)
        ]
        self.arbiter.register_cluster("Luna-Cluster-Alpha", self.luna_nodes)

    def test_01_green_energy_consumption_threshold(self):
        """Verify unit energy consumption meets <= 0.55 kWh/kNode standard."""
        decision = self.arbiter.evaluate_and_schedule("Luna-Cluster-Alpha", incoming_tx_burst=2000)
        self.assertIsInstance(decision, SchedulingDecision)
        self.assertLessEqual(decision.predicted_energy_kwh_per_knode, 0.55)
        self.assertEqual(decision.action_type, "OPTIMIZE_ROUTE")
        print(f"\n[NEA Benchmark] Projected Energy: {decision.predicted_energy_kwh_per_knode:.4f} kWh/kNode")

    def test_02_scale_up_burst_response(self):
        """Verify fast scale-up during heavy incoming transaction bursts."""
        start = time.perf_counter()
        
        # Override setup load to simulate heavy load
        for n in self.luna_nodes:
            n.load_ratio = 0.85
            
        decision = self.arbiter.evaluate_and_schedule("Luna-Cluster-Alpha", incoming_tx_burst=12000)
        duration_ms = (time.perf_counter() - start) * 1000.0

        self.assertEqual(decision.action_type, "SCALE_UP")
        self.assertGreater(decision.allocated_gpus, 64)
        self.assertGreater(decision.scaled_nodes, 0)
        self.assertLess(duration_ms, 3500.0)  # Standard <= 3.5s
        print(f"[NEA Benchmark] Scale-Up Decision Latency: {duration_ms:.4f} ms")

    def test_03_scale_down_eco_mode(self):
        """Verify scale-down into eco saving mode when load is minimal."""
        low_load_nodes = [
            ComputeNodeTelemetry(
                node_id=f"Mars-Node-{i:02d}",
                active_gpus=8,
                load_ratio=0.15,
                power_draw_kw=1.8,
                green_energy_ratio=0.90,
                thermal_state=ClusterThermalState.COLD_IDLE
            )
            for i in range(10)
        ]
        self.arbiter.register_cluster("Mars-Cluster-Beta", low_load_nodes)

        decision = self.arbiter.evaluate_and_schedule("Mars-Cluster-Beta", incoming_tx_burst=100)
        self.assertEqual(decision.action_type, "SCALE_DOWN")
        self.assertLess(decision.scaled_nodes, 0)
        self.assertLess(decision.allocated_gpus, 80)


if __name__ == "__main__":
    unittest.main()

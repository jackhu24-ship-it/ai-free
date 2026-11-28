import tempfile
import unittest
from pathlib import Path
from src.runner import StatelessAntiOverloadRunner
from src.kernels.hysteresis_overload_kernel import VRAMMeltdownError


class TestGate1Closure(unittest.TestCase):
    def test_four_hard_gates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            runner = StatelessAntiOverloadRunner(base / "scratch")

            # Gate 1: Nominal 0-Token Silent Path + 3-Pass ZDR 0.00MB
            res = runner.execute_cycle(
                {"task_id": "T-NOM-01", "requested_modules": ["PG-MOD-48"], "is_deterministic_macro": True, "vram_gb": 14.0},
                base / "audit",
            )
            self.assertEqual(res["staging"]["route"], "SILENT_RUST_0_TOKEN")
            self.assertEqual(res["compute"]["damping_scalar"], 1.0)
            self.assertEqual(res["receipt"]["zdr_residual_mb"], 0.00)

            # Gate 2: Reject > 2 Concurrent Modules Mount
            with self.assertRaises(ValueError):
                runner.execute_cycle({"task_id": "T-OVF-02", "requested_modules": ["M1", "M2", "M3"]}, base / "audit")

            # Gate 3: 50.0 GB VRAM Hard Meltdown Breaker
            with self.assertRaises(VRAMMeltdownError):
                runner.execute_cycle({"task_id": "T-VRAM-03", "vram_gb": 50.8}, base / "audit")

            # Gate 4: Sub-threshold VRAM >= 46GB triggers 1.35x Damping
            damped_res = runner.execute_cycle(
                {"task_id": "T-DAMP-04", "requested_modules": ["PG-MOD-48"], "vram_gb": 46.5, "retry_loop": 0, "raw_pressure": 0.54},
                base / "audit",
            )
            self.assertEqual(damped_res["compute"]["damping_applied"], True)
            self.assertEqual(damped_res["compute"]["damping_scalar"], 1.35)
            self.assertAlmostEqual(damped_res["compute"]["stabilized_pressure"], 0.54 / 1.35, places=5)


if __name__ == "__main__":
    unittest.main(verbosity=2)

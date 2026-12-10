import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from world_model_anchor_engine import (
    EmbodiedWorldModelAnchor,
    IngressValidationError,
    VramCircuitBreakerError,
)


class TestEmbodiedWorldModelAnchor(unittest.TestCase):
    def setUp(self) -> None:
        self.anchor = EmbodiedWorldModelAnchor(max_step_residual=0.5)

    def test_normal_and_damped_drift(self) -> None:
        r_ok = self.anchor.anchor_step([0.0, 0.0, 0.0], [0.1, 0.1, 0.1])
        self.assertFalse(r_ok.damping_triggered)
        self.assertTrue(r_ok.zdr_zero_verified)

        r_drift = self.anchor.anchor_step([0.0, 0.0, 0.0], [10.0, 0.0, 0.0])
        self.assertTrue(r_drift.damping_triggered)
        self.assertLessEqual(r_drift.final_residual, 0.5 + 1e-6)
        self.assertTrue(r_drift.zdr_zero_verified)

    def test_nan_and_vram_guards(self) -> None:
        with self.assertRaises(IngressValidationError):
            self.anchor.anchor_step([0.0, 1.0], [math.nan, 1.0])
        with self.assertRaises(VramCircuitBreakerError):
            self.anchor.anchor_step([0.0, 1.0], [0.1, 1.0], current_vram_gb=51.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)

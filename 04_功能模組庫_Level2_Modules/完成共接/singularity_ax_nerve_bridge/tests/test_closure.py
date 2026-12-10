import tempfile
import unittest
from pathlib import Path
from src.runner import SingularityAXBridgeRunner
from src.kernels.ax_nerve_kernel import DestructiveUIBlockedError, VRAMHardFuseError


class TestGate1Closure(unittest.TestCase):
    def test_zero_token_macro_and_zdr(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            runner = SingularityAXBridgeRunner(p / "s")
            step = [{"app_id": "CAD_APP", "action_id": "EXPORT_STEP", "name": "Export STEP", "ax_path": "/win/btn_export"}]

            # 1st pass learns signature (64 tokens)
            r1 = runner.execute_atomic_dag("T1", ["PG-MOD-49", "PG-MOD-50"], step, 14.0, p / "a")
            self.assertEqual(r1["receipt"]["distilled"]["total_tokens"], 64)

            # 2nd pass hits 0-Token Rust Macro (0 tokens)
            r2 = runner.execute_atomic_dag("T2", ["PG-MOD-49", "PG-MOD-50"], step, 14.0, p / "a")
            self.assertEqual(r2["receipt"]["distilled"]["total_tokens"], 0)
            self.assertEqual(r2["receipt"]["zdr_residual_mb"], 0.00)

    def test_destructive_and_vram_fuses(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            runner = SingularityAXBridgeRunner(p / "s")
            with self.assertRaises(DestructiveUIBlockedError):
                runner.execute_atomic_dag("T-DEL", ["PG-MOD-50"], [{"app_id": "OS", "action_id": "D1", "name": "Format Disk C"}], 12.0, p / "a")
            with self.assertRaises(VRAMHardFuseError):
                runner.execute_atomic_dag("T-VRAM", ["PG-MOD-50"], [{"app_id": "OS", "action_id": "N1", "name": "Click OK"}], 51.2, p / "a")


if __name__ == "__main__":
    unittest.main(verbosity=2)

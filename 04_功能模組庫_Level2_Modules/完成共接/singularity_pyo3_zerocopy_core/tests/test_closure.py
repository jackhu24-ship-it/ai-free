import tempfile
import unittest
from pathlib import Path
from src.runner import SingularityPyO3Runner
from src.kernels.pyo3_zerocopy_bridge import PyO3VRAMMeltdownError


class TestGate1Closure(unittest.TestCase):
    def test_zerocopy_and_volatile_zdr(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            runner = SingularityPyO3Runner(p / "s")
            rec = runner.run_zerocopy_cycle("PYO3-01", b"\xE0" * 4096, vram_gb=12.0, step_ratio=0.33, audit_dir=p / "a")
            self.assertTrue(rec["compute"]["damped"])
            self.assertEqual(rec["zdr_residual_mb"], 0.00)

    def test_50gb_vram_breaker(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            runner = SingularityPyO3Runner(p / "s")
            with self.assertRaises(PyO3VRAMMeltdownError):
                runner.run_zerocopy_cycle("PYO3-TRIP", b"\x10" * 512, vram_gb=50.5, step_ratio=0.10, audit_dir=p / "a")


if __name__ == "__main__":
    unittest.main(verbosity=2)

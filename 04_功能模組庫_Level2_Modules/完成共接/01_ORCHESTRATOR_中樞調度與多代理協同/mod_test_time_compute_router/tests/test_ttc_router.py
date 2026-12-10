import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from ttc_router_engine import TestTimeComputeRouter, VramCircuitBreakerError


class TestTTCRouter(unittest.TestCase):
    def setUp(self) -> None:
        self.router = TestTimeComputeRouter()

    def test_fast_and_deep_lanes(self) -> None:
        fast = self.router.route("ping", complexity_hint=0.05)
        self.assertEqual(fast.lane, "FAST_PATH")
        self.assertEqual(fast.beam_width, 1)
        self.assertTrue(fast.zdr_zero_verified)

        deep = self.router.route(
            "Verify ISO-26262 ASIL-D FMEDA multi-objective optimization under non-linear Lyapunov constraints 0123456789!@#",
            complexity_hint=0.95,
        )
        self.assertEqual(deep.lane, "DEEP_MCTS")
        self.assertGreater(deep.beam_width, fast.beam_width)
        self.assertLessEqual(deep.damped_budget_tokens, 8192)
        self.assertTrue(deep.zdr_zero_verified)

    def test_vram_fuse(self) -> None:
        with self.assertRaises(VramCircuitBreakerError):
            self.router.route("hello", complexity_hint=0.5, current_vram_gb=50.1)


if __name__ == "__main__":
    unittest.main(verbosity=2)

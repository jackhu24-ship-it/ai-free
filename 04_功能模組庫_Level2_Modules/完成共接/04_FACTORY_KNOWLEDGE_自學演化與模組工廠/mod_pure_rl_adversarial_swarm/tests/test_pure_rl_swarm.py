import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from pure_rl_swarm_engine import PureRlAdversarialSwarm, VramCircuitBreakerError


class TestPureRlAdversarialSwarm(unittest.TestCase):
    def test_defense_improves_monotonically_and_zdr(self) -> None:
        swarm = PureRlAdversarialSwarm()
        attacks = [
            [1.0, 0.2, 0.5, 0.1],
            [0.8, 0.6, 0.3, 0.4],
            [0.9, 0.4, 0.7, 0.2],
            [0.5, 0.9, 0.4, 0.6],
        ]
        rep = swarm.train(attacks, epochs=30)
        self.assertGreater(rep.final_defense_rate, rep.initial_defense_rate + 0.25)
        self.assertTrue(rep.zdr_zero_verified)

    def test_vram_fuse(self) -> None:
        swarm = PureRlAdversarialSwarm()
        with self.assertRaises(VramCircuitBreakerError):
            swarm.train([[1.0, 0.5]], epochs=5, current_vram_gb=50.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)

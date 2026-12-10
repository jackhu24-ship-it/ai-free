# -*- coding: utf-8 -*-
import sys
import unittest
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.runner import GlobalMacroIntegrationRunner


class TestGlobalMacroIntegrationClosure(unittest.TestCase):
    def setUp(self):
        self.runner = GlobalMacroIntegrationRunner()
        self.pts = np.zeros((2, 4, 8, 3), dtype=np.float32)
        self.poses = np.broadcast_to(np.eye(4, dtype=np.float32), (2, 4, 4, 4)).copy()

    def test_gate1_loop1_zero_copy_and_critic_window(self):
        res = self.runner.execute_cycle(self.pts, self.poses, simulated_vram_gb=14.0, progress_ratio=0.50)
        self.assertTrue(res["loop1"]["zero_copy_verified"])
        self.assertTrue(res["loop1"]["critic_window_active"])
        self.assertEqual(res["loop2"]["mode"], "NOMINAL_TRACKING")

    def test_gate2_loop2_divergence_irq_and_escape_cone(self):
        bad_poses = self.poses.copy()
        bad_poses[:, 1, 0, 0] = -1.0
        bad_poses[:, 1, 1, 1] = -1.0
        res = self.runner.execute_cycle(self.pts, bad_poses, simulated_vram_gb=18.0, progress_ratio=0.45)
        self.assertTrue(res["loop2"]["irq_triggered"])
        self.assertTrue(res["loop2"]["bypass_high_level_loop"])
        self.assertEqual(res["loop2"]["mode"], "EMERGENCY_ESCAPE_CONE")
        self.assertEqual(res["loop2"]["canfd_dlc"], 64)
        self.assertAlmostEqual(res["loop2"]["damping_scalar"], 1.35, places=2)

    def test_gate3_asil_d_50gb_vram_meltdown(self):
        with self.assertRaises(SystemError):
            self.runner.execute_cycle(self.pts, self.poses, simulated_vram_gb=54.2, progress_ratio=0.50)

    def test_gate4_loop3_synaptic_lora_and_2pass_zdr(self):
        trajectories = [
            {"residual_e": 0.02, "damping_scalar": 1.0, "irq_triggered": False, "vram_gb": 12.0},
            {"residual_e": 0.65, "damping_scalar": 1.35, "irq_triggered": True, "vram_gb": 20.0},
        ]
        lora_res = self.runner.loop3.solidify(trajectories, epochs=40)
        self.assertLess(lora_res["final_loss"], lora_res["initial_loss"])
        self.assertGreaterEqual(lora_res["prompt_reduction_ratio"], 0.85)
        self.assertEqual(self.runner._two_pass_zdr(), 0.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)

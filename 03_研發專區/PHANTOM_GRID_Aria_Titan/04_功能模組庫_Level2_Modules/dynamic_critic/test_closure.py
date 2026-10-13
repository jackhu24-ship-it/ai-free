# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Dynamic Physics Critic Unit Closure Test (test_closure.py)
模組代號：PG-MOD-04-CRITIC (Step 3 單元閉環驗收)
"""

import sys
import unittest
from pathlib import Path

# 加入模組路徑
current_dir = Path(__file__).resolve().parent
if str(current_dir.parent) not in sys.path:
    sys.path.insert(0, str(current_dir.parent))

from dynamic_critic.critic_engine import DynamicCriticEngine
from dynamic_critic.runner import DynamicCriticRunner, VRAM_HARD_CEILING_GB


class TestDynamicCriticClosure(unittest.TestCase):
    """PG-MOD-04 閉環驗收測試套件"""

    def setUp(self):
        self.engine = DynamicCriticEngine()
        self.runner = DynamicCriticRunner()

    def test_01_quaternion_normalization(self):
        """斷言一：非單位四元數自動正則化"""
        degraded_quat = [0.0, 0.0, 0.0, 2.0]
        sanitized = self.engine.normalize_quaternion(degraded_quat)
        is_valid, norm = self.engine.verify_quaternion(sanitized)
        self.assertTrue(is_valid, f"正則化後範數異常: {norm}")
        self.assertAlmostEqual(norm, 1.0, places=4)

    def test_02_photometric_drift_and_damping_fsm(self):
        """斷言二：1.35x 剛性阻尼與連續 3 幀 FREEZE 狀態機轉換"""
        valid_quat = [0.0, 0.0, 0.0, 1.0]
        base_feat = [1.0] * 32

        # 1. 正常巡航 (Nominal)
        res1 = self.runner.step(valid_quat, base_feat, base_feat, vram_usage_gb=40.0)
        self.assertEqual(res1["phase3"]["fsm_state"], "NOMINAL")
        self.assertEqual(res1["phase3"]["damping_factor"], 1.0)

        # 2. 注入漂移 (0.08 < e <= 0.15) 觸發 1.35x 阻尼
        drift_feat_l1 = [1.10] * 32
        res2 = self.runner.step(valid_quat, drift_feat_l1, base_feat, vram_usage_gb=42.0)
        self.assertEqual(res2["phase3"]["fsm_state"], "DAMP_L1")
        self.assertEqual(res2["phase3"]["damping_factor"], 1.35)

        # 3. 連續漂移幀累加觸發 FREEZE (Frame 2 & Frame 3)
        drift_feat_l2 = [1.25] * 32
        self.runner.step(valid_quat, drift_feat_l2, base_feat, vram_usage_gb=42.0)
        res4 = self.runner.step(valid_quat, drift_feat_l2, base_feat, vram_usage_gb=42.0)
        self.assertEqual(res4["phase3"]["fsm_state"], "FREEZE")
        self.assertEqual(res4["phase3"]["damping_factor"], 2.5)

    def test_03_vram_circuit_breaker(self):
        """斷言三：顯存超過 50.0 GB 硬熔斷"""
        valid_quat = [0.0, 0.0, 0.0, 1.0]
        base_feat = [1.0] * 32
        with self.assertRaises(MemoryError):
            self.runner.step(valid_quat, base_feat, base_feat, vram_usage_gb=51.2)

    def test_04_zdr_and_audit_receipt(self):
        """斷言四：ZDR 物理銷毀與 SHA-256 收執簽發"""
        valid_quat = [0.0, 0.0, 0.0, 1.0]
        base_feat = [1.0] * 32
        res = self.runner.step(valid_quat, base_feat, base_feat, vram_usage_gb=42.0)
        p4 = res["phase4"]
        self.assertEqual(p4["zdr_residual_mb"], 0.00)
        self.assertEqual(p4["status"], "APPROVED")
        self.assertEqual(len(p4["audit_receipt"]), 64)


if __name__ == "__main__":
    unittest.main()
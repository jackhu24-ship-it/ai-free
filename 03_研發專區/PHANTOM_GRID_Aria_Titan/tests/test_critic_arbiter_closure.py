# -*- coding: utf-8 -*-
"""
==============================================================================
PHANTOM GRID :: MODULE 3 - CRITIC & ARBITER CLOSURE TESTS
==============================================================================
檔案路徑: tests/test_critic_arbiter_closure.py
所屬單位: 第三辦公室 (落地模組工廠／無限 Token 苦工製造廠)
測試目標:
  驗證 PhantomDynamicCriticArbiter 的批判評估與自適應阻尼閉環：
  1. test_smooth_denoising_passed:
     - 平滑連續位姿，Critic Score < 0.2，阻尼 = 1.0，NORMAL
  2. test_jitter_adaptive_damping_intervention:
     - 中度抖動注入，0.2 <= Critic Score <= 0.7，阻尼 1.0x~2.0x 介入平滑
  3. test_extreme_divergence_emergency_brake:
     - 極端發散/穿透注入，Critic Score > 0.7，EMERGENCY_BRAKE 熔斷隔離
  4. test_evaluation_latency_under_3ms:
     - 連續 100 次高頻評估，斷言延遲嚴格 < 3.0 ms
  5. test_zdr_buffer_sanitization:
     - ZDR 暫存清零確證
==============================================================================
"""

import os
import sys
import unittest
import numpy as np

# 自動將專案根目錄加入模組搜索路徑
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from modules.arbiter.dynamic_critic_arbiter import (
    PhantomDynamicCriticArbiter,
    DynamicCriticResult,
    HAS_TORCH
)

if HAS_TORCH:
    import torch


class TestCriticArbiterClosure(unittest.TestCase):
    """
    動態物理批判 Agent 與自適應阻尼仲裁器工程閉環驗證套件
    """

    def setUp(self):
        np.random.seed(42)
        self.arbiter = PhantomDynamicCriticArbiter(
            normal_threshold=0.20,
            brake_threshold=0.70,
            max_latency_ms=3.0,
            sanitize_buffers=True
        )

        # 構造平滑 SE(3) 初始位姿 (4x4 齊次矩陣)
        self.base_pose = np.eye(4, dtype=np.float64)
        self.base_pose[:3, 3] = [1.0, 2.0, 3.0]

    def test_smooth_denoising_passed(self):
        """1. 平滑去噪通過：微小連續變化，Critic Score < 0.2，阻尼 = 1.0，延遲 < 3ms"""
        # 微小微米級位移
        curr_pose = self.base_pose.copy()
        curr_pose[:3, 3] += [0.002, 0.001, -0.001]
        prev_pose = self.base_pose.copy()

        res = self.arbiter.arbitrate(
            current_pose=curr_pose,
            prev_pose=prev_pose,
            penetration_depth=0.0
        )

        self.assertIsInstance(res, DynamicCriticResult)
        self.assertEqual(res.action, "NORMAL")
        self.assertEqual(res.status, "CRITIC_NORMAL_PASS")
        self.assertLess(
            res.critic_score,
            0.20,
            f"平滑位姿之批判分數應 < 0.20，實得: {res.critic_score}"
        )
        self.assertEqual(res.damping_factor, 1.0)
        self.assertFalse(res.emergency_brake_triggered)
        self.assertLess(
            res.latency_ms,
            3.0,
            f"評估延遲超出 3.0 ms 門檻！實得: {res.latency_ms} ms"
        )

    def test_jitter_adaptive_damping_intervention(self):
        """2. 抖動阻尼介入：中度位姿擾動，0.2 <= Critic Score <= 0.7，自適應阻尼 1.0x~2.0x"""
        # 注入中度位姿抖動
        curr_pose = self.base_pose.copy()
        curr_pose[:3, 3] += [0.15, 0.12, -0.10]
        # 輕度旋轉抖動 (約 0.10 rad)
        th = 0.10
        R_jitter = np.array([
            [np.cos(th), -np.sin(th), 0],
            [np.sin(th), np.cos(th), 0],
            [0, 0, 1]
        ])
        curr_pose[:3, :3] = R_jitter
        prev_pose = self.base_pose.copy()

        res = self.arbiter.arbitrate(
            current_pose=curr_pose,
            prev_pose=prev_pose,
            penetration_depth=0.08
        )

        self.assertEqual(res.action, "DAMPED")
        self.assertEqual(res.status, "CRITIC_DAMPED_INTERVENTION_APPLIED")
        self.assertGreaterEqual(
            res.critic_score,
            0.20,
            f"抖動位姿之批判分數應 >= 0.20，實得: {res.critic_score}"
        )
        self.assertLessEqual(
            res.critic_score,
            0.70,
            f"中度抖動位姿之批判分數應 <= 0.70，實得: {res.critic_score}"
        )
        self.assertGreater(res.damping_factor, 1.0)
        self.assertLessEqual(res.damping_factor, 2.0)
        self.assertFalse(res.emergency_brake_triggered)
        # 驗證調節後位姿平移量小於原始抖動位移
        reg_t = res.regulated_pose[0, :3, 3] if res.regulated_pose.ndim == 3 else res.regulated_pose[:3, 3]
        orig_disp = np.linalg.norm(curr_pose[:3, 3] - prev_pose[:3, 3])
        damped_disp = np.linalg.norm(reg_t - prev_pose[:3, 3])
        self.assertLess(damped_disp, orig_disp, "阻尼介入後位移量未被成功平滑抑制！")

    def test_extreme_divergence_emergency_brake(self):
        """3. 極端發散熔斷：大幅度失真或穿透注入，Critic Score > 0.7，EMERGENCY_BRAKE 熔斷"""
        # 注入巨大幅度位移與穿透
        curr_pose = self.base_pose.copy()
        curr_pose[:3, 3] += [1.5, 2.0, -1.8]
        th = 0.8
        curr_pose[:3, :3] = np.array([
            [np.cos(th), -np.sin(th), 0],
            [np.sin(th), np.cos(th), 0],
            [0, 0, 1]
        ])
        prev_pose = self.base_pose.copy()

        res = self.arbiter.arbitrate(
            current_pose=curr_pose,
            prev_pose=prev_pose,
            penetration_depth=0.60  # 嚴重穿透
        )

        self.assertEqual(res.action, "EMERGENCY_BRAKE")
        self.assertEqual(res.status, "EMERGENCY_BRAKE_TRIGGERED_CRITIC_HIGH")
        self.assertTrue(res.emergency_brake_triggered)
        self.assertGreater(
            res.critic_score,
            0.70,
            f"極端發散之批判分數應 > 0.70，實得: {res.critic_score}"
        )
        self.assertEqual(res.damping_factor, 2.0)
        # 驗證位姿回滾至前一幀安全位姿
        reg_t = res.regulated_pose[0, :3, 3] if res.regulated_pose.ndim == 3 else res.regulated_pose[:3, 3]
        np.testing.assert_allclose(reg_t, prev_pose[:3, 3], err_msg="緊急煞車狀態下位姿未回滾至前一安全位姿！")

    def test_evaluation_latency_under_3ms(self):
        """4. 評估延遲基準：連續 100 次高頻評估，平均與最大延遲均 < 3.0 ms"""
        latencies = []
        curr_pose = self.base_pose.copy()
        prev_pose = self.base_pose.copy()

        for _ in range(100):
            res = self.arbiter.arbitrate(
                current_pose=curr_pose,
                prev_pose=prev_pose,
                penetration_depth=0.02
            )
            latencies.append(res.latency_ms)

        avg_lat = float(np.mean(latencies))
        max_lat = float(np.max(latencies))

        self.assertLess(
            avg_lat,
            3.0,
            f"平均批判評估延遲必須 < 3.0 ms，實得: {avg_lat:.4f} ms"
        )
        self.assertLess(
            max_lat,
            3.0,
            f"最大批判評估延遲必須 < 3.0 ms，實得: {max_lat:.4f} ms"
        )

    def test_zdr_buffer_sanitization(self):
        """5. ZDR 緩衝區清零驗證"""
        curr_pose = self.base_pose.copy()
        prev_pose = self.base_pose.copy()

        res = self.arbiter.arbitrate(current_pose=curr_pose, prev_pose=prev_pose)
        self.assertTrue(res.zdr_sanitized)
        self.assertEqual(len(self.arbiter._staged_buffers), 0)


if __name__ == "__main__":
    unittest.main()

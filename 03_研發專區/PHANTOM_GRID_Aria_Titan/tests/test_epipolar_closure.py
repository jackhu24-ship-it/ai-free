# -*- coding: utf-8 -*-
"""
==============================================================================
PHANTOM GRID :: MODULE B - EPIPOLAR CLOSURE TESTS
==============================================================================
檔案路徑: tests/test_epipolar_closure.py
所屬單位: 第三辦公室 (落地模組工廠／無限 Token 苦工製造廠)
測試目標:
  驗證 PhantomEpipolarGeodesicFuser 的幾何一致性與防 MEV 夾擊閉環：
  1. test_ideal_epipolar_geometry:
     - 理想雙目幾何投影點對
     - 斷言 mev_attack_detected == False, zdr_sanitized == True, max_epipolar_error <= 0.08
  2. test_mev_tampering_detection:
     - 惡意夾擊/滑點座標偽造注入
     - 斷言 mev_attack_detected == True, geometric_proof == "0x00000000_TAMPER_DETECTED"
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

from modules.fusion.epipolar_geodesic import PhantomEpipolarGeodesicFuser


class TestEpipolarClosure(unittest.TestCase):
    """
    對極幾何與測地曲率融合算子工程閉環驗證套件
    """

    def setUp(self):
        np.random.seed(42)
        self.num_points = 64
        # 構造相機 1 前方合法 3D 空間點雲 (Z > 0)
        self.P1 = np.random.uniform(-1.0, 1.0, size=(self.num_points, 3))
        self.P1[:, 2] = np.random.uniform(2.0, 5.0, size=self.num_points)
        # 歸一化相機坐標 x1 [N, 3] (齊次坐標)
        self.x1 = self.P1 / self.P1[:, 2:3]

        # 構造剛體外參旋轉與平移 (SO(3) x R^3)
        theta = 0.06
        self.R = np.array([
            [np.cos(theta), 0.0, np.sin(theta)],
            [0.0, 1.0, 0.0],
            [-np.sin(theta), 0.0, np.cos(theta)]
        ], dtype=np.float64)
        self.t = np.array([0.2, 0.1, 0.05], dtype=np.float64)

        # 投影至相機 2: P2 = R P1 + t
        self.P2 = (self.R @ self.P1.T).T + self.t
        self.x2 = self.P2 / self.P2[:, 2:3]

        self.fuser = PhantomEpipolarGeodesicFuser(
            mev_threshold=0.08,
            alpha_geodesic=0.01,
            sanitize_buffers=True
        )

    def test_ideal_epipolar_geometry(self):
        """
        驗證理想剛體幾何一致性：無 MEV 夾擊、殘差 <= 0.08 且 ZDR 清零生效
        """
        result = self.fuser.evaluate_constraint(
            x1=self.x1,
            x2=self.x2,
            R=self.R,
            t=self.t,
            zero_inputs=False
        )

        self.assertFalse(
            result.mev_attack_detected,
            f"理想外參下不應判定為 MEV 攻擊: max_error={result.max_epipolar_error}"
        )
        self.assertTrue(
            result.zdr_sanitized,
            "Phase 4 治理應確保 ZDR 暫存清零生效"
        )
        self.assertLessEqual(
            result.max_epipolar_error,
            0.08,
            f"理想外參對極殘差應小於等於 0.08，實得: {result.max_epipolar_error}"
        )
        self.assertIn("_GEOMETRIC_VALID", result.geometric_proof)
        self.assertEqual(result.status, "GEOMETRIC_INVARIANT_PRESERVED")
        self.assertGreaterEqual(result.latency_ms, 0.0)

    def test_mev_tampering_detection(self):
        """
        驗證惡意狀態扭曲注入：正確捕獲 MEV 攻擊並標記 0x00000000_TAMPER_DETECTED
        """
        # 注入惡意滑點或重排序座標偏移 (+0.5 在 Y 軸)
        x2_tampered = self.x2.copy()
        x2_tampered[:, 1] += 0.5

        result = self.fuser.evaluate_constraint(
            x1=self.x1,
            x2=x2_tampered,
            R=self.R,
            t=self.t,
            zero_inputs=False
        )

        self.assertTrue(
            result.mev_attack_detected,
            f"篡改點對應被正確判定為 MEV 攻擊: max_error={result.max_epipolar_error}"
        )
        self.assertEqual(
            result.geometric_proof,
            "0x00000000_TAMPER_DETECTED",
            f"篡改幾何存證應為 0x00000000_TAMPER_DETECTED，實得: {result.geometric_proof}"
        )
        self.assertGreater(
            result.max_epipolar_error,
            0.08,
            f"篡改殘差應大於 0.08，實得: {result.max_epipolar_error}"
        )
        self.assertEqual(result.status, "MEV_ATTACK_DETECTED_EPIPOLAR_VIOLATION")


if __name__ == "__main__":
    unittest.main()

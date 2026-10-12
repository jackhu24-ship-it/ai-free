# -*- coding: utf-8 -*-
"""
PHANToM GRID :: 第三辦公室 測地曲率雙軌核心驗收測試
模組: tests/test_geodesic_kernel.py
職責: 驗證 Phase 1 Ingress 閘門、Phase 2 Staging 緩衝、Phase 3 雙軌計算、Phase 4 ZDR 物理清零
"""

import os
import sys
import unittest
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
sys.path.insert(0, os.path.join(BASE_DIR, "modules", "geodesic"))

from modules.geodesic.triton_kernel import PhantomTritonGeodesicRunner

class TestGeodesicKernel(unittest.TestCase):
    def setUp(self):
        self.runner = PhantomTritonGeodesicRunner()

    def test_nominal_forward(self):
        """正常 (B=4, 4, 4) 坐標計算與輸出契約驗證"""
        coords = np.random.randn(4, 4, 4).astype(np.float32)
        res = self.runner.forward(coords)
        
        # 驗證輸出形狀與契約
        self.assertEqual(res["curvature"].shape, (4, 1))
        self.assertTrue(res["proof_hash"].startswith("0x"))
        self.assertEqual(len(res["proof_hash"]), 10)  # 0x + 8 hex digits
        
        # 驗證 ZDR 物理清零已生效
        self.assertTrue(res["zdr_verified"])

    def test_nan_inf_degradation(self):
        """注入 NaN 與 Inf 異常時，自動退化為單位時空度量陣列"""
        coords = np.random.randn(2, 4, 4).astype(np.float32)
        coords[0, 1, 1] = np.nan
        coords[1, 2, 2] = np.inf
        
        res = self.runner.forward(coords)
        # 確保無崩潰，產出合法曲率
        self.assertEqual(res["curvature"].shape, (2, 1))
        self.assertFalse(np.isnan(res["curvature"]).any())
        self.assertFalse(np.isinf(res["curvature"]).any())
        self.assertTrue(res["zdr_verified"])

    def test_invalid_shape_rejection(self):
        """維度不符 (B, 3, 3) 應拒收並拋出 ValueError"""
        bad_coords = np.random.randn(2, 3, 3).astype(np.float32)
        with self.assertRaises(ValueError):
            self.runner.forward(bad_coords)

    def test_zdr_zero_trace(self):
        """驗證 Phase 4 中介張量 100% 物理就地歸零"""
        coords = np.ones((3, 4, 4), dtype=np.float32)
        res = self.runner.forward(coords)
        self.assertTrue(res["zdr_verified"])
        self.assertEqual(np.sum(coords), 0.0)

if __name__ == "__main__":
    unittest.main()

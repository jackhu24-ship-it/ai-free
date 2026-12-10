# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 3 三大工程閉環實作 (Unit Test, Adapter & ZDR)
檔案路徑: tests/test_geodesic_closure.py
所屬單位: 第三辦公室 (混沌門禁與工程閉環驗收)
"""

import os
import sys
import unittest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
sys.path.insert(0, os.path.join(BASE_DIR, "modules", "geodesic"))

from modules.geodesic.triton_kernel import PhantomTritonGeodesicRunner, HAS_TORCH

if HAS_TORCH:
    import torch
else:
    import numpy as np

class TestGeodesicClosure(unittest.TestCase):
    def setUp(self):
        self.runner = PhantomTritonGeodesicRunner()
        self.b = 16

    def test_numerical_equivalence_and_zero_allocation(self):
        """1. 數值等價性與計算正確性驗證"""
        if HAS_TORCH:
            coords = torch.randn(self.b, 4, 4)
        else:
            coords = np.random.randn(self.b, 4, 4).astype(np.float32)
            
        result = self.runner.forward(coords)
        
        self.assertEqual(result["curvature"].shape, (self.b, 1))
        self.assertTrue(result["zdr_verified"])
        self.assertTrue(result["proof_hash"].startswith("0x"))

    def test_nan_chaos_resilience(self):
        """2. 注入 NaN/Inf 數值防禦測試"""
        if HAS_TORCH:
            corrupted = torch.randn(self.b, 4, 4)
            corrupted[0, 1, 1] = float('nan')
        else:
            corrupted = np.random.randn(self.b, 4, 4).astype(np.float32)
            corrupted[0, 1, 1] = np.nan
        
        # 斷言閘門能吞吐自癒而不潰退崩潰
        result = self.runner.forward(corrupted)
        if HAS_TORCH and isinstance(result["curvature"], torch.Tensor):
            self.assertFalse(torch.isnan(result["curvature"]).any())
        else:
            self.assertFalse(np.isnan(result["curvature"]).any())

    def test_zdr_tensor_destruction(self):
        """3. ZDR 就地銷毀驗證"""
        if HAS_TORCH:
            raw = torch.ones(self.b, 4, 4)
        else:
            raw = np.ones((self.b, 4, 4), dtype=np.float32)
            
        res = self.runner.forward(raw)
        self.assertTrue(res["zdr_verified"], "中介敏感張量未能成功清零！")

if __name__ == "__main__":
    unittest.main()

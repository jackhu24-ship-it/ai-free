# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: MODULE A CLOSURE TESTS
模組: tests/test_dual_stream_closure.py
所屬單位: 第三辦公室 (落地模組工廠／無限 Token 苦工製造廠)
測試目標:
  1. test_dual_stream_execution_and_overhead: 開銷 <= 5.0 μs 斷言、SLA 通過、ZDR 清除判定
  2. test_zdr_payload_destruction: 載荷清零覆核，斷言 sum() == 0.0
"""

import os
import sys
import unittest
import numpy as np

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from modules.scheduler.nccl_dual_stream import PhantomNCCLDualStreamScheduler, HAS_TORCH

if HAS_TORCH:
    import torch


class TestDualStreamClosure(unittest.TestCase):
    def setUp(self):
        self.scheduler = PhantomNCCLDualStreamScheduler(world_size=4, sla_threshold_ms=10.0)

    def test_dual_stream_execution_and_overhead(self):
        """1. 雙流執行、調度開銷 (<= 5.0 μs)、SLA 達標與 ZDR 清除驗證"""
        res = self.scheduler.dispatch()

        self.assertEqual(res["status"], "STREAM_SUCCESS_COMPLETED")
        self.assertTrue(res["sla_passed"], f"SLA 延遲超標: {res['latencies']['total_ms']} ms")
        self.assertLessEqual(res["overhead_us"], 5.0, f"調度開銷超過 5.0 μs: {res['overhead_us']} μs")
        self.assertTrue(res["zdr_sanitized"], "ZDR 就地物理清零未通過")
        self.assertTrue(res["event_synced"], "雙流事件同步未完成")

    def test_zdr_payload_destruction(self):
        """2. 載荷清零覆核，斷言 sum() == 0.0 (敏感特徵零洩漏)"""
        # 測試 NumPy 載荷
        raw_np = np.ones((16, 4, 4), dtype=np.float32) * 42.0
        self.assertGreater(float(np.sum(raw_np)), 0.0)

        res_np = self.scheduler.dispatch(raw_np)
        self.assertTrue(res_np["zdr_sanitized"])
        self.assertEqual(float(np.sum(raw_np)), 0.0, "原始 NumPy 載荷未被清零！")
        self.assertEqual(res_np["zdr_payload_sum"], 0.0, "ZDR 審計總和非零！")

        # 若環境有 PyTorch 則同時驗證 Tensor 載荷
        if HAS_TORCH:
            raw_torch = torch.ones(16, 4, 4, dtype=torch.float32) * 99.0
            self.assertGreater(raw_torch.sum().item(), 0.0)
            res_torch = self.scheduler.dispatch(raw_torch)
            self.assertTrue(res_torch["zdr_sanitized"])
            self.assertEqual(raw_torch.sum().item(), 0.0, "原始 PyTorch Tensor 載荷未被清零！")
            self.assertEqual(res_torch["zdr_payload_sum"], 0.0)


if __name__ == "__main__":
    unittest.main()

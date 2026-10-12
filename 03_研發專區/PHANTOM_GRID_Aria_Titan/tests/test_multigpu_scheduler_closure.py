# -*- coding: utf-8 -*-
"""
==============================================================================
PHANTOM GRID :: MODULE 2 - MULTI-GPU SCHEDULER CLOSURE TESTS
==============================================================================
檔案路徑: tests/test_multigpu_scheduler_closure.py
所屬單位: 第三辦公室 (落地模組工廠／無限 Token 苦工製造廠)
測試目標:
  驗證 PhantomNCCLMultiGPUScheduler 的雙流非同步排程與安全防護閉環：
  1. test_dual_stream_overlap_masking_rate:
     - 驗證通訊遮蔽率 > 85.0%，雙流成功交疊
  2. test_cross_card_handshake_latency:
     - 剛性斷言跨卡事件握手開銷 < 5.0 μs
  3. test_vram_guard_circuit_breaker:
     - 注入顯存佔用率 >= 90%，驗證跨節點集體熔斷廣播觸發與記憶體保護
  4. test_deadlock_detection_and_timeout:
     - 模擬事件阻塞，驗證死鎖超時防禦
  5. test_zdr_payload_destruction:
     - 驗證輸入載荷在治理階段被 zero_() 清零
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

from modules.scheduler.nccl_multigpu_scheduler import (
    PhantomNCCLMultiGPUScheduler,
    NCCLMultiGPUSchedulerResult,
    HAS_TORCH
)

if HAS_TORCH:
    import torch


class TestMultiGPUSchedulerClosure(unittest.TestCase):
    """
    多卡 NCCL 雙流排程器工程閉環驗證套件
    """

    def setUp(self):
        self.scheduler = PhantomNCCLMultiGPUScheduler(
            world_size=4,
            vram_limit_ratio=0.90,
            deadlock_timeout_ms=50.0,
            sla_threshold_ms=15.0,
            sanitize_buffers=True
        )

    def test_dual_stream_overlap_masking_rate(self):
        """1. 雙流非同步重疊率斷言：通訊遮蔽率 > 85.0%"""
        res = self.scheduler.dispatch(simulated_vram_ratio=0.50)

        self.assertIsInstance(res, NCCLMultiGPUSchedulerResult)
        self.assertEqual(res.status, "SCHEDULER_OVERLAP_SUCCESS")
        self.assertTrue(
            res.overlap_achieved,
            f"雙流重疊未能達成: masking_rate={res.masking_rate}%"
        )
        self.assertGreater(
            res.masking_rate,
            85.0,
            f"通訊遮蔽率必須 > 85.0%，實得: {res.masking_rate}%"
        )
        self.assertTrue(res.sla_passed, f"SLA 延遲超標: {res.latencies}")
        self.assertFalse(res.circuit_breaker_triggered)

    def test_cross_card_handshake_latency(self):
        """2. 跨卡事件握手延遲斷言：剛性開銷 < 5.0 μs"""
        # 連續測試 5 次握手
        latencies = []
        for _ in range(5):
            res = self.scheduler.dispatch(simulated_vram_ratio=0.30)
            latencies.append(res.handshake_latency_us)

        max_latency = max(latencies)
        self.assertLess(
            max_latency,
            5.0,
            f"跨卡事件握手開銷超出 5.0 μs 門檻！實得最大值: {max_latency} μs"
        )

    def test_vram_guard_circuit_breaker(self):
        """3. VRAMGuard 90% 集體熔斷斷言：顯存超標立即觸發熔斷廣播"""
        # 注入 92% 顯存佔用率 (>= 90%)
        res = self.scheduler.dispatch(simulated_vram_ratio=0.92)

        self.assertTrue(
            res.circuit_breaker_triggered,
            "顯存率 >= 90% 時必須觸發集體熔斷廣播！"
        )
        self.assertEqual(res.status, "VRAM_GUARD_CIRCUIT_BREAKER_TRIGGERED")
        self.assertFalse(res.overlap_achieved)
        self.assertIsNone(res.output_sample)

    def test_deadlock_detection_and_timeout(self):
        """4. 跨卡死鎖監控與超時防禦驗證"""
        res = self.scheduler.dispatch(force_deadlock=True)

        self.assertTrue(res.deadlock_detected)
        self.assertEqual(res.status, "DEADLOCK_TIMEOUT_DETECTED")
        self.assertFalse(res.sla_passed)

    def test_zdr_payload_destruction(self):
        """5. ZDR 載荷物理抹除確證：驗證原始緩衝區被 zero_() 清零"""
        raw_np = np.ones((16, 4, 4), dtype=np.float32) * 55.0
        self.assertGreater(float(np.sum(raw_np)), 0.0)

        res = self.scheduler.dispatch(input_data=raw_np, simulated_vram_ratio=0.40)
        self.assertTrue(res.zdr_sanitized)
        self.assertEqual(float(np.sum(raw_np)), 0.0, "原始 NumPy 載荷未被物理清零！")
        self.assertEqual(res.zdr_payload_sum, 0.0)


if __name__ == "__main__":
    unittest.main()

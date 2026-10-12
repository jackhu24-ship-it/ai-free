# -*- coding: utf-8 -*-
"""
==============================================================================
PHANTOM GRID :: MODULE 4 - ZDR DISTRIBUTED SANDBOX CLOSURE TESTS
==============================================================================
檔案路徑: tests/test_zdr_distributed_closure.py
所屬單位: 第三辦公室 (落地模組工廠／無限 Token 苦工製造廠)
測試目標:
  驗證 PhantomZDRDistributedSandbox 的分散式生命週期終結與審計存證閉環：
  1. test_cross_node_physical_zeroing:
     - 多節點跨卡廣播終結信號，所有緩衝區 100% 物理清零，殘留率嚴格 0.000000%
  2. test_weakref_complete_destruction:
     - 確證銷毀後弱引用 ref() is None，零懸空死指針
  3. test_ledger_tamper_proof_verification:
     - 驗證分散式存證帳本 SHA-256 鏈式防篡改性，篡改任一位元必被偵測失敗
  4. test_immutable_or_invalid_buffer_quarantine:
     - 唯讀物件與空緩衝區 Phase 1 閘門防禦攔截
==============================================================================
"""

import os
import sys
import gc
import unittest
import numpy as np

# 自動將專案根目錄加入模組搜索路徑
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from modules.sandbox.zdr_distributed_sandbox import (
    PhantomZDRDistributedSandbox,
    DistributedZDRResult,
    HAS_TORCH
)

if HAS_TORCH:
    import torch


class TestZDRDistributedClosure(unittest.TestCase):
    """
    ZDR 分散式審計與安全隔離箱工程閉環驗證套件
    """

    def setUp(self):
        self.sandbox = PhantomZDRDistributedSandbox(
            target_latency_ms=10.0,
            max_self_healing_ms=85.0,
            enable_lock=True
        )

    def test_cross_node_physical_zeroing(self):
        """1. 跨節點物理清零驗證：多節點廣播終結，緩衝區數值 100% 歸零，殘留率 0.000000%"""
        # 註冊 3 個節點
        buf_node0 = bytearray(b"SENSITIVE_KEY_NODE0_SECRET_DATA_12345" * 128)
        arr_node1 = np.ones((64, 64), dtype=np.float32) * 99.0
        buf_node2 = bytearray(b"CONFIDENTIAL_WEIGHTS_NODE2_XYZ_88888" * 64)

        self.sandbox.register_buffer("worker_0", buf_node0, "secret_key_0")
        self.sandbox.register_buffer("worker_1", arr_node1, "weights_1")
        self.sandbox.register_buffer("worker_2", buf_node2, "weights_2")

        # 執行分散式銷毀廣播
        res = self.sandbox.execute_distributed_purge()

        self.assertIsInstance(res, DistributedZDRResult)
        self.assertEqual(res.status, "ZDR_DISTRIBUTED_PURGE_CONFIRMED")
        self.assertEqual(res.total_nodes, 3)
        self.assertEqual(res.zero_residual_rate, 0.0, "抽檢殘留率非 0.000000%！")
        self.assertTrue(res.ledger_verified)

        # 斷言原始緩衝區已被 100% 物理清零
        self.assertEqual(buf_node0, bytearray(len(buf_node0)), "節點 0 緩衝區未被清零！")
        self.assertEqual(float(np.sum(np.abs(arr_node1))), 0.0, "節點 1 NumPy 陣列未被清零！")
        self.assertEqual(buf_node2, bytearray(len(buf_node2)), "節點 2 緩衝區未被清零！")

    def test_weakref_complete_destruction(self):
        """2. 弱引用完全銷毀確證：沙盒釋放強引用後，ref() is None 確證零洩漏"""
        # 在區域作用域建立對象
        def allocate_and_register():
            temp_arr = np.ones((128, 128), dtype=np.float64) * 42.0
            wref = self.sandbox.register_buffer("worker_0", temp_arr, "temp_leak_test")
            return wref

        ref = allocate_and_register()
        # 外部強引用已在 allocate_and_register 結束後離開作用域
        self.assertIsNotNone(ref())  # 沙盒內部尚持有

        # 執行銷毀，沙盒將清除內部強引用
        res = self.sandbox.execute_distributed_purge()

        gc.collect()
        self.assertIsNone(
            ref(),
            "沙盒銷毀後弱引用仍未變為 None，存在物件殘留或洩漏！"
        )
        self.assertTrue(res.all_weakrefs_none)

    def test_ledger_tamper_proof_verification(self):
        """3. 存證鏈不可篡改性驗證：合法帳本驗證通過，篡改任一位元必被偵測失敗"""
        buf = bytearray(b"NODE_AUDIT_VERIFY_DATA" * 64)
        self.sandbox.register_buffer("worker_0", buf, "audit_test")

        res = self.sandbox.execute_distributed_purge()

        # 1. 合法驗證
        self.assertTrue(
            self.sandbox.verify_ledger(res),
            "合法審計存證單應驗證通過！"
        )

        # 2. 模擬惡意篡改節點簽名
        tampered_records = [
            record for record in res.audit_records
        ]
        tampered_records[0].node_signature = "0xBAD_TAMPERED_HASH_12345678"

        tampered_result = DistributedZDRResult(
            status=res.status,
            total_nodes=res.total_nodes,
            total_purged_bytes=res.total_purged_bytes,
            zero_residual_rate=res.zero_residual_rate,
            all_weakrefs_none=res.all_weakrefs_none,
            ledger_hash=res.ledger_hash,
            ledger_verified=res.ledger_verified,
            audit_records=tampered_records
        )

        self.assertFalse(
            self.sandbox.verify_ledger(tampered_result),
            "篡改節點簽名後的存證單必須被判定為無效！"
        )

    def test_immutable_or_invalid_buffer_quarantine(self):
        """4. 唯讀物件與無效緩衝區安全隔離攔截防禦"""
        # 唯讀 bytes
        with self.assertRaises(ValueError):
            self.sandbox.register_buffer("worker_0", b"IMMUTABLE_BYTES_DATA")

        # 唯讀 memoryview
        readonly_mv = memoryview(b"IMMUTABLE_MEMORYVIEW")
        with self.assertRaises((PermissionError, ValueError)):
            self.sandbox.register_buffer("worker_0", readonly_mv)

        # 零長度緩衝區
        with self.assertRaises(ValueError):
            self.sandbox.register_buffer("worker_0", bytearray())


if __name__ == "__main__":
    unittest.main()

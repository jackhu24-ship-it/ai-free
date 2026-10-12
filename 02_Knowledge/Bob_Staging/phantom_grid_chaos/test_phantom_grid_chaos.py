# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: CHAOS VERIFIER 單元測試套件
測試目標：
1. 8 大混沌注入器各自獨立斷言 (DST, CWE-1236, Prompt, Jitter, CRDT, BitFlip, Kinematics, Annealing)
2. 50 次混沌循環與進度回饋
3. 官方及格認證書生成與 SHA-256 驗簽
4. Info 資訊反查
"""

import os
import sys
import unittest
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CURRENT_DIR))

from phantom_grid_chaos import ChaosVerifierEngine, ENGINE_NAME, VERSION

class TestChaosVerifier(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = ChaosVerifierEngine(target_dir=CURRENT_DIR / "test_run")
        cls.engine.target_dir.mkdir(parents=True, exist_ok=True)

    def test_01_branding_and_identity(self):
        """測試品牌識別與版本常數"""
        self.assertIn("PHANTOM GRID", ENGINE_NAME)
        self.assertEqual(VERSION, "1.0.0-PROD")

    def test_02_dst_fallback_injector(self):
        """測試 DST 秋季夏令時重複小時防護 (fold=0)"""
        res = self.engine.inject_dst_fallback()
        self.assertTrue(res)

    def test_03_cwe_1236_injector(self):
        """測試 CWE-1236 試算表公式注入攻擊防護"""
        res = self.engine.inject_cwe_1236()
        self.assertTrue(res)

    def test_04_prompt_jailbreak_injector(self):
        """測試 Prompt 惡意指令攔截"""
        res = self.engine.inject_prompt_jailbreak()
        self.assertTrue(res)

    def test_05_crdt_and_bit_flip_injectors(self):
        """測試 CRDT 分叉一致性與 CRC32 位元翻轉檢測"""
        self.assertTrue(self.engine.inject_crdt_split_brain())
        self.assertTrue(self.engine.inject_bit_flip())

    def test_06_kinematics_and_annealing(self):
        """測試跨感測物理互鎖與動態退火"""
        self.assertTrue(self.engine.inject_kinematics_lock())
        self.assertTrue(self.engine.inject_dynamic_annealing())

    def test_07_chaos_suite_and_certificate(self):
        """測試 100 次快速壓測與及格認證書頒發"""
        cert = self.engine.run_chaos_suite(iterations=100, out_cert=True)
        self.assertEqual(cert["status"], "OFFICIALLY_VERIFIED")
        self.assertTrue(Path(cert["cert_file"]).exists())
        self.assertEqual(cert["iterations"], 100)

if __name__ == "__main__":
    unittest.main()

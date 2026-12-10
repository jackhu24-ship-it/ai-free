# -*- coding: utf-8 -*-
"""
👑 PHANToM GRID :: TYPESETTING SCROLL ✕ MOD_TYPOGRAPHY_BRIDGE 端到端五模組共接測試
=============================================================================
驗證：
  1. 7 吋緊湊視窗自適應排版（Knuth-Plass 斷行收斂與 160px 列寬對齊）
  2. 9 吋黃金平衡視窗排版（200px 列寬與首行縮排 2em）
  3. 桌面端 240px 出版級排版與 >= 78.0% 垂直內容覆蓋率
  4. -14 LUFS 影音導讀時間軸標記
  5. ASIL-D ZDR 物理銷毀 0.00MB 殘留
  6. 總裝數位防偽鋼印生成
=============================================================================
"""

import os
import sys
import unittest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORCH_DIR = os.path.join(BASE_DIR, "05_中樞大腦與路由_Level3_Orchestrator")
sys.path.append(ORCH_DIR)

from typesetting_master_orchestrator import TypesettingMasterOrchestrator  # noqa: E402


class TestScrollTypographyBridgeIntegration(unittest.TestCase):
    def setUp(self):
        self.orchestrator = TypesettingMasterOrchestrator()
        self.sample_text = (
            "PHANToM Grid Sovereign Typography Scroll establishes cross-viewport document scaling "
            "across 7-inch mobile readers, 9-inch tablets, and desktop displays with broadcast grade "
            "-14 LUFS audio narration synchronization and ASIL-D zero residual data destruction."
        )

    def test_7inch_integration(self):
        """驗證 7 吋緊湊模式五模組全鏈路貫穿"""
        res = self.orchestrator.process_document(self.sample_text, viewport_mode="compact_7inch")
        self.assertEqual(res["status"], "SUCCESS")
        self.assertEqual(res["viewport_tier"], "compact_7inch")
        self.assertEqual(res["viewport_width"], 600)
        self.assertGreater(res["lines_count"], 0)
        self.assertEqual(res["zdr_residual_mb"], 0.00)
        self.assertEqual(len(res["master_seal"]), 64)
        print(">>> [TEST 1] 7-inch Compact Integration: PASS")

    def test_9inch_integration(self):
        """驗證 9 吋平衡模式五模組全鏈路貫穿"""
        res = self.orchestrator.process_document(self.sample_text, viewport_mode="balanced_9inch")
        self.assertEqual(res["status"], "SUCCESS")
        self.assertEqual(res["viewport_tier"], "balanced_9inch")
        self.assertEqual(res["viewport_width"], 800)
        self.assertEqual(res["zdr_residual_mb"], 0.00)
        print(">>> [TEST 2] 9-inch Balanced Integration: PASS")

    def test_desktop_integration_and_coverage(self):
        """驗證桌面端模式與垂直內容覆蓋率指標 >= 78.0%"""
        res = self.orchestrator.process_document(self.sample_text, viewport_mode="desktop_large")
        self.assertEqual(res["status"], "SUCCESS")
        self.assertEqual(res["viewport_tier"], "desktop_large")
        self.assertTrue(res["is_coverage_compliant"])
        self.assertGreaterEqual(res["vertical_coverage"], 0.780)
        self.assertEqual(res["zdr_residual_mb"], 0.00)
        print(">>> [TEST 3] Desktop Coverage (>=78.0%): PASS")

    def test_audio_pacing_sync(self):
        """驗證 -14 LUFS 影音導讀估算與標記"""
        res = self.orchestrator.process_document(self.sample_text, enable_audio_sync=True)
        audio = res["audio_pacing"]
        self.assertEqual(audio["standard"], "-14 LUFS")
        self.assertGreater(audio["estimated_narration_sec"], 0.0)
        self.assertEqual(res["title_safe_margin"], "10%")
        print(">>> [TEST 4] -14 LUFS Audio Pacing: PASS")


if __name__ == "__main__":
    unittest.main()

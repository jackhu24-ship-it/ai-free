# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: TITANIUM DOC ENGINE 單元測試套件
測試目標：
1. 終端 Banner 輸出與品牌標記
2. 三大純向量圖表生成驗證 (SVG 語法、尺寸、Direct Labeling)
3. 9 大維度印前微排版靜態校驗
4. 官方 Typst 編譯器直出 (PDF/A-2b 歸檔級)
5. Info 系統主權大印指紋反查
"""

import os
import sys
import unittest
from pathlib import Path

# 將當前目錄加入模組搜尋路徑
CURRENT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CURRENT_DIR))

from phantom_grid_doc import TitaniumDocEngine, ENGINE_NAME, VERSION

class TestTitaniumDocEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # 尋找專案根目錄
        base_dir = Path("C:/Users/user/.gemini/antigravity/worktrees/260803_opencode/ping_assistant/phantom-grid-docs").resolve()
        if not base_dir.exists():
            base_dir = Path.cwd().resolve()
        cls.engine = TitaniumDocEngine(root_dir=base_dir)

    def test_01_engine_identity_and_branding(self):
        """測試品牌識別與版本常數"""
        self.assertIn("PHANTOM GRID", ENGINE_NAME)
        self.assertEqual(VERSION, "1.0.0-PROD")
        self.assertTrue(self.engine.root_dir.exists())

    def test_02_charts_generation(self):
        """測試三大車載純向量圖表生成與完整性"""
        test_out = CURRENT_DIR / "test_assets"
        res = self.engine.generate_charts(output_dir=test_out)
        self.assertTrue(res)

        # 檢驗生成的檔案
        f1 = test_out / "latency_benchmark.svg"
        f2 = test_out / "jitter_histogram.svg"
        f3 = test_out / "terminal_metallography.svg"

        self.assertTrue(f1.exists())
        self.assertTrue(f2.exists())
        self.assertTrue(f3.exists())

        # 檢查 SVG 向量標籤與 Direct Labeling 特徵
        content1 = f1.read_text(encoding="utf-8")
        self.assertIn("<svg", content1)
        self.assertIn("PG-Engine", content1)

        content2 = f2.read_text(encoding="utf-8")
        self.assertIn("1.25 ns", content2)

        content3 = f3.read_text(encoding="utf-8")
        self.assertIn("Solidified Core", content3)

    def test_03_verify_standards(self):
        """測試 9 大維度印前自檢"""
        res = self.engine.verify_standards()
        self.assertTrue(res)

    def test_04_info_metadata(self):
        """測試系統主權大印與防偽元數據"""
        info = self.engine.info()
        self.assertEqual(info["commander"], "Jack Hu (Supreme Commander)")
        self.assertIn("ISO 32000-2", info["standards"])
        self.assertEqual(info["status"], "OPERATIONAL_AND_SEALED")

    def test_05_pdf_compilation(self):
        """測試 Typst 內核端到端編譯出出版級 PDF"""
        test_out_pdf = CURRENT_DIR / "test_dist" / "PG_TEST_SPEC.pdf"
        test_src = self.engine.root_dir / "docs" / "main.typ"
        if test_src.exists():
            res = self.engine.build_pdf(source_typ=test_src, output_pdf=test_out_pdf)
            self.assertTrue(res)
            self.assertTrue(test_out_pdf.exists())
            self.assertGreater(test_out_pdf.stat().st_size, 50000)

if __name__ == "__main__":
    unittest.main()

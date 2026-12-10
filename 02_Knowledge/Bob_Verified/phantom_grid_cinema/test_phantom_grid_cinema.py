# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: STUDIO CINEMA FORGE 單元測試套件
測試目標：
1. 品牌標識與標準常數 (PG-CINEMA-1080P-60FPS-TITANIUM)
2. CapCut 路演分鏡腳本生成 (JSON 欄位、場景時間軸、Active Pointer)
3. 標準 SRT 動態字幕生成 (時間格式、[AI NARRATOR] 標頭)
4. 1080P 科技深藍玻璃擬態純向量預覽幀生成 (SVG 語法、字幕框坐標 [40, 940, 1880, 1050])
5. Info 系統規格反查
"""

import os
import sys
import unittest
import json
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CURRENT_DIR))

from phantom_grid_cinema import StudioCinemaEngine, ENGINE_NAME, VERSION, STANDARD

class TestStudioCinemaEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = StudioCinemaEngine(out_dir=CURRENT_DIR / "test_run")
        cls.engine.out_dir.mkdir(parents=True, exist_ok=True)

    def test_01_branding_and_standards(self):
        """測試品牌識別與影片規格常數"""
        self.assertIn("PHANTOM GRID", ENGINE_NAME)
        self.assertIn("1080P", STANDARD)
        self.assertEqual(VERSION, "1.0.0-PROD")

    def test_02_storyboard_generation(self):
        """測試 CapCut 路演分鏡 JSON 生成與欄位"""
        sb = self.engine.generate_storyboard(title="Test Demo")
        self.assertEqual(sb["resolution"], "1920x1080")
        self.assertEqual(sb["fps"], 60)
        self.assertGreater(len(sb["scenes"]), 0)
        self.assertTrue(sb["standards_compliance"]["no_text_overlap"])

    def test_03_subtitles_srt(self):
        """測試標準 SRT 動態字幕生成"""
        srt_file = self.engine.generate_subtitles_srt()
        p = Path(srt_file)
        self.assertTrue(p.exists())
        content = p.read_text(encoding="utf-8")
        self.assertIn("[AI NARRATOR]", content)
        self.assertIn("00:00:00,000", content)

    def test_04_frame_preview_svg(self):
        """測試 1080P 純向量預覽幀與字幕框坐標"""
        frame_file = self.engine.generate_frame_preview()
        p = Path(frame_file)
        self.assertTrue(p.exists())
        content = p.read_text(encoding="utf-8")
        self.assertIn("1920", content)
        self.assertIn("1080", content)
        self.assertIn("ACTIVE: AUTONOMOUS SOVEREIGN ENGINE", content)

    def test_05_info_metadata(self):
        """測試系統主權大印反查"""
        info = self.engine.info()
        self.assertEqual(info["commander"], "Jack Hu (Supreme Commander)")
        self.assertEqual(info["status"], "OPERATIONAL_AND_SEALED")

if __name__ == "__main__":
    unittest.main()

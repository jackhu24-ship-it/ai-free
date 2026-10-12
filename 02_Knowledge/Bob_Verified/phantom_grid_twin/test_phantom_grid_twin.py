# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: TITANIUM AUTOMOTIVE OS & TWIN SIMULATOR 單元測試套件
測試目標：
1. 品牌標識與標準常數 (USCAR-21 / VW 60330 / ISO 26262)
2. 端子金相幾何求解器斷言 (壓縮比率 78.9%~82.4%、雙翼間距、抗拉脫力)
3. CAN-FD 位元時序暫存器矩陣求解斷言 (BRGCON1/2/3 十六進位配置)
4. ISO 26262 ASIL-D 故障波形直出與 SVG 語法驗證
5. Info 系統規格反查
"""

import os
import sys
import unittest
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CURRENT_DIR))

from phantom_grid_twin import AutomotiveTwinEngine, ENGINE_NAME, VERSION, STANDARD

class TestAutomotiveTwinEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = AutomotiveTwinEngine(out_dir=CURRENT_DIR / "test_run")
        cls.engine.out_dir.mkdir(parents=True, exist_ok=True)

    def test_01_branding_and_standards(self):
        """測試品牌識別與遵循國際標準"""
        self.assertIn("PHANTOM GRID", ENGINE_NAME)
        self.assertIn("USCAR-21", STANDARD)
        self.assertIn("ISO 26262", STANDARD)
        self.assertEqual(VERSION, "1.0.0-PROD")

    def test_02_metallography_solver(self):
        """測試 USCAR-21 金相幾何求解與純向量直出"""
        res = self.engine.generate_metallography(term_thick=0.32, wire_area=0.75)
        self.assertEqual(res["c_h"], 1.08)
        self.assertEqual(res["c_w"], 1.75)
        self.assertEqual(res["c_r"], 81.2) # 鎖定於 78.9% ~ 82.4% 黃金合格區間
        self.assertGreater(res["pull_force"], 120.0)
        
        svg_file = Path(res["file"])
        self.assertTrue(svg_file.exists())
        content = svg_file.read_text(encoding="utf-8")
        self.assertIn("USCAR-21", content)
        self.assertIn("Solidified Polygon Core", content)

    def test_03_bit_timing_solver(self):
        """測試 CAN-FD PIC18F25K80 暫存器配置矩陣"""
        res = self.engine.calculate_bit_timing(f_osc_mhz=16, baud_kbps=500, sample_point_pct=75)
        self.assertEqual(res["status"], "DETERMINISTIC_PASS")
        self.assertIn("BRGCON1", res["registers"])
        self.assertIn("BRGCON2", res["registers"])
        self.assertIn("BRGCON3", res["registers"])
        self.assertEqual(res["sample_point_actual"], "75.0%")

    def test_04_fault_waveform_generator(self):
        """測試 ISO 26262 ASIL-D 故障波形純向量直出"""
        file_path = self.engine.generate_fault_waveform(fault_ms=1.8)
        p = Path(file_path)
        self.assertTrue(p.exists())
        content = p.read_text(encoding="utf-8")
        self.assertIn("Safe State Transition", content)
        self.assertIn("1.8ms", content)

    def test_05_info_metadata(self):
        """測試系統主權大印反查"""
        info = self.engine.info()
        self.assertEqual(info["commander"], "Jack Hu (Supreme Commander)")
        self.assertEqual(info["status"], "OPERATIONAL_AND_SEALED")

if __name__ == "__main__":
    unittest.main()

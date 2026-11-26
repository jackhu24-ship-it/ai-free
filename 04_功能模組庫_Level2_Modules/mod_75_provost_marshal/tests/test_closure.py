# -*- coding: utf-8 -*-
"""
PHANToM Grid - MOD_75_PROVOST_MARSHAL: TestClosure
驗收四大門禁：
[TEST 1] 文書天卷名義全通巡檢
[TEST 2] 殭屍檔案與表格破版硬熔斷 (E-STOP)
[TEST 3] 懸空指針 (Dangling Pointer) 攔截
[TEST 4] 好萊塢視聽安全框與爆音硬熔斷
"""
import sys
import unittest
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
# Evict any collided 'src' namespaces
for mod in list(sys.modules.keys()):
    if mod == "src" or mod.startswith("src."):
        del sys.modules[mod]
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.runner import ProvostRunner
from src.engine.scripture_linter import ScriptureLinter
from src.engine.cine_director import CineDirector


class TestProvostMarshalClosure(unittest.TestCase):
    def setUp(self):
        self.runner = ProvostRunner(project_root="PHANTOM_GRID_Aria_Titan")
        self.linter = ScriptureLinter()
        self.director = CineDirector()
        self.existing_files = ["src/runner.py", "src/engine/scripture_linter.py"]

    def test_gate1_scripture_nominal_pass(self):
        """[TEST 1] 名義全通驗收：合規白皮書與好萊塢視聽資產一次過關"""
        valid_content = """# SPEC_00 Title
        This is a fully compliant whitepaper under the Sovereign Scripture.
        graph TD\n    A-->B\n
        sequenceDiagram\n    A->>B: Call\n
        stateDiagram-v2\n    [*]-->Normal\n
        graph LR\n    C-->D\n
        | Col A | Col B |\n|---|---|\n| Data 1 | Data 2 |\n
        `src/runner.py` is the main entrypoint.
        """ + ("Detailed specification text goes here. " * 30)

        scripture_res = self.linter.lint_whitepaper("SPEC_00.md", valid_content, self.existing_files)
        self.assertTrue(scripture_res["valid"])

        cine_meta = {
            "duration_seconds": 238.0,
            "subtitle_margin_bottom": 12.0,
            "integrated_lufs": -14.1,
            "true_peak_dbtp": -1.2
        }
        cine_res = self.director.audit_cinematic_meta(cine_meta)
        self.assertTrue(cine_res["valid"])

        self.runner._phase1_ingress({"documents": ["SPEC_00.md"]})
        self.runner._phase2_staging(scripture_report=scripture_res)
        self.runner._phase3_compute(cine_report=cine_res)
        receipt = self.runner._phase4_governance()
        self.assertEqual(receipt["status"], "SOVEREIGN_AUDIT_PASSED")
        self.assertEqual(receipt["zdr_residual_mb"], 0.0)

    def test_gate2_table_broken_and_short_content_estop(self):
        """[TEST 2] 殭屍檔案與表格破版熔斷測試"""
        broken_content = """# Broken Whitepaper\n| Col A | Col B |\n|---|\n| Missing pipe"""
        res = self.linter.lint_whitepaper("SPEC_BROKEN.md", broken_content, self.existing_files)
        self.assertFalse(res["valid"])
        self.assertTrue(any("內容過於單薄" in v for v in res["violations"]))
        self.assertTrue(any("表格破版" in v for v in res["violations"]))

    def test_gate3_dangling_pointer_interception(self):
        """[TEST 3] 懸空指針攔截測試：引用不存在的代碼檔案即報警"""
        phantom_content = ("Content filling space. " * 40) + "\n`src/non_existent_ghost.py`" + """
        graph TD\nsequenceDiagram\nstateDiagram-v2\ngraph LR\n| A | B |\n|---|---|\n| 1 | 2 |\n"""
        res = self.linter.lint_whitepaper("SPEC_GHOST.md", phantom_content, self.existing_files)
        self.assertFalse(res["valid"])
        self.assertTrue(any("存在懸空指針" in v for v in res["violations"]))

    def test_gate4_hollywood_audio_and_framing_estop(self):
        """[TEST 4] 好萊塢爆音與安全框違規硬熔斷"""
        bad_cine_meta = {
            "duration_seconds": 250.0,  # 超時
            "subtitle_margin_bottom": 4.0,  # 貼邊違規
            "integrated_lufs": -8.0,  # 過大爆音
            "true_peak_dbtp": 0.5  # 峰值削波爆音
        }
        res = self.director.audit_cinematic_meta(bad_cine_meta)
        self.assertFalse(res["valid"])
        self.assertEqual(len(res["violations"]), 4)

    def test_gate5_zero_chinese_in_official_deliverables(self):
        """[TEST 5] 官方交付物零中文門禁：只要含有一顆中文字或全形符號，立即引爆 E-STOP"""
        polluted_content = """# SPEC_00 System Specification
        graph TD\n    A-->B\n
        sequenceDiagram\n    A->>B: Call\n
        stateDiagram-v2\n    [*]-->Normal\n
        graph LR\n    C-->D\n
        | Metric | Value |\n|---|---|\n| Latency | 1.85us |\n
        This is our 核心架構：Zero-Copy FFI engine.
        `src/runner.py` is present.
        """ + ("Valid English text padding to meet length requirements. " * 30)

        res = self.linter.lint_whitepaper("README.md", polluted_content, self.existing_files, is_official_submission=True)
        self.assertFalse(res["valid"])
        self.assertTrue(any("ZERO-CHINESE VIOLATION" in v for v in res["violations"]))

    def test_gate6_worst_case_split_screen_typography_resilience(self):
        """[TEST 6] 最惡劣環境 13 吋筆電分屏（7 吋視窗）字級與字幕佔比剛性驗證"""
        nominal_split_spec = {
            "duration_seconds": 230.0,
            "subtitle_margin_bottom": 12.0,
            "integrated_lufs": -14.0,
            "true_peak_dbtp": -1.5,
            "subtitle_height_percent": 5.0,  # 合規: 4.5%~5.5%
            "backdrop_opacity": 0.40,  # 合規: >= 0.35
            "slide_deck_meta": {
                "title_pt": 44.0,  # >= 40
                "body_pt": 26.0,  # >= 24
                "min_pt": 20.0,  # >= 18
            }
        }
        res_nominal = self.director.audit_cinematic_meta(nominal_split_spec)
        self.assertTrue(res_nominal["valid"])

        # 違規範例：小字幕 (3.0%)、泛白背板 (0.20)、小正文字級 (16pt < 18pt)
        bad_split_spec = {
            "duration_seconds": 230.0,
            "subtitle_margin_bottom": 12.0,
            "integrated_lufs": -14.0,
            "true_peak_dbtp": -1.5,
            "subtitle_height_percent": 3.0,  # 違規: 太小縮成黑點
            "backdrop_opacity": 0.20,  # 違規: 泛白洗白
            "slide_deck_meta": {
                "title_pt": 32.0,  # 違規: < 40pt
                "body_pt": 18.0,  # 違規: < 24pt
                "min_pt": 14.0,  # 違規: < 18pt
            }
        }
        res_bad = self.director.audit_cinematic_meta(bad_split_spec)
        self.assertFalse(res_bad["valid"])
        self.assertEqual(len(res_bad["violations"]), 5)

    def test_gate7_split_screen_typography_and_safe_frame(self):
        """[TEST 7] 13 吋半屏字級與 80% Title Safe 安全框硬門禁驗收"""
        from src.engine.scripture_linter import ScriptureTypographyAuditor
        from src.engine.cine_director import CineSafeFrameAuditor

        typo_auditor = ScriptureTypographyAuditor()
        frame_auditor = CineSafeFrameAuditor(1920, 1080)

        # 1. 測試字級違規（含有 14pt 偷雞字）
        bad_slide_meta = [{
            "slide_number": 2,
            "text_elements": [
                {"role": "title", "font_size_pt": 48.0, "text": "Problem Statement"},
                {"role": "body", "font_size_pt": 14.0, "text": "Tiny unreadable footnote text"}
            ]
        }]
        typo_res = typo_auditor.audit_slide_typography(bad_slide_meta)
        self.assertFalse(typo_res["valid"])
        self.assertTrue(any("TYPOGRAPHY MELTDOWN" in v for v in typo_res["violations"]))

        # 2. 測試字幕越界（字幕貼死底邊 y=1050，超出 safe_y_max=972）
        bad_subtitles = [{
            "id": "SUB_01",
            "bbox_top_left": (200, 1000),
            "bbox_bottom_right": (1700, 1050)
        }]
        frame_res = frame_auditor.audit_subtitle_coordinates(bad_subtitles)
        self.assertFalse(frame_res["valid"])
        self.assertTrue(any("SAFETY FRAME BREACH" in v for v in frame_res["violations"]))

    def test_gate8_official_rules_and_numeric_ssot_gates(self):
        """[TEST 8] 官方賽事規章暗樁映射與全域數值唯一真理源 (SSOT) 閉環驗收"""
        from src.engine.scripture_linter import RulesAndMetricsAuditor

        auditor = RulesAndMetricsAuditor()

        # 1. 賽事規章暗樁映射測試
        content_with_missing_tag = "# Project PHANToM\nPowered by Granite Model. License: Apache-2.0"
        mandatory_rules = ["Granite Model", "sponsor_badge", "License: Apache-2.0"]
        rules_res = auditor.audit_official_rules_mapping(content_with_missing_tag, mandatory_rules)
        self.assertFalse(rules_res["valid"])
        self.assertTrue(any("sponsor_badge" in v for v in rules_res["violations"]))

        # 2. 數值代數自洽性測試 (TAM $10B * 1% = $100M != 宣告 $500M)
        inconsistent_ssot = {
            "tam_billion": 10.0,
            "market_share_ratio": 0.01,
            "arr_million": 500.0,  # 數學矛盾：應為 100.0M
            "latency_us": 1.85
        }
        math_res = auditor.audit_numeric_ssot_consistency({"slide_2.md": "TAM is huge"}, inconsistent_ssot)
        self.assertFalse(math_res["valid"])
        self.assertTrue(any("NUMERIC ALGEBRAIC CONTRADICTION" in v for v in math_res["violations"]))

        # 3. 跨文件數值衝突測試 (Doc 宣稱 Latency is 15s，與 SSOT 1.85us 衝突)
        valid_ssot = {
            "tam_billion": 10.0,
            "market_share_ratio": 0.01,
            "arr_million": 100.0,
            "latency_us": 1.85
        }
        conflicting_docs = {
            "doc_specs.md": "Under load, our latency is 15s for settlement."
        }
        conflict_res = auditor.audit_numeric_ssot_consistency(conflicting_docs, valid_ssot)
        self.assertFalse(conflict_res["valid"])
        self.assertTrue(any("NUMERIC SSOT CONFLICT" in v for v in conflict_res["violations"]))






if __name__ == "__main__":
    unittest.main()

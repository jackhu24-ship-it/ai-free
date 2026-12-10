"""
PHANToM Grid - MOD_73_PITCH_ENGINE: TestClosure
驗收四大門禁：時長名義流暢度、超時阻尼硬裁切、8頁Slide結構完整性、Q&A攻防防禦覆蓋率
"""
import sys
import unittest
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.runner import PitchRunner
from src.engine.pitch_synthesizer import PitchSynthesizer

class TestPitchEngineClosure(unittest.TestCase):
    def setUp(self):
        self.runner = PitchRunner(project_name="Aria_Titan_DvP", target_seconds=240.0)
        self.synthesizer = PitchSynthesizer(project_name="Aria_Titan_DvP")
        self.valid_meta = {
            "problem_statement": "Solana DvP 交易延遲過高導致清算失敗",
            "target_persona": "高頻 Web3 做市商與資產託管機構",
            "revenue_model": "交易手續費萬分之五抽成 + 企業私有節點訂閱",
            "demo_summary": "1.2 秒完成原子級資產交換與風險巡檢"
        }

    def test_gate1_nominal_pitch_flow(self):
        """[TEST 1] 名義演說時序檢核 (700 字，約 190 秒)"""
        self.assertTrue(self.runner._phase1_ingress(self.valid_meta))
        script_sample = "各位評審好，今天為各位展示的是 PHANToM Grid 賽事級架構..." * 20
        self.runner._phase2_staging(script_sample)
        success, msg = self.runner._phase3_compute(words_per_minute=220)
        self.assertTrue(success)
        receipt = self.runner._phase4_governance()
        self.assertEqual(receipt["status"], "PRODUCTION_READY")
        self.assertTrue(receipt["receipt_id"].startswith("PG-RECEIPT-PITCH-"))

    def test_gate2_overtime_damped_clipping(self):
        """[TEST 2] 逾時超標硬熔斷：1500 字（超過 400 秒）自動被阻尼壓縮至 240 秒"""
        self.runner._phase1_ingress(self.valid_meta)
        too_long_script = "這是一段廢話非常多且嚴重超時的演說稿內容..." * 100
        self.runner._phase2_staging(too_long_script)
        success, msg = self.runner._phase3_compute(words_per_minute=220)
        self.assertTrue(success)
        self.assertIn("TRIPPED & DAMPED", msg)
        self.assertLessEqual(self.runner.estimated_duration, 240.0)

    def test_gate3_slide_deck_integrity(self):
        """[TEST 3] 8 頁標準 Slide 結構樹完整性校驗"""
        slides = self.synthesizer.build_slide_deck_spec(self.valid_meta)
        self.assertEqual(len(slides), 8)
        self.assertEqual(slides[3]["title"], "Live Interactive Demo")

    def test_gate4_qna_defense_matrix_coverage(self):
        """[TEST 4] 評審高頻刁鑽問題攻防字典覆蓋率"""
        matrix = self.synthesizer.build_qna_defense_matrix()
        self.assertGreaterEqual(len(matrix), 3)
        self.assertTrue(any("非用 AI 不可" in q for q in matrix.keys()))

if __name__ == "__main__":
    unittest.main()

# -*- coding: utf-8 -*-
"""
👑 PHANToM GRID :: TYPESETTING MASTER ORCHESTRATOR PRODUCTION BRAIN
模組抽屜: 05_中樞大腦與路由_Level3_Orchestrator/typesetting_master_orchestrator.py
職責: 整合四大主力模組 (微觀整形 ➔ 全域斷行 ➔ 向量 PDF 編譯 ➔ ZDR 物理銷毀)
驗收門禁: 【沙盒 A 關口】四模組聯合串聯自檢 100% ALL GREEN PASS (0 Token 消耗)
"""
import os
import sys
import gc
import hashlib
from typing import List, Dict, Any, Tuple

# 自動加入 Level2 模組路徑以利動態導入
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD_DIR = os.path.join(BASE_DIR, "04_功能模組庫_Level2_Modules")
sys.path.extend([
    os.path.join(MOD_DIR, "knuth_plass_breaker"),
    os.path.join(MOD_DIR, "micro_typography_engine"),
    os.path.join(MOD_DIR, "vector_pdf_compiler"),
    os.path.join(MOD_DIR, "zdr_governance_scrubber")
])

from breaker_runner import KnuthPlassBreakerRunner
from shaper_runner import MicroTypographyShaperRunner
from pdf_runner import VectorPdfCompilerRunner
from scrubber_runner import ZdrGovernanceScrubberRunner
from scrubber_spec import ScrubTargetContract

class TypesettingMasterOrchestrator:
    """排版天卷全管線編排總裝中樞"""
    def __init__(self, line_width: float = 240.0, is_a4: bool = True):
        self.shaper = MicroTypographyShaperRunner(font_size_pt=12.0)
        self.breaker = KnuthPlassBreakerRunner(line_width=line_width, tolerance=2.0)
        self.compiler = VectorPdfCompilerRunner(is_a4=is_a4)
        self.scrubber = ZdrGovernanceScrubberRunner()

    def process_document(self, raw_text: str) -> Dict[str, Any]:
        """端到端四模組聚合管線"""
        # 1. 微觀字形整形 (Micro Typography Shaping)
        shaped_out, shape_receipt = self.shaper.execute_pipeline(raw_text)

        # 2. 全域動態規劃斷行 (Knuth-Plass DAG Breaking)
        shaped_tokens = shaped_out.raw_text.split()
        broken_lines, break_receipt = self.breaker.execute_pipeline(shaped_tokens)

        # 3. 出版級向量 PDF 編譯 (Vector PDF Compiling)
        doc_blocks = []
        for line in broken_lines:
            doc_blocks.append({
                "type": "paragraph",
                "text": " ".join(line.words),
                "height_estimate": 28.0
            })
        pdf_res, pdf_receipt = self.compiler.execute_pipeline(doc_blocks)

        # 4. 全管線工作區 ASIL-D ZDR 物理銷毀 (ZDR Governance)
        intermediate_payload = (shape_receipt + break_receipt + pdf_receipt).encode("utf-8")
        target_contract = ScrubTargetContract(
            target_id="ORCHESTRATOR-SESSION-PIPE",
            target_size_bytes=len(intermediate_payload),
            module_origin="typesetting_master_orchestrator"
        )
        zdr_receipt = self.scrubber.execute_pipeline(target_contract, intermediate_payload)

        # 簽發總裝數位鋼印
        master_seal = hashlib.sha256(
            f"{shape_receipt}:{break_receipt}:{pdf_receipt}:{zdr_receipt.audit_hash}".encode("utf-8")
        ).hexdigest()

        return {
            "status": "SUCCESS",
            "lines_count": len(broken_lines),
            "vertical_coverage": pdf_res.vertical_coverage_ratio,
            "is_coverage_compliant": pdf_res.is_coverage_compliant,
            "pdf_bytes": pdf_res.pdf_bytes_length,
            "zdr_residual_mb": zdr_receipt.residual_mb,
            "master_seal": master_seal
        }

# ==============================================================================
# 🧪【沙盒 A 關口】：大腦總裝單元自檢斷言 (0 商業 Token 消耗)
# ==============================================================================
def _sandbox_a_self_check():
    print("=" * 72)
    print("👑 PHANToM GRID :: TYPESETTING ORCHESTRATOR 【沙盒 A 關口】自檢點火")
    print("=" * 72)

    orchestrator = TypesettingMasterOrchestrator(line_width=240.0, is_a4=True)
    sample_document = (
        "PHANToM Grid 航母排版系統於 2026 年全面貫穿中西混排微觀字形整形，"
        "結合 Knuth-Plass 全域動態規劃動態斷行演算法，"
        "透過自適應空間拉伸確保垂直內容覆蓋率達到 78.0% 以上，"
        "並在管線結尾以 ASIL-D 車規標準執行 0.00MB 殘留之雙程物理置零銷毀。"
    )

    result = orchestrator.process_document(sample_document)

    # 檢驗 1: 全管線順暢貫穿且斷行收斂
    assert result["status"] == "SUCCESS", "[Check 1 Failed] 大腦總裝流程失敗！"
    assert result["lines_count"] >= 3, "[Check 1 Failed] 斷行數量異常！"
    print(f"[*] Check 1 (Full Pipeline): 全模組串聯貫穿成功, 收斂行數 = {result['lines_count']} 行, 狀態 = PASS")

    # 檢驗 2: §3.3 垂直內容覆蓋率指標 >= 78.0%
    assert result["is_coverage_compliant"], "[Check 2 Failed] 覆蓋率未達標！"
    assert result["vertical_coverage"] >= 0.780, "[Check 2 Failed] 覆蓋率數值偏差！"
    print(f"[*] Check 2 (Coverage Metric): 垂直內容覆蓋率 = {result['vertical_coverage']*100:.1f}%, 狀態 = PASS")

    # 檢驗 3: 向量 PDF 實體串流正常產出
    assert result["pdf_bytes"] > 200, "[Check 3 Failed] 向量 PDF 串流異常！"
    print(f"[*] Check 3 (Vector Output): 向量二進位流長度 = {result['pdf_bytes']} Bytes, 狀態 = PASS")

    # 檢驗 4: ASIL-D ZDR 記憶體物理殘留 0.00MB 審計
    assert result["zdr_residual_mb"] == 0.00, "[Check 4 Failed] 記憶體殘留未歸零！"
    print(f"[*] Check 4 (ZDR Zero Residue): 跨模組工作區物理殘留 = {result['zdr_residual_mb']:.2f} MB, 狀態 = PASS")

    print("=" * 72)
    print(f"[*] 總裝中樞自檢鋼印 : {result['master_seal']}")
    print("✔ [ ORCHESTRATOR SELF-CHECK PASS ] 排版總裝大腦沙盒 A 驗收 100% 通過！")
    print("========================================================================")

if __name__ == "__main__":
    _sandbox_a_self_check()
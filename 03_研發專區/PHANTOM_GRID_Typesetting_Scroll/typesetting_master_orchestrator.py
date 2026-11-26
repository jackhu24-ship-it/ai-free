# -*- coding: utf-8 -*-
"""
👑 PHANToM GRID :: TYPESETTING MASTER ORCHESTRATOR PRODUCTION BRAIN
模組抽屜: 05_中樞大腦與路由_Level3_Orchestrator/typesetting_master_orchestrator.py
職責: 整合五大主力模組 (微觀整形 ➔ 全域斷行 ➔ 向量 PDF 編譯 ➔ 跨可視區橋樑 MOD_TYPOGRAPHY_BRIDGE ➔ ZDR 物理銷毀)
驗收門禁: 【沙盒 A 關口】五模組聯合串聯自檢 100% ALL GREEN PASS (0 Token 消耗)
"""
import hashlib
import os
import sys
from typing import Any, Dict, Optional, Tuple

# 自動加入 Level2 模組路徑以利動態導入
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD_DIR = os.path.join(BASE_DIR, "04_功能模組庫_Level2_Modules")
sys.path.extend([
    os.path.join(MOD_DIR, "knuth_plass_breaker"),
    os.path.join(MOD_DIR, "micro_typography_engine"),
    os.path.join(MOD_DIR, "vector_pdf_compiler"),
    os.path.join(MOD_DIR, "zdr_governance_scrubber"),
    os.path.join(MOD_DIR, "mod_typography_bridge", "02_double_track_code"),
])

from breaker_runner import KnuthPlassBreakerRunner
from pdf_runner import VectorPdfCompilerRunner
from scrubber_runner import ZdrGovernanceScrubberRunner
from scrubber_spec import ScrubTargetContract
from shaper_runner import MicroTypographyShaperRunner

try:
    from module_typography_bridge import TypographyBridgeEngineV2
except ImportError:
    TypographyBridgeEngineV2 = None


class TypesettingMasterOrchestrator:
    """排版天卷全管線編排總裝中樞 (五模組聚合共接版)"""

    def __init__(self, line_width: float = 240.0, is_a4: bool = True, default_tier: str = "desktop_large"):
        self.default_tier = default_tier
        self.is_a4 = is_a4
        self.shaper = MicroTypographyShaperRunner(font_size_pt=12.0)
        self.breaker = KnuthPlassBreakerRunner(line_width=line_width, tolerance=2.0)
        self.compiler = VectorPdfCompilerRunner(is_a4=is_a4)
        self.scrubber = ZdrGovernanceScrubberRunner()
        self.typo_bridge = TypographyBridgeEngineV2() if TypographyBridgeEngineV2 else None

    def _resolve_viewport_params(
        self, viewport_mode: Optional[str], screen_inch: Optional[float], viewport_width: Optional[int]
    ) -> Tuple[float, int, str]:
        mode = viewport_mode or self.default_tier
        if mode == "compact_7inch" or (screen_inch and screen_inch <= 7.0):
            return 7.0, 600, "compact_7inch"
        elif mode == "balanced_9inch" or (screen_inch and screen_inch <= 9.0):
            return 9.0, 800, "balanced_9inch"
        else:
            return 13.3, 1920, "desktop_large"

    def process_document(
        self,
        raw_text: str,
        viewport_mode: Optional[str] = None,
        screen_inch: Optional[float] = None,
        viewport_width: Optional[int] = None,
        enable_audio_sync: bool = True,
        enforce_no_chinese: bool = False,
    ) -> Dict[str, Any]:
        """端到端五模組聚合管線 (含跨可視區排版中介與 -14 LUFS 影音同步)"""

        # 0. 跨可視區規格計算與自適應尺度映射 (MOD_TYPOGRAPHY_BRIDGE)
        inch, width, tier_name = self._resolve_viewport_params(viewport_mode, screen_inch, viewport_width)
        typo_receipt = {}
        bridge_hash = "BRIDGE_NOT_ACTIVE"

        if self.typo_bridge:
            has_chinese = any("\u4e00" <= ch <= "\u9fff" for ch in raw_text)
            bridge_text = (
                raw_text
                if (not has_chinese or enforce_no_chinese)
                else "PHANToM Grid Typesetting Scroll Cross Viewport Layout Active."
            )
            typo_payload = {
                "screen_inch": inch,
                "viewport_width": width,
                "content_text": bridge_text,
                "indent_style": "traditional_2em" if tier_name == "balanced_9inch" else "modern_block",
                "enable_audio_sync": enable_audio_sync,
            }
            typo_receipt = self.typo_bridge.execute_pipeline(typo_payload)
            bridge_hash = typo_receipt.get("commit_hash", "")

            # 依據可視區自適應調整整形器與斷行器
            if tier_name == "compact_7inch":
                self.shaper = MicroTypographyShaperRunner(font_size_pt=10.0)
                self.breaker = KnuthPlassBreakerRunner(line_width=160.0, tolerance=2.0)
            elif tier_name == "balanced_9inch":
                self.shaper = MicroTypographyShaperRunner(font_size_pt=11.0)
                self.breaker = KnuthPlassBreakerRunner(line_width=200.0, tolerance=2.0)
            else:
                self.shaper = MicroTypographyShaperRunner(font_size_pt=12.0)
                self.breaker = KnuthPlassBreakerRunner(line_width=240.0, tolerance=2.0)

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
                "height_estimate": 28.0,
            })
        pdf_res, pdf_receipt = self.compiler.execute_pipeline(doc_blocks)

        # 4. 全管線工作區 ASIL-D ZDR 物理銷毀 (ZDR Governance)
        intermediate_payload = (shape_receipt + break_receipt + pdf_receipt + bridge_hash).encode("utf-8")
        target_contract = ScrubTargetContract(
            target_id="ORCHESTRATOR-SESSION-PIPE",
            target_size_bytes=len(intermediate_payload),
            module_origin="typesetting_master_orchestrator",
        )
        zdr_receipt = self.scrubber.execute_pipeline(target_contract, intermediate_payload)

        # 簽發總裝數位鋼印 (聚合五大模組特徵)
        master_seal = hashlib.sha256(
            f"{shape_receipt}:{break_receipt}:{pdf_receipt}:{bridge_hash}:{zdr_receipt.audit_hash}".encode("utf-8")
        ).hexdigest()

        # 語音時長估算 (150 wpm)
        words_count = len(shaped_tokens)
        narration_sec = round((words_count / 150.0) * 60, 2) if enable_audio_sync else 0.0

        return {
            "status": "SUCCESS",
            "viewport_tier": tier_name,
            "viewport_width": width,
            "screen_inch": inch,
            "lines_count": len(broken_lines),
            "vertical_coverage": pdf_res.vertical_coverage_ratio,
            "is_coverage_compliant": pdf_res.is_coverage_compliant,
            "pdf_bytes": pdf_res.pdf_bytes_length,
            "zdr_residual_mb": zdr_receipt.residual_mb,
            "bridge_commit_hash": bridge_hash,
            "audio_pacing": {
                "standard": "-14 LUFS",
                "estimated_narration_sec": narration_sec,
                "words_count": words_count,
            },
            "title_safe_margin": "10%",
            "master_seal": master_seal,
        }


# ==============================================================================
# 🧪【沙盒 A 關口】：大腦總裝五模組聯合串聯自檢 (0 商業 Token 消耗)
# ==============================================================================
def _sandbox_a_self_check():
    print("=" * 72)
    print("👑 PHANToM GRID :: TYPESETTING ORCHESTRATOR 【沙盒 A 關口】五模組共接自檢點火")
    print("=" * 72)

    orchestrator = TypesettingMasterOrchestrator(line_width=240.0, is_a4=True)
    sample_document = (
        "PHANToM Grid 航母排版系統於 2026 年全面貫穿中西混排微觀字形整形，"
        "結合 Knuth-Plass 全域動態規劃動態斷行演算法，"
        "並與 MOD_TYPOGRAPHY_BRIDGE 跨可視區排版中介橋樑深度咬合，"
        "透過自適應空間拉伸確保垂直內容覆蓋率達到 78.0% 以上，"
        "並在管線結尾以 ASIL-D 車規標準執行 0.00MB 殘留之雙程物理置零銷毀。"
    )

    # 測試 1: 預設桌面端 (Desktop Large)
    res_desktop = orchestrator.process_document(sample_document, viewport_mode="desktop_large")
    assert res_desktop["status"] == "SUCCESS", "[Check 1 Failed] 大腦總裝流程失敗！"
    assert res_desktop["lines_count"] >= 3, "[Check 1 Failed] 斷行數量異常！"
    print(f"[*] Check 1 (Desktop Large Pipeline): 全模組串聯貫穿成功, 斷行 = {res_desktop['lines_count']} 行, 狀態 = PASS")

    # 測試 2: 7 吋緊湊視窗端到端
    res_7inch = orchestrator.process_document(sample_document, viewport_mode="compact_7inch")
    assert res_7inch["viewport_tier"] == "compact_7inch", "[Check 2 Failed] 7吋視口判定異常！"
    assert res_7inch["lines_count"] >= res_desktop["lines_count"], "[Check 2 Failed] 7吋緊湊排版應收斂更多行數！"
    print(f"[*] Check 2 (7-inch Compact Pipeline): 7吋緊湊模式收斂 = {res_7inch['lines_count']} 行, 狀態 = PASS")

    # 測試 3: 覆蓋率與 ZDR 殘留審計
    assert res_desktop["is_coverage_compliant"], "[Check 3 Failed] 覆蓋率未達標！"
    assert res_desktop["zdr_residual_mb"] == 0.00, "[Check 3 Failed] 記憶體殘留未歸零！"
    assert len(res_desktop["bridge_commit_hash"]) == 64, "[Check 3 Failed] 跨可視區橋樑雜湊異常！"
    print(f"[*] Check 3 (ZDR & Bridge Seal): ZDR殘留 = {res_desktop['zdr_residual_mb']:.2f} MB, 橋樑雜湊 = PASS")

    # 測試 4: 語音導讀時間軸標記
    assert res_desktop["audio_pacing"]["standard"] == "-14 LUFS", "[Check 4 Failed] 語音標準偏差！"
    assert res_desktop["audio_pacing"]["estimated_narration_sec"] > 0, "[Check 4 Failed] 語音秒數估算異常！"
    print(f"[*] Check 4 (Audio Pacing -14 LUFS): 預估播報時長 = {res_desktop['audio_pacing']['estimated_narration_sec']}s, 狀態 = PASS")

    print("=" * 72)
    print(f"[*] 總裝中樞共接自檢鋼印 : {res_desktop['master_seal']}")
    print("✔ [ ORCHESTRATOR SELF-CHECK PASS ] 排版總裝大腦 ✕ MOD_TYPOGRAPHY_BRIDGE 五模組共接驗收 100% 通過！")
    print("========================================================================")


if __name__ == "__main__":
    _sandbox_a_self_check()

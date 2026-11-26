"""
PHANToM Grid :: CAD Sovereign Suite Subsystem 05
Unit Tests for Harness Schedule Engine (119-Wire Table Routing & Rule 96 AST Audit)
"""

import os
import sys
import pytest

TEST_DIR = os.path.dirname(os.path.abspath(__file__))
SUITE_ROOT = os.path.dirname(TEST_DIR)
SCHEDULE_DIR = os.path.join(SUITE_ROOT, "subsystems", "05_schedule")
if SCHEDULE_DIR not in sys.path:
    sys.path.insert(0, SCHEDULE_DIR)

from harness_schedule_engine import (
    HarnessScheduleEngine,
    run_standalone_test,
)


def test_harness_schedule_synthetic_routing():
    """驗證 119 迴路拓撲路由：108 條標準線路 100% 全通 + 11 條預留線"""
    engine = HarnessScheduleEngine()
    engine.load_synthetic_topology(num_wires=119)
    result = engine.route_all_wires()

    assert result["routed_standard"] == 108, "Should route exactly 108 standard wires"
    assert result["spare_wires"] == 11, "Should identify exactly 11 official spare wires"
    assert result["total"] == 119, "Total wires must equal 119"


def test_rule96_ast_compliance():
    """驗證 Rule 96 AST 語法樹檢查：0 特殊號碼特判、0 粗暴垂直保底"""
    engine = HarnessScheduleEngine()
    rule96 = engine.verify_rule96_compliance()

    assert rule96["rule96_pass"] is True, "Rule 96 compliance must pass 100%"
    assert len(rule96["adhoc_patch_hits"]) == 0, "Zero ad-hoc number patches allowed"
    assert rule96["zero_vertical_fallbacks"] is True


def test_autolisp_generation_and_zdr():
    """驗證 AutoLISP 指令檔生成與 2-Pass ZDR 物理置零 (0.00MB)"""
    engine = HarnessScheduleEngine()
    engine.load_synthetic_topology(num_wires=119)
    engine.route_all_wires()

    tmp_lsp = os.path.join(
        os.path.dirname(__file__), "..", "output", "test_schedule_out.lsp"
    )
    out_file = engine.generate_autolisp(tmp_lsp)

    assert os.path.exists(out_file), "LSP file must be generated"
    with open(out_file, "r", encoding="utf-8") as f:
        content = f.read()

    # 斷言核心安全裝甲關鍵字
    assert "WIRE_THUMBNAIL" in content
    assert "CLAYER" in content
    assert "DRAWORDER" in content
    assert "<= (car p10) 450.0" in content  # PITFALL-50 實體坐標隔離門禁
    assert "Row 118" in content  # 118 號線全格畫線無特判

    # 驗證 ZDR 置零
    residual = engine.purge_zdr()
    assert residual == 0.00, "ZDR residual must be exactly 0.00MB"

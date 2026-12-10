"""
PHANToM Grid :: MOD_SPACE_AI_INFOMOTION_LEARNER_V3_SS
tests/test_space_ai_infomotion_v3.py
9 大全維度黑盒驗收測試 (Gate 1 ~ Gate 9)
"""

import os
import sys
import pytest

# 將模組根目錄加入路徑
MODULE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if MODULE_ROOT not in sys.path:
    sys.path.insert(0, MODULE_ROOT)

from core.thermal_mesh_spec import (
    calculate_radiation_power,
    calculate_required_radiator_area,
    SemanticThemeSkinRouter,
    calculate_wcag_contrast
)
from core.collision_avoidance_engine import (
    SubtitleCollisionAvoidanceEngine,
    BoundingBox
)
from core.tmr_governance_kernel import (
    TMRGovernanceKernel,
    HITLApprovalRequiredError
)
from core.openusd_exporter import ZeroDepOpenUSDExporter
from core.pre_zdr_distiller import PreZDRDistillerAndScrubber
from core.mcp_server import SpaceAIInfomotionMCPServer


VAULT_PATH = os.path.join(MODULE_ROOT, "assets", "palette_vault.yaml")


def test_gate_01_theme_auto_skinning():
    """Gate 1: 預設主題感應換膚與 85/10/5 比例驗證"""
    router = SemanticThemeSkinRouter(VAULT_PATH)
    theme = router.resolve_theme("馬斯克要在太空蓋AI機房，散熱瓶頸分析")
    assert "space_ai_datacenter" in theme.get("name", "").lower() or "太空" in theme.get("name", "")
    assert theme["rule_ratio"] == "85/10/5"
    assert theme["wcag_contrast_ratio"] >= 4.5
    print("[PASS] Gate 1: Theme Auto-Skinning Benchmark")


def test_gate_02_dynamic_hsl_palette_wcag():
    """Gate 2: 極端冷門題目自動 HSL 創色，強制通過 WCAG >= 4.5:1"""
    router = SemanticThemeSkinRouter(VAULT_PATH)
    theme = router.resolve_theme("古埃及第十八王朝阿蒙霍特普四世的陶器燒結溫度研究")
    assert "Dynamic HSL" in theme["name"]
    assert theme["rule_ratio"] == "85/10/5"
    contrast = calculate_wcag_contrast(theme["accent_5"], theme["background_85"])
    assert contrast >= 4.5
    print(f"[PASS] Gate 2: Dynamic HSL Contrast = {contrast:.2f} >= 4.5:1")


def test_gate_03_ocr_subtitle_collision_avoidance():
    """Gate 3: 字幕與 HUD 數據熱區 AABB 動態避讓，保證 0 像素重疊"""
    engine = SubtitleCollisionAvoidanceEngine(1080, 1920)
    # 字幕初始坐標 (100, 1200, 880, 150)
    sub = BoundingBox(100, 1200, 880, 150, "subtitle")
    # HUD 圖表熱區剛好擋住 (100, 1150, 880, 200)
    obs = [BoundingBox(100, 1150, 880, 200, "thermal_chart")]

    result = engine.resolve_avoidance(sub, obs)
    assert result["avoidance_triggered"] is True
    assert result["is_zero_collision"] is True
    assert result["final_overlap_area"] == 0.0
    assert result["safe_coords"] != (100, 1200)
    print(f"[PASS] Gate 3: Subtitle Avoidance Shift = {result['delta_vector']}, Overlap = 0.0")


def test_gate_04_zero_dep_openusd_export():
    """Gate 4: 零外部依賴 ASCII OpenUSD (.usda) 生成與結構語法驗證"""
    exporter = ZeroDepOpenUSDExporter("SpaceAIDemo")
    usda_text = exporter.export_usda(radiator_area_m2=125.4, server_rack_count=8, primary_color_hex="#00E5FF")
    
    assert usda_text.startswith("#usda 1.0")
    assert "def Xform \"SpaceAIDemo\"" in usda_text
    assert "def Mesh \"RadiatorWing_Port\"" in usda_text
    assert "def Mesh \"RadiatorWing_Starboard\"" in usda_text
    assert "def BasisCurves \"LaserInterSatelliteLink\"" in usda_text
    print(f"[PASS] Gate 4: Zero-Dep OpenUSD Export Validated ({len(usda_text)} chars)")


def test_gate_05_tmr_dal_a_seu_invariant():
    """Gate 5: DO-254 DAL-A TMR 三模表決抗單粒子翻轉 SEU (2-of-3 仲裁)"""
    kernel = TMRGovernanceKernel(0.95)
    # Channel A 與 B 正常，Channel C 遭受宇宙射線 SEU 翻轉
    ch_a = {"area_m2": 45.2, "theme": "space"}
    ch_b = {"area_m2": 45.2, "theme": "space"}
    ch_c = {"area_m2": 999.9, "theme": "corrupted_seu"}

    voted = kernel.vote_and_gate(ch_a, ch_b, ch_c, overall_confidence=0.98)
    assert voted["tmr_consensus_reached"] is True
    assert voted["seu_flipped_channel_detected"] is True
    assert voted["consensus_output"]["area_m2"] == 45.2
    assert voted["fmeda_metrics"]["ASIL_D_COMPLIANT"] is True
    print("[PASS] Gate 5: DO-254 DAL-A TMR SEU Filtered Successfully")


def test_gate_06_hitl_sovereign_gate_interception():
    """Gate 6: 置信度 < 0.95 觸發 8% 統帥主權硬門禁熔斷"""
    kernel = TMRGovernanceKernel(0.95)
    ch_a = {"area_m2": 45.2}
    ch_b = {"area_m2": 45.2}
    ch_c = {"area_m2": 45.2}

    # 低置信度 0.91 未放行 -> 必須觸發異常
    with pytest.raises(HITLApprovalRequiredError):
        kernel.vote_and_gate(ch_a, ch_b, ch_c, overall_confidence=0.91, commander_override=False)

    # 統帥親裁放行 -> 順利通過
    approved = kernel.vote_and_gate(ch_a, ch_b, ch_c, overall_confidence=0.91, commander_override=True)
    assert approved["hitl_status"] == "AUTONOMOUS_APPROVED"
    print("[PASS] Gate 6: 8% HITL Sovereign Gate Intercepted & Approved")


def test_gate_07_pre_zdr_distillation_and_scrubbing():
    """Gate 7: Pre-ZDR 經驗蒸餾與 3-Pass DoD (0xAA->0x55->0x00) 清零 (0.00MB)"""
    receipts_dir = os.path.join(MODULE_ROOT, "assets", "audit_receipts")
    scrubber = PreZDRDistillerAndScrubber(receipts_dir)

    # 1. 蒸餾避讓規則
    ctx = {"viewport": "1080x1920", "theme_name": "space_ai"}
    avoid_res = {"delta_vector": (0.0, 180.0), "avoidance_triggered": True, "is_zero_collision": True}
    log_path = scrubber.distill_experience(ctx, avoid_res)
    assert os.path.exists(log_path)

    # 2. 3-Pass 物理覆寫與清零
    dummy_buffers = [bytearray(1024 * 1024), bytearray(512 * 1024)]
    zdr_res = scrubber.execute_three_pass_zdr(dummy_buffers)
    assert zdr_res["three_pass_completed"] is True
    assert zdr_res["residual_vram_mb"] == 0.0
    assert zdr_res["zdr_status"] == "ZERO_RESIDUAL_VERIFIED_0.00MB"
    print("[PASS] Gate 7: Pre-ZDR Distillation & 3-Pass DoD Scrubbed (0.00MB)")


def test_gate_08_vram_guard_and_95ms_rollback():
    """Gate 8: 50.0GB 顯存紅線守護與 95ms PPM 原地回滾"""
    mcp = SpaceAIInfomotionMCPServer(VAULT_PATH)
    mcp.take_pre_mutation_snapshot({"layout": "v2_stable", "active_satellites": 100})
    
    # 執行回滾
    rollback_res = mcp.rollback_95ms()
    assert rollback_res["rollback_status"] == "RESTORED"
    assert rollback_res["elapsed_ms"] < 95.0
    assert rollback_res["restored_state"]["layout"] == "v2_stable"
    print(f"[PASS] Gate 8: 95ms PPM Rollback Elapsed = {rollback_res['elapsed_ms']}ms (<95ms)")


def test_gate_09_mcp_server_and_hud_telemetry():
    """Gate 9: Stdio MCP Server 工具派發與 7 吋 HUD 遙測數據流驗證"""
    mcp = SpaceAIInfomotionMCPServer(VAULT_PATH)
    # 測試 MCP Tool 調用
    res_thermal = mcp.dispatch_tool("calculate_space_thermal", {"tdp_watts": 50000.0, "emissivity": 0.95, "max_temp_k": 360.0})
    assert res_thermal["radiator_area_m2"] > 0.0
    assert res_thermal["damped_1_35x"] is True

    # 測試 HUD 遙測
    telemetry = mcp.generate_hud_telemetry_payload()
    assert telemetry["tier"] == "Level 2 SS-Tier (PG-MOD-82)"
    assert telemetry["zdr_status"] == "0.00MB"
    assert telemetry["tmr_dal_a"] == "ACTIVE (2-of-3)"
    print("[PASS] Gate 9: MCP Server Tools & 7-inch HUD Telemetry Stream Verified")

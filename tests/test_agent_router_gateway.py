#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
測試 4D 混合雲智慧模型調度網關 2.1 (4-Dimensional Dynamic Trigger Protocol)
"""

import sys
from pathlib import Path

import pytest

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "src"))

from agent_router_gateway import HybridAgentRouter


@pytest.fixture
def router_instance():
    return HybridAgentRouter()


def test_router_config_and_protocol(router_instance):
    """驗證設定檔載入與 4D 協議區塊完整性"""
    cfg = router_instance.config
    assert "endpoints" in cfg
    assert "four_dimensional_trigger_protocol" in cfg
    proto = cfg["four_dimensional_trigger_protocol"]
    assert "dimension_1_privacy" in proto
    assert "dimension_2_vram_guard" in proto
    assert "dimension_3_task_profiles" in proto


def test_dimension_1_privacy_isolation(router_instance):
    """驗證維度一：機敏關鍵字強制鎖定本地 Ollama 離線隔離"""
    dec1 = router_instance.classify_task_4d(prompt="請分析這張 911976 汽車線束接頭圖紙與內部針腳")
    assert dec1["dimension_triggered"] == "DIMENSION_1_PRIVACY"
    assert dec1["recommended_provider"] == "ollama"
    assert dec1["is_sensitive"] is True

    dec2 = router_instance.classify_task_4d(
        prompt="請幫我備份伺服器私鑰與密碼設定", is_sensitive=True
    )
    assert dec2["recommended_provider"] == "ollama"


def test_dimension_2_vram_offload(router_instance):
    """驗證維度二：本機重載壓測時強制全雲端卸載"""
    dec = router_instance.classify_task_4d(prompt="計算矩陣運算", simulate_heavy_load=True)
    assert dec["dimension_triggered"] == "DIMENSION_2_VRAM_OFFLOAD"
    assert dec["recommended_provider"] == "groq"


def test_dimension_3_task_profiles(router_instance):
    """驗證維度三：依幾何長度與任務類型精準分流"""
    # 3.1 短代碼 -> Groq
    dec_code = router_instance.classify_task_4d(prompt="寫一個 Python 費氏數列函式並附帶單元測試")
    assert dec_code["recommended_provider"] == "groq"
    assert dec_code["target_agent"] == "Agent_Coder"

    # 3.2 深度架構 / 白皮書 -> Google AI Studio
    dec_spec = router_instance.classify_task_4d(
        prompt="請依據四圖一表架構白皮書標準，推演具身智能系統之潛在因果世界模型"
    )
    assert dec_spec["recommended_provider"] == "google_ai_studio"
    assert dec_spec["target_agent"] == "Agent_DeepSeek"

    # 3.3 代碼審查 -> Groq Reviewer
    dec_rev = router_instance.classify_task_4d(
        prompt="請審查這段程式碼的 AST 語法與潛在漏洞，執行 lint check"
    )
    assert dec_rev["recommended_provider"] == "groq"
    assert dec_rev["target_agent"] == "Agent_Reviewer"


def test_smart_dispatch_live(router_instance):
    """驗證 smart_dispatch 實體端到端自動調度執行"""
    res = router_instance.smart_dispatch(prompt="Reply with exactly: SMART_ROUTER_ACTIVE")
    assert res["status"] == "SUCCESS"
    assert "trigger_decision" in res
    assert res["cost_usd"] == 0.00
    assert len(res["content"]) > 0

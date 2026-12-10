# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-OMNI-HAND
全軍現役 26 員將士「萬能操控之手」共接大驗收 (test_all_agents_hand_integration.py)
(小幫手已奉統帥聖諭正式除名，剝奪配裝權)
"""
import sys
from pathlib import Path

# Ensure UTF-8
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agent_hand_bridge import get_agent_hand

# 全軍現役 26 員名冊 (統帥 1 員 + 22 正式 AI 將士 + 3 外傭 Bob)
ALL_26_ACTIVE_AGENTS = [
    "Supreme_Commander_Jack_Hu",
    "Agent_Secretary_Xiaomi",
    "Sapper_Bob_01_ToolForge",
    "Sapper_Bob_02_CinemaVFX",
    "Sapper_Bob_03_SandboxDMZ",
    "Agent_Coder_Xiaokai",
    "Agent_DeepAlgo_Xiaoshen",
    "Agent_Reviewer_Xiaoma",
    "Agent_DesktopOps_Xiaoti",
    "Agent_LocalVision_Xiaoshi",
    "Agent_Pollen_Xiaofen",
    "Agent_Fizz_Xiaolei",
    "Agent_Honey_Xiaofeng",
    "Agent_Envoy_Xiaoan",
    "Agent_Cloud_Xiaoyun",
    "Agent_Grok_Xiaowu",
    "Agent_Perplexity_Xiaohuo",
    "Agent_Copilot_Xiaozhi",
    "Agent_ChatbotAI_Xiaobo",
    "Agent_Genspark_Xiaoxing",
    "Agent_ChatGPT_Xiaotong",
    "Agent_Shield_Xiaodun",
    "Agent_Sentinel_Xiaoshao",
    "Agent_Chameleon_Xiaoyou",
    "Mini_Gemini_Xiaoxiaomi",
    "Chief_Kernel_Pioneer_Xiaoke"
]

def test_all_26_active_agents_have_hands():
    print("=" * 80)
    print("🦾 PHANToM GRID :: 全軍現役 26 員將士「萬能操控之手」共接裝配大典驗收")
    print("=" * 80)

    for idx, agent_name in enumerate(ALL_26_ACTIVE_AGENTS, 1):
        hand = get_agent_hand(agent_name)
        assert hand is not None
        assert hand.agent_name == agent_name

        # 每個 Agent 操控不同領域軟體自測
        target_app = "maya" if "Bob_02" in agent_name or "Xiaoshi" in agent_name else \
                     "autocad" if "Xiaokai" in agent_name or "Bob_01" in agent_name else \
                     "blender" if "Xiaolei" in agent_name or "Xiaotong" in agent_name else \
                     "ffmpeg"

        res = hand.operate(app_name=target_app, task_intent="執行標準任務指令", mock_mode=True)
        assert res["hand_status"] == "OPERATIONAL"
        assert res["execution_result"]["execution_status"] == "SUCCESS"
        assert res["execution_result"]["vram_passed"] is True
        assert res["execution_result"]["zdr_audit"]["zdr_cleared"] is True

        print(f"[{idx:02d}/26] {agent_name:<30} ➔ 手部已激活！操控 {target_app:<8} ➔ [OK]")

    print("=" * 80)
    print("🎉 [100% ALL PASS] 全軍現役 26 員將士 100% 全員成功裝配專屬「萬能操控之手」！")
    print("=" * 80)

if __name__ == "__main__":
    test_all_26_active_agents_have_hands()

# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-OMNI-HAND (09_Showcase_Demos)
實戰展示範例三：一鍵調用 AutoCAD 自動排版接插件向量工程圖 (demo_03_auto_cad_schematic.py)
"""
import sys
from pathlib import Path

# Ensure UTF-8
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agent_hand_bridge import get_agent_hand

def run_cad_demo():
    print("=" * 80)
    print("📐 [DEMO 03] 萬能操控之手 ➔ 自動調度 AutoCAD 繪製具身接插件線路圖")
    print("=" * 80)

    # 1. 召喚三辦首席先鋒小開的神手
    xiaokai_hand = get_agent_hand("Agent_Coder_Xiaokai")
    print(f"[*] 調度者: {xiaokai_hand.agent_name} ({xiaokai_hand.agent_id})")

    # 2. 下達操控意圖
    intent = "自動建立 16-pin 車規級防水接插件向量排版，標註毫米級接腳座標，空腳 100% 物理拋棄"
    print(f"[*] 任務意圖: {intent}")

    # 3. 執行手部驅動
    result = xiaokai_hand.operate(app_name="autocad", task_intent=intent, mock_mode=True)

    print("\n[✔ 執行回執]:")
    print(f"  - 激活通道: {result['execution_result']['resolved_channel']}")
    print(f"  - 執行狀態: {result['execution_result']['execution_status']}")
    print(f"  - 50GB 顯存檢驗: {'通過 (HEADROOM SAFE)' if result['execution_result']['vram_passed'] else '超標'}")
    print(f"  - ZDR 物理銷毀: {'0.00 MB 殘留 (CLEAN)' if result['execution_result']['zdr_audit']['zdr_cleared'] else 'FAIL'}")
    print("=" * 80)

if __name__ == "__main__":
    run_cad_demo()

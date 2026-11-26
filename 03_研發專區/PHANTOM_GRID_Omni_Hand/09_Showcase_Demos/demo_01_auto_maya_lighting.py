# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-OMNI-HAND (09_Showcase_Demos)
實戰展示範例一：自然語言命 Maya 自動建立 3D 攝影機與三點照明 (demo_01_auto_maya_lighting.py)
"""
import sys
from pathlib import Path

# Ensure UTF-8
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agent_hand_bridge import get_agent_hand

def run_maya_demo():
    print("=" * 80)
    print("🎬 [DEMO 01] 萬能操控之手 ➔ 自動驅動 Autodesk Maya 3D 布光與攝影機")
    print("=" * 80)

    # 1. 召喚視效多模態工兵 Bob 2 的專屬神手
    bob_hand = get_agent_hand("Sapper_Bob_02_CinemaVFX")
    print(f"[*] 調度者: {bob_hand.agent_name} ({bob_hand.agent_id})")

    # 2. 下達操控意圖
    intent = "建立 35mm 院線級電影攝影機，並在目標座標 (0, 1.5, 0) 自動布建 500W 主光、250W 補光與 300W 輪廓光"
    print(f"[*] 任務意圖: {intent}")

    # 3. 執行手部驅動
    result = bob_hand.operate(app_name="maya", task_intent=intent, mock_mode=True)

    print("\n[✔ 執行回執]:")
    print(f"  - 激活通道: {result['execution_result']['resolved_channel']}")
    print(f"  - 執行狀態: {result['execution_result']['execution_status']}")
    print(f"  - 50GB 顯存檢驗: {'通過 (HEADROOM SAFE)' if result['execution_result']['vram_passed'] else '超標'}")
    print(f"  - ZDR 物理銷毀: {'0.00 MB 殘留 (CLEAN)' if result['execution_result']['zdr_audit']['zdr_cleared'] else 'FAIL'}")
    print("=" * 80)

if __name__ == "__main__":
    run_maya_demo()

# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-OMNI-HAND (09_Showcase_Demos)
實戰展示範例二：一鍵驅動好萊塢 4K 院線引擎與 FFmpeg 壓製 (demo_02_auto_cinema_4k.py)
"""
import sys
from pathlib import Path

# Ensure UTF-8
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agent_hand_bridge import get_agent_hand

def run_cinema_demo():
    print("=" * 80)
    print("🎬 [DEMO 02] 萬能操控之手 ➔ 自動調度好萊塢 4K 院線引擎與無頭轉碼")
    print("=" * 80)

    # 1. 召喚視覺前哨特派員小視的神手
    xiaoshi_hand = get_agent_hand("Agent_LocalVision_Xiaoshi")
    print(f"[*] 調度者: {xiaoshi_hand.agent_name} ({xiaoshi_hand.agent_id})")

    # 2. 下達操控意圖
    intent = "render_scene_4k: 依照 2.39:1 CinemaScope 畫幅與 ACES 2.0 色彩空間渲染母帶並以 FFmpeg 輸出 1440P 60FPS"
    print(f"[*] 任務意圖: {intent}")

    # 3. 執行手部驅動
    result = xiaoshi_hand.operate(app_name="ffmpeg", task_intent=intent, mock_mode=True)

    print("\n[✔ 執行回執]:")
    print(f"  - 激活通道: {result['execution_result']['resolved_channel']}")
    print(f"  - 執行狀態: {result['execution_result']['execution_status']}")
    print(f"  - 50GB 顯存檢驗: {'通過 (HEADROOM SAFE)' if result['execution_result']['vram_passed'] else '超標'}")
    print(f"  - ZDR 物理銷毀: {'0.00 MB 殘留 (CLEAN)' if result['execution_result']['zdr_audit']['zdr_cleared'] else 'FAIL'}")
    print("=" * 80)

if __name__ == "__main__":
    run_cinema_demo()

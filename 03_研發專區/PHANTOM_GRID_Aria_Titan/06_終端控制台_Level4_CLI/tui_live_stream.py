# -*- coding: utf-8 -*-
"""
PG-TITAN-TUI: 即時 60 FPS 動態渲染體驗器 (tui_live_stream.py)
支援鍵盤 'q' 隨時退出、動態遙測心跳波動、終端清屏防撕裂
"""
import os
import sys
import time
import math
import msvcrt
from terminal_ui_dashboard import WallStreetTUIDashboard

def run_live():
    # 隱藏光標並初始化
    sys.stdout.write("\033[?25l")
    dash = WallStreetTUIDashboard(width=120, height=24)
    tick = 0
    try:
        while True:
            # 檢查鍵盤輸入 (非阻塞，按 'q' 隨時退出)
            if msvcrt.kbhit():
                key = msvcrt.getch().decode('utf-8', errors='ignore').lower()
                if key in ['q', '\x03']: # 'q' 或 Ctrl+C
                    break

            tick += 1
            # 模擬微秒級時空遙測動態波動
            sim_vram = 41.5 + math.sin(tick * 0.1) * 1.5
            sim_lat = 0.0018 + (math.cos(tick * 0.15) + 1.0) * 0.0003
            sim_jitter = 32 + int(math.sin(tick * 0.2) * 8)
            sim_overlap = 88.0 + math.sin(tick * 0.08) * 1.2

            telemetry = {
                "vram": sim_vram,
                "latency": sim_lat,
                "jitter": sim_jitter,
                "overlap": sim_overlap
            }

            frame = dash.render_frame(telemetry)
            # 使用 ANSI 游標歸位，達成 60 FPS 無閃爍刷新
            sys.stdout.write("\033[H" + frame)
            sys.stdout.flush()
            time.sleep(0.0166) # 60 FPS 幀間隔

    finally:
        # 還原光標與顏色，物理安全退場
        sys.stdout.write("\033[?25h\033[0m\n")
        sys.stdout.flush()
        print("\n✔ [ TUI LIVE EXIT ] 統帥退出即時渲染，終端環境與光標已 100% 安全復位！\n")

if __name__ == "__main__":
    run_live()
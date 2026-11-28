#!/usr/bin/env python3
"""
PG-MOD-31-DYNAMIC-DIAGRAM :: Level 4 Sovereign Master CLI
Interactive 3D Dynamic Diagram Synthesizer (60 FPS / 2.5D Isometric / Token Cake)
"""

import os
import sys
import webbrowser
from pathlib import Path

# Workspace Root
MODULE_ROOT = Path(__file__).resolve().parent
WORKSPACE_ROOT = MODULE_ROOT.parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from src.engine.dynamic_renderer import DynamicDiagramEngine
from src.engine.showcase_tri_brain import save_showcase_artifacts


def print_banner():
    print("""
================================================================================
  PHANToM GRID :: PG-MOD-31-DYNAMIC-DIAGRAM (SOVEREIGN MASTER CLI)
  3D Dynamic Diagram Synthesizer & 60 FPS Token Cake & Isometric Hierarchy
================================================================================
""")


def menu():
    print_banner()
    engine = DynamicDiagramEngine()

    while True:
        print("\n--- [ PG-MOD-31 控制選單 ] ---")
        print("  [1] 🚀 一鍵生成並預覽「三大腦全域立體流動戰情圖」(60 FPS 粒子通電)")
        print("  [2] 🎂 一鍵生成「3D 蛋糕立體 Token 消耗比例圖」(Token Cake 扇區分離)")
        print("  [3] 🏛️ 一鍵生成「2.5D 等距安全架構金字塔」(Isometric Pyramid)")
        print("  [4] 🧪 執行四大硬門禁全要素自動化驗收 (PASS Gate 1~4 & ZDR 0.00MB)")
        print("  [0] 🚪 退出控制台")

        choice = input("\n請選擇操作 [0-4]: ").strip()

        if choice == "1":
            print("\n[*] 正在合成「三大腦全域立體流動戰情圖」...")
            p = save_showcase_artifacts()
            print(f"[+] 戰情圖已成功生成: {p}")
            webbrowser.open(f"file:///{os.path.abspath(p)}")
            print("[+] 已為統帥自動開啟瀏覽器 60 FPS 互動展示！")

        elif choice == "2":
            print("\n[*] 正在合成「3D 蛋糕立體 Token 消耗比例圖」...")
            out_p = MODULE_ROOT / "static" / "3d_token_cake_diagram.html"
            engine.export_diagram_file({}, "cake", str(out_p))
            print(f"[+] 3D 蛋糕圖已生成: {out_p}")
            webbrowser.open(f"file:///{os.path.abspath(out_p)}")
            print("[+] 已開啟 3D Token Cake 展示！")

        elif choice == "3":
            print("\n[*] 正在合成「2.5D 等距安全架構金字塔」...")
            out_p = MODULE_ROOT / "static" / "3d_pyramid_hierarchy.html"
            engine.export_diagram_file({}, "pyramid", str(out_p))
            print(f"[+] 2.5D 金字塔已生成: {out_p}")
            webbrowser.open(f"file:///{os.path.abspath(out_p)}")
            print("[+] 已開啟 2.5D Pyramid 展示！")

        elif choice == "4":
            print("\n[*] 正在執行四大硬門禁驗收測試...")
            from tests.test_closure import test_atomic_closure_gates
            test_atomic_closure_gates()

        elif choice == "0":
            print("\n[+] 退出控制台。統帥休整第一！")
            break
        else:
            print("無效選擇，請重新輸入。")


if __name__ == "__main__":
    menu()

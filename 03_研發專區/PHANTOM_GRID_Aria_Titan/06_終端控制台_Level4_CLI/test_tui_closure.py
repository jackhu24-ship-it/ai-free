# -*- coding: utf-8 -*-
"""
PG-TITAN-TUI: Step 3 幾何與生命週期閉環測試 (test_tui_closure.py)
"""
from terminal_ui_dashboard import WallStreetTUIDashboard

def test_closure_1_visual_geometry_and_coverage():
    dash = WallStreetTUIDashboard(width=120, height=24)
    telemetry = {"vram": 42.0, "latency": 0.0019, "jitter": 35, "overlap": 88.5}
    frame = dash.render_frame(telemetry)
    lines = frame.split("\n")
    coverage = (len(lines) / 24) * 100
    assert coverage >= 78.0, f"Vertical coverage {coverage:.1f}% lower than 78% gate!"
    assert "COMMANDER JACK HU" in frame, "Commander badge missing!"
    assert "SEC XIAOMI" in frame, "Secretary co-signing signature missing!"

def test_closure_2_three_column_layout_integrity():
    dash = WallStreetTUIDashboard(width=120, height=24)
    frame = dash.render_frame({})
    assert "[MODULES TOPOLOGY]" in frame, "Left column header missing!"
    assert "[4D GEOMETRY CANVAS]" in frame, "Center column header missing!"
    assert "[MICRO-TELEMETRY]" in frame, "Right column header missing!"
    assert "ZDR Residual: 0.00 MB [CLEAN]" in frame, "ZDR telemetry indicator missing!"

def test_closure_3_safe_ansi_reset():
    dash = WallStreetTUIDashboard(width=120, height=24)
    frame = dash.render_frame({})
    assert "\033[0m" in frame, "ANSI reset code missing!"

if __name__ == "__main__":
    print("=" * 70)
    print("🛡️ PG-TITAN-TUI :: Step 3 三大幾何閉環自動化驗證啟動")
    print("=" * 70)
    test_closure_1_visual_geometry_and_coverage()
    print("[*] 閉環一 (§3.3 幾何天規 ✕ 覆蓋率 >= 78% ✕ 銘牌保護) : PASS [✔]")
    test_closure_2_three_column_layout_integrity()
    print("[*] 閉環二 (華爾街三欄機構量化佈局 ✕ ZDR 燈號)        : PASS [✔]")
    test_closure_3_safe_ansi_reset()
    print("[*] 閉環三 (ANSI 逃逸防禦 ✕ 終端防撕裂復位)          : PASS [✔]")
    print("=" * 70)
    print("✔ [ ALL 3 CLOSURES 100% PASS ] TUI 三大閉環全部合格，無死角通關！")
    print("=" * 70)
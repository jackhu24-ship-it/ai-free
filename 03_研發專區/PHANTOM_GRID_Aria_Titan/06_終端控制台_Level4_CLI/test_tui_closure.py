# -*- coding: utf-8 -*-
"""
PG-TITAN-TUI: Step 3 幾何與生命週期閉環測試 (test_tui_closure.py)
模組代號: PG-TITAN-TUI / PG-MOD-16-TUI
閉環項目:
  1. §3.3 視覺天規 ✕ 垂直覆蓋率 >= 78.0% ✕ 統帥銘牌安全隔離
  2. 華爾街三欄機構量化佈局 ✕ 4D 時空畫布 ✕ ZDR 遙測燈號
  3. ANSI 色彩防撕裂復位 ✕ 60 FPS 確定性延遲 (<=5.0ms) ✕ ZDR 物理銷毀 0.00MB
"""
import sys
import time

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from tui_dashboard_spec import TUIDashboardConfig, TUIDashboardSpec
from tui_dashboard_runner import TUIDashboardRunner
from terminal_ui_dashboard import WallStreetTUIDashboard

def test_closure_1_visual_geometry_and_coverage():
    runner = TUIDashboardRunner()
    telemetry = {"vram": 42.0, "latency": 0.0019, "jitter": 35.0, "overlap": 88.5}
    frame = runner.render_frame(telemetry)
    
    spec = TUIDashboardSpec()
    res = spec.validate_geometry(frame)
    
    assert res.passed, f"Geometry validation failed: {res.details}"
    assert res.vertical_coverage >= 0.78, f"Vertical coverage {res.vertical_coverage:.2%} lower than 78%!"
    assert res.nameplate_safe, "Commander Jack Hu or Secretary Xiaomi nameplate missing/truncated!"
    assert "COMMANDER JACK HU" in frame, "Commander Jack Hu badge missing!"
    assert "SEC XIAOMI" in frame, "Secretary Xiaomi signature missing!"

def test_closure_2_three_column_layout_integrity():
    runner = TUIDashboardRunner()
    frame = runner.render_frame({})
    
    spec = TUIDashboardSpec()
    res = spec.validate_geometry(frame)
    assert res.three_column_valid, "Three-column layout headers invalid!"
    
    assert "[MODULES TOPOLOGY]" in frame, "Left column header missing!"
    assert "[4D GEOMETRY CANVAS]" in frame, "Center column header missing!"
    assert "[MICRO-TELEMETRY]" in frame, "Right column header missing!"
    assert "ZDR Residual: 0.00 MB [CLEAN]" in frame, "ZDR telemetry indicator missing!"

def test_closure_3_safe_ansi_reset_and_zdr():
    runner = TUIDashboardRunner()
    latencies = []
    
    # 100 輪高頻渲染延遲驗證
    for i in range(100):
        t0 = time.perf_counter()
        f = runner.render_frame({"vram": 40.0 + (i % 20) * 0.1})
        latencies.append((time.perf_counter() - t0) * 1000.0)
    
    spec = TUIDashboardSpec()
    assert spec.validate_performance(latencies), "Performance latency exceeded 5.0ms threshold!"
    
    # ANSI 復位符號驗證
    assert f.endswith("\033[0m"), "ANSI reset code missing at frame end!"
    
    # ZDR 物理銷毀覆寫驗證
    residual = runner.scrub_buffers()
    assert residual == 0.0, f"ZDR scrub residue {residual} != 0.00MB!"
    assert runner._last_frame_buffer is None, "Frame buffer pointer was not nulled!"

if __name__ == "__main__":
    print("=" * 70)
    print("🛡️ PG-TITAN-TUI :: Step 3 三大幾何閉環自動化驗證啟動")
    print("=" * 70)
    test_closure_1_visual_geometry_and_coverage()
    print("[*] 閉環一 (§3.3 幾何天規 ✕ 覆蓋率 >= 78% ✕ 銘牌保護) : PASS [✔]")
    test_closure_2_three_column_layout_integrity()
    print("[*] 閉環二 (華爾街三欄機構量化佈局 ✕ ZDR 燈號)        : PASS [✔]")
    test_closure_3_safe_ansi_reset_and_zdr()
    print("[*] 閉環三 (ANSI 逃逸防禦 ✕ 60 FPS 延遲 ✕ ZDR 物理清零) : PASS [✔]")
    print("=" * 70)
    print("✔ [ ALL 3 CLOSURES 100% PASS ] TUI 三大閉環全部合格，無死角通關！")
    print("=" * 70)
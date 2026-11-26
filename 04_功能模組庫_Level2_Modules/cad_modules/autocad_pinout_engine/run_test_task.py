# -*- coding: utf-8 -*-
"""
PHANToM Grid :: PG-MOD-CAD-01 (autocad_pinout_engine)
Step 4: 任務級黑盒雙場景自動化驗收腳本 (run_test_task.py)
Scenario A (黃金常規 24 Pin 接插件) ✕ Scenario B (三大混沌故障注入熔斷)
"""

import sys
import time
from pinout_runner import PinoutEngineRunner, SelectionOverflowMeltdown


def run_scenario_a():
    print("[*] 啟動 Scenario A: 黃金基準 24 Pin 接插件排版常規流動...")
    runner = PinoutEngineRunner(scale_factor=0.5)
    
    # 構造 24-Pin 插頭：16 個接線 (帶標籤)、8 個未標註空腳 (NC)
    # 節距設為 10.0mm，確保在 5.0mm 搜尋鄰域內文字精確一對一綁定
    entities = []
    for i in range(1, 17):
        cx = 10.0 * i
        cy = 30.0
        entities.append({"type": "CIRCLE", "x": cx, "y": cy, "r": 1.2, "handle": f"0x20{i:02X}"})
        entities.append({"type": "TEXT", "x": cx + 1.0, "y": cy + 1.0, "text": f"P{i:02d}"})
    
    # 注入 8 顆無標籤空腳
    for i in range(17, 25):
        cx = 10.0 * i
        cy = 30.0
        entities.append({"type": "CIRCLE", "x": cx, "y": cy, "r": 1.2, "handle": f"0x20{i:02X}"})

    t0 = time.perf_counter()
    res = runner.process_connector_layout(entities, table_origin=(350.0, 50.0))
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    assert res.total_pins_scanned == 24, f"總掃描引腳數不符: {res.total_pins_scanned} != 24"
    assert res.active_pins_count == 16, f"有效引腳應精準過濾為 16 顆，實得: {res.active_pins_count}"
    assert res.empty_pins_dropped == 8, f"未編號空腳應精準物理排除 8 顆，實得: {res.empty_pins_dropped}"
    assert res.zdr_leak_bytes == 0, "ZDR 記憶體洩漏量不為 0"
    
    print(f"    ├─ 總掃描: {res.total_pins_scanned} | 有效排版: {res.active_pins_count} | 空腳過濾: {res.empty_pins_dropped}")
    print(f"    ├─ 耗時: {elapsed_ms:.3f} ms | 縮放倍率: {res.scale_applied}x")
    print(f"    └─ 收執存證: {res.receipt_hash}")
    print("✔ [ SCENARIO A PASS ] 黃金基準常規排版驗收 100% 通過！\n")
    return res.receipt_hash


def run_scenario_b():
    print("[*] 啟動 Scenario B: 極限混沌故障注入壓測 (三維異常)...")
    
    # 故障注入 1: 選集超過 2000 個圖元觸發硬熔斷
    print("    ├─ [CHAOS 1] 注入 2500 個圖元選集突波...")
    runner = PinoutEngineRunner()
    giant_entities = [{"type": "CIRCLE", "x": float(i), "y": 0.0} for i in range(2500)]
    try:
        runner.process_connector_layout(giant_entities)
        raise AssertionError("未能攔截 2500 圖元超標！")
    except SelectionOverflowMeltdown:
        print("    │  └─ [PASS] 硬熔斷器即刻熔斷，圖紙處理拒絕完畢。")

    # 故障注入 2: 文字距離 7.5mm (接近 8.0mm 邊界) 觸發 1.35x 剛性阻尼
    print("    ├─ [CHAOS 2] 注入 7.5mm 邊緣文字距離 (幾何漂移)...")
    drift_runner = PinoutEngineRunner()
    drift_entities = [
        {"type": "CIRCLE", "x": 100.0, "y": 100.0, "r": 1.5},
        {"type": "TEXT", "x": 107.5, "y": 100.0, "text": "WARNED_PIN"}
    ]
    drift_runner.process_connector_layout(drift_entities)
    assert drift_runner.damping_scalar == 1.35, "未注入 1.35x 剛性幾何阻尼！"
    print("    │  └─ [PASS] 1.35x 剛性幾何阻尼修復因子精準激活。")

    # 故障注入 3: 全為無標籤空腳
    print("    ├─ [CHAOS 3] 注入 12 顆全為空腳之插頭幾何...")
    empty_runner = PinoutEngineRunner()
    empty_entities = [{"type": "CIRCLE", "x": float(i * 10), "y": 0.0} for i in range(12)]
    empty_res = empty_runner.process_connector_layout(empty_entities)
    assert empty_res.active_pins_count == 0, "空腳未全數排除"
    assert empty_res.empty_pins_dropped == 12, "空腳計數異常"
    print("    │  └─ [PASS] 12 顆空腳 100% 物理過濾，零無效導線生成。")

    print("✔ [ SCENARIO B PASS ] 三大極限混沌故障注入防禦 100% 通過！\n")


if __name__ == "__main__":
    print("======================================================================")
    print("👑 PHANToM GRID :: PG-MOD-CAD-01 STEP 4 任務級黑盒驗收")
    print("======================================================================\n")
    receipt = run_scenario_a()
    run_scenario_b()
    print("======================================================================")
    print("🏆 [ ALL TESTS 100% PASS ] PG-MOD-CAD-01 全生命週期圓滿竣工！")
    print(f"🎖️ 審計鋼印: {receipt}")
    print("======================================================================")
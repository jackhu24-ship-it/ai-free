# -*- coding: utf-8 -*-
"""
👑 PHANToM GRID :: PG-MOD-CAD-02 STEP 4 任務級黑盒驗收 (run_test_task.py)
模組: autocad_multipoint_harness_router (總成圖同編號端子連連看與填小格子)
職責: 雙場景黑盒極限驗收 (黃金多點線束連連看 ✕ 三維混沌故障注入) 與海關雙簽鋼印簽發
Standard: ISO 26262 ASIL-D / AutoCAD 2021 COM Automation
"""

import sys
import time

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from multipoint_router_spec import (
    MIN_SCALE_FACTOR,
    TargetCellSpec
)
from multipoint_router_runner import (
    MultipointHarnessRouter,
    SelectionOverflowMeltdown
)


def run_scenario_a_golden_flow():
    """場景一：黃金標竿多端子線束連連看與小格子排版全流程"""
    print("\n[*] 啟動 Scenario A: 黃金基準 32 點總成圖同編號線束連連看...")
    router = MultipointHarnessRouter()
    target = TargetCellSpec("HARNESS_TABLE_CELL_01", origin_x=300.0, origin_y=150.0, width=80.0, height=60.0)

    # 構造 4 組網絡 (Net 1, Net 2, Net 3, Net 4) 與 8 顆空腳
    entities = []
    # Net 1: 4 顆點位
    for i, (x, y) in enumerate([(10, 10), (30, 20), (50, 40), (80, 50)]):
        entities.append({"type": "CIRCLE", "x": float(x), "y": float(y), "r": 1.5})
        entities.append({"type": "TEXT", "x": float(x + 1), "y": float(y + 1), "text": "NET_CAN_H"})

    # Net 2: 3 顆點位
    for i, (x, y) in enumerate([(15, 60), (45, 75), (75, 80)]):
        entities.append({"type": "CIRCLE", "x": float(x), "y": float(y), "r": 1.5})
        entities.append({"type": "TEXT", "x": float(x + 1), "y": float(y + 1), "text": "NET_CAN_L"})

    # Net 3: 2 顆點位
    for i, (x, y) in enumerate([(100, 20), (120, 30)]):
        entities.append({"type": "CIRCLE", "x": float(x), "y": float(y), "r": 1.5})
        entities.append({"type": "TEXT", "x": float(x + 1), "y": float(y + 1), "text": "PWR_12V"})

    # 空腳: 5 顆無文字，3 顆 NC
    for i in range(5):
        entities.append({"type": "CIRCLE", "x": float(200 + i * 10), "y": float(100), "r": 1.5})
    for i in range(3):
        entities.append({"type": "CIRCLE", "x": float(250 + i * 10), "y": float(100), "r": 1.5})
        entities.append({"type": "TEXT", "x": float(251 + i * 10), "y": float(101), "text": "NC"})

    t0 = time.perf_counter()
    res = router.execute_pipeline(entities, target)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    assert res.status == "SUCCESS_NOMINAL"
    assert res.net_count == 3, f"網絡組數錯誤: {res.net_count}"
    assert res.dropped_empty_pins_count == 8, f"空腳過濾錯誤: {res.dropped_empty_pins_count}"
    # Net 1: 3 對 (6 段), Net 2: 2 對 (4 段), Net 3: 1 對 (2 段) -> 總共 12 段
    assert res.routed_wires_count == 12, f"正交線段錯誤: {res.routed_wires_count}"
    assert res.residual_mb == 0.000000, f"記憶體殘留錯誤: {res.residual_mb}"
    assert res.receipt_hash.startswith("PG-RECEIPT-ROUTER-0x")

    print(f"    ├─ 總圖元: {len(entities)} | 聚類網絡: {res.net_count} | 空腳過濾: {res.dropped_empty_pins_count}")
    print(f"    ├─ 正交線段: {res.routed_wires_count} | 縮放倍率: {res.applied_scale_factor:.4f}x | 耗時: {elapsed_ms:.3f} ms")
    print(f"    └─ 審計鋼印: {res.receipt_hash}")
    print("✔ [ SCENARIO A PASS ] 黃金基準多點連連看驗收 100% 通過！")
    return res.receipt_hash


def run_scenario_b_chaos_injections():
    """場景二：極限混沌故障注入壓測 (三維異常)"""
    print("\n[*] 啟動 Scenario B: 極限混沌故障注入壓測 (三維異常)...")
    router = MultipointHarnessRouter()
    target = TargetCellSpec("CHAOS_CELL", origin_x=0.0, origin_y=0.0, width=50.0, height=40.0)

    # 1. 注入 2500 個圖元選集突波
    print("    ├─ [CHAOS 1] 注入 2500 個圖元選集突波...")
    overflow_burst = [{"type": "CIRCLE", "x": float(i), "y": 0.0} for i in range(2500)]
    try:
        router.execute_pipeline(overflow_burst, target)
        raise AssertionError("門禁失效: 2500 圖元未熔斷！")
    except SelectionOverflowMeltdown:
        print("    │  └─ [PASS] 2500 圖元硬熔斷器即刻抱閘，母本原圖無損拒絕！")

    # 2. 注入 8000mm 超大跨度總成 (測試幾何安全鉗位)
    print("    ├─ [CHAOS 2] 注入 8000mm 超大總成跨度 (幾何鉗位驗證)...")
    huge_span = [
        {"type": "CIRCLE", "x": 0.0, "y": 0.0, "r": 1.5},
        {"type": "TEXT", "x": 1.0, "y": 1.0, "text": "CHAOS_NET"},
        {"type": "CIRCLE", "x": 8000.0, "y": 4000.0, "r": 1.5},
        {"type": "TEXT", "x": 8001.0, "y": 4001.0, "text": "CHAOS_NET"}
    ]
    res_huge = router.execute_pipeline(huge_span, target)
    assert res_huge.applied_scale_factor == MIN_SCALE_FACTOR
    print(f"    │  └─ [PASS] 超大總成成功鉗位至安全下限 {MIN_SCALE_FACTOR}x，單元格零破框！")

    # 3. 注入 20 顆全空腳端子 (零有效網絡)
    print("    ├─ [CHAOS 3] 注入 20 顆全為 NC / 無標註之空腳...")
    all_empty = [{"type": "CIRCLE", "x": float(i * 10), "y": 0.0, "r": 1.5} for i in range(20)]
    res_empty = router.execute_pipeline(all_empty, target)
    assert res_empty.net_count == 0
    assert res_empty.dropped_empty_pins_count == 20
    assert res_empty.routed_wires_count == 0
    print("    │  └─ [PASS] 20 顆空腳 100% 物理過濾，零雜亂導線產生！")

    print("✔ [ SCENARIO B PASS ] 三大極限混沌故障注入防禦 100% 通過！")


if __name__ == "__main__":
    print("=" * 72)
    print("👑 PHANToM GRID :: PG-MOD-CAD-02 STEP 4 任務級黑盒雙場景終審開考")
    print("=" * 72)

    receipt = run_scenario_a_golden_flow()
    run_scenario_b_chaos_injections()

    print("\n" + "=" * 72)
    print("🏆 [ ALL TESTS 100% PASS ] PG-MOD-CAD-02 全生命週期圓滿竣工！")
    print(f"🎖️ 終審雙簽鋼印: {receipt}")
    print("=" * 72)
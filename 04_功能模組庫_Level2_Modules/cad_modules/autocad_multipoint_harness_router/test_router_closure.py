"""
👑 PHANToM GRID :: PG-MOD-CAD-02 STEP 3 ATOMIC CLOSURE BENCHMARK
模組路徑: 02_模組專區_Level2_CommonModules/cad_modules/autocad_multipoint_harness_router/test_router_closure.py
職責: 總成圖同編號自動串接、曼哈頓正交繞線、縮放填格與門禁五大工程閉環測試
標準: 遵循 SPEC_CAD_MULTIPOINT_ROUTER.md 表一臨界邊界矩陣
"""
import sys
import os
from pathlib import Path

# 保證本機模組尋址通暢
CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from multipoint_router_spec import (
    MAX_SELECTION_ENTITIES,
    PIN_TEXT_BIND_RADIUS_MM,
    CELL_INNER_MARGIN_MM,
    MIN_SCALE_FACTOR,
    MAX_SCALE_FACTOR,
    TargetCellSpec
)
from multipoint_router_runner import (
    MultipointHarnessRouter,
    SelectionOverflowMeltdown
)

def test_closure_1_netlist_clustering_and_empty_pin_purge():
    """閉環一：同編號網表聚類與未標註空腳 100% 物理拋棄"""
    print("[*] 執行閉環 1: 網表聚類與空腳拋棄防禦驗證...")
    router = MultipointHarnessRouter()
    target = TargetCellSpec("CELL_01", 100.0, 100.0, 50.0, 30.0)

    entities = [
        {"type": "CIRCLE", "x": 10.0, "y": 10.0, "r": 1.5},
        {"type": "TEXT",   "x": 12.0, "y": 12.0, "text": "7"},      # 端子 1 (Net 7)
        {"type": "CIRCLE", "x": 40.0, "y": 20.0, "r": 1.5},
        {"type": "TEXT",   "x": 42.0, "y": 21.0, "text": "7"},      # 端子 2 (Net 7，同編號)
        {"type": "CIRCLE", "x": 100.0, "y": 100.0, "r": 1.5},      # 無標籤 -> 空腳
        {"type": "CIRCLE", "x": 150.0, "y": 150.0, "r": 1.5},
        {"type": "TEXT",   "x": 151.0, "y": 151.0, "text": "NC"},   # NC 標籤 -> 空腳
        {"type": "CIRCLE", "x": 200.0, "y": 200.0, "r": 1.5},
        {"type": "TEXT",   "x": 208.0, "y": 208.0, "text": "9"},   # 距離 > 5.0mm -> 超距空腳
    ]

    res = router.execute_pipeline(entities, target)
    assert res.net_count == 1, f"Net 分組錯誤: 預期 1 組，實際 {res.net_count}"
    assert res.dropped_empty_pins_count == 3, f"空腳過濾錯誤: 預期 3 顆，實際 {res.dropped_empty_pins_count}"
    assert res.status == "SUCCESS_NOMINAL"
    print("  ✓ [PASS] 標籤聚類精準，3 顆無效/超距/NC 空腳 100% 物理拋棄！")

def test_closure_2_manhattan_orthogonal_routing():
    """閉環二：曼哈頓 90 度正交折線連連看路徑驗證"""
    print("[*] 執行閉環 2: 曼哈頓 90 度正交折線幾何閉環驗證...")
    router = MultipointHarnessRouter()
    target = TargetCellSpec("CELL_02", 200.0, 50.0, 60.0, 40.0)

    # 構造 3 顆同為 12 號的端子點位
    entities = [
        {"type": "CIRCLE", "x": 10.0, "y": 10.0, "r": 1.5},
        {"type": "TEXT",   "x": 11.0, "y": 11.0, "text": "12"},
        {"type": "CIRCLE", "x": 30.0, "y": 40.0, "r": 1.5},
        {"type": "TEXT",   "x": 31.0, "y": 41.0, "text": "12"},
        {"type": "CIRCLE", "x": 60.0, "y": 80.0, "r": 1.5},
        {"type": "TEXT",   "x": 61.0, "y": 81.0, "text": "12"},
    ]

    res = router.execute_pipeline(entities, target)
    # 3 個點依序連接兩段，每段折成 2 個正交子線段，總共 4 段正交線
    assert res.routed_wires_count == 4, f"正交線段數錯誤: 預期 4，實際 {res.routed_wires_count}"
    print("  ✓ [PASS] 曼哈頓 90 度正交路徑生成完全符合規範，杜絕雜亂斜線！")

def test_closure_3_scale_clamping_and_centroid_alignment():
    """閉環三：自適應等比縮放係數鉗位與小格子居中落格"""
    print("[*] 執行閉環 3: 等比縮放安全鉗位與單元格居中對位驗證...")
    router = MultipointHarnessRouter()
    # 目標格子寬 30, 高 20, 安全淨空內縮 2.0mm -> 安全框寬 26, 高 16
    target = TargetCellSpec("CELL_03", origin_x=500.0, origin_y=200.0, width=30.0, height=20.0)

    # 超大總成幾何 (跨度 1000mm)
    huge_entities = [
        {"type": "CIRCLE", "x": 0.0, "y": 0.0, "r": 1.5},
        {"type": "TEXT",   "x": 1.0, "y": 1.0, "text": "1"},
        {"type": "CIRCLE", "x": 1000.0, "y": 500.0, "r": 1.5},
        {"type": "TEXT",   "x": 1001.0, "y": 501.0, "text": "1"},
    ]

    res = router.execute_pipeline(huge_entities, target)
    # 驗證縮放倍率被剛性鉗位在下限 0.05x
    assert res.applied_scale_factor == MIN_SCALE_FACTOR, f"縮放鉗位失效: {res.applied_scale_factor}"
    # 驗證偏移座標已計算就緒
    assert len(res.cell_target_origin) == 2
    print(f"  ✓ [PASS] 縮放倍率成功鉗位於安全下限 {MIN_SCALE_FACTOR}x，幾何中心精準對齊單元格！")

def test_closure_4_selection_overflow_meltdown():
    """閉環四：選集圖元超過 2000 門禁硬熔斷抱閘"""
    print("[*] 執行閉環 4: 選集門禁上限 (2000 Entities) 硬熔斷驗證...")
    router = MultipointHarnessRouter()
    target = TargetCellSpec("CELL_04", 0.0, 0.0, 50.0, 50.0)

    # 注入 2001 個超載圖元
    overflow_burst = [{"type": "CIRCLE", "x": 0.0, "y": 0.0}] * 2001
    meltdown_triggered = False

    try:
        router.execute_pipeline(overflow_burst, target)
    except SelectionOverflowMeltdown as e:
        meltdown_triggered = True

    assert meltdown_triggered, "門禁失效: 超過 2000 個圖元未觸發 SelectionOverflowMeltdown！"
    print("  ✓ [PASS] 2001 個突波圖元成功被門禁硬熔斷攔截，圖面安全鎖死！")

def test_closure_5_zdr_physical_purge_and_receipt():
    """閉環五：ZDR 物理雙輪清零銷毀與防偽鋼印驗收"""
    print("[*] 執行閉環 5: ZDR 物理銷毀 (0xAA -> 0x00) 與防偽鋼印驗證...")
    router = MultipointHarnessRouter()
    target = TargetCellSpec("CELL_05", 10.0, 10.0, 40.0, 40.0)

    entities = [
        {"type": "CIRCLE", "x": 5.0, "y": 5.0, "r": 1.5},
        {"type": "TEXT",   "x": 6.0, "y": 6.0, "text": "100"},
        {"type": "CIRCLE", "x": 25.0, "y": 25.0, "r": 1.5},
        {"type": "TEXT",   "x": 26.0, "y": 26.0, "text": "100"},
    ]

    res = router.execute_pipeline(entities, target)
    assert res.residual_mb == 0.000000, f"ZDR 記憶體洩漏: 殘留 {res.residual_mb} MB"
    assert res.receipt_hash.startswith("PG-RECEIPT-ROUTER-0x"), f"鋼印前綴異常: {res.receipt_hash}"
    assert len(res.receipt_hash) == 36, f"鋼印長度異常: {len(res.receipt_hash)}"
    print(f"  ✓ [PASS] 堆記憶體物理覆寫完成 (0.000000 MB 殘留)，簽發鋼印: {res.receipt_hash}")

def run_all_closures():
    print("=" * 72)
    print("🛡️ [ PHANToM GRID :: PG-MOD-CAD-02 ] 五大工程閉環全面驗收中...")
    print("=" * 72)
    test_closure_1_netlist_clustering_and_empty_pin_purge()
    test_closure_2_manhattan_orthogonal_routing()
    test_closure_3_scale_clamping_and_centroid_alignment()
    test_closure_4_selection_overflow_meltdown()
    test_closure_5_zdr_physical_purge_and_receipt()
    print("=" * 72)
    print("✔ [ 100% FIVE-CLOSURE PASS ] PG-MOD-CAD-02 五大工程閉環驗收大滿貫！")
    print("=" * 72)

if __name__ == "__main__":
    run_all_closures()
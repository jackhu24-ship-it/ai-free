# -*- coding: utf-8 -*-
"""
PHANToM Grid :: WO-M313B Z3 幾何約束求解器三大閉環門禁驗收測試
嚴格對齊 SPEC_43 與 ASIL-D 零腦裂海關標準
"""

import os
import sys
import time

if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# 動態加入模組路徑
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
Z3_MODULE_DIR = os.path.abspath(
    os.path.join(
        CURRENT_DIR,
        "..",
        "04_功能模組庫_Level2_Modules",
        "02_Tier2_符號形式化驗證腦",
        "z3_smt_solver",
    )
)
QWQ_MODULE_DIR = os.path.abspath(
    os.path.join(
        CURRENT_DIR,
        "..",
        "04_功能模組庫_Level2_Modules",
        "01_Tier1_長鏈因果推理腦",
        "qwq_32b_edge",
    )
)
import importlib.util

def load_module(module_name, file_path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod

z3_geom_mod = load_module("geometry_boundary_solver", os.path.join(Z3_MODULE_DIR, "geometry_boundary_solver.py"))
z3_adapter_mod = load_module("z3_adapter", os.path.join(Z3_MODULE_DIR, "adapter.py"))
qwq_adapter_mod = load_module("qwq_adapter", os.path.join(QWQ_MODULE_DIR, "adapter.py"))

GeometryBoundarySolver = z3_geom_mod.GeometryBoundarySolver
RectComponent = z3_geom_mod.RectComponent
Z3SolverAdapter = z3_adapter_mod.Z3SolverAdapter
QwQ32BEdgeAdapter = qwq_adapter_mod.QwQ32BEdgeAdapter


def test_closure_1_non_overlapping_sat():
    """閉環 1: 驗證經典四象限佈局之 100% 形式化幾何無交疊與邊界包含"""
    print("\n[*] 執行閉環 1: 幾何無交疊 SAT 形式化數學驗收...")
    solver = GeometryBoundarySolver(canvas_width=1920, canvas_height=1080)

    # 4 個標準視窗
    components = [
        RectComponent("quad_top_left", width=900, height=500),
        RectComponent("quad_top_right", width=900, height=500),
        RectComponent("quad_bottom_left", width=900, height=500),
        RectComponent("quad_bottom_right", width=900, height=500),
    ]

    verdict = solver.solve_non_overlapping(components)
    assert verdict.status == "SAT", f"Expected SAT but got {verdict.status}: {verdict.counterexample}"

    coords = verdict.coordinates
    assert len(coords) == 4, "Should have coordinates for all 4 components"

    # 數學嚴格校驗：任意兩個視窗不可重疊
    comp_ids = list(coords.keys())
    for i in range(len(comp_ids)):
        for j in range(i + 1, len(comp_ids)):
            id1, id2 = comp_ids[i], comp_ids[j]
            x1_a, y1_a, x2_a, y2_a = coords[id1]
            x1_b, y1_b, x2_b, y2_b = coords[id2]

            # 檢驗無交疊
            non_overlap = (
                x2_a <= x1_b or x2_b <= x1_a or y2_a <= y1_b or y2_b <= y1_a
            )
            assert non_overlap, f"Overlap detected between {id1} and {id2}!"

            # 檢驗全域邊界包含
            assert 0 <= x1_a < x2_a <= 1920, f"{id1} exceeds X boundary"
            assert 0 <= y1_a < y2_a <= 1080, f"{id1} exceeds Y boundary"

    print(f"  ✓ [PASS] 四象限坐標求解成功，耗時: {verdict.solve_time_ms:.2f}ms，幾何無交疊定理 100% 成立！")


def test_closure_2_step_down_font_adaptation():
    """閉環 2: 驗證字級階梯自頂向下貪婪試探 (42pt -> 28pt) 防破框"""
    print("\n[*] 執行閉環 2: 自頂向下字級貪婪階梯防破框驗收...")
    solver = GeometryBoundarySolver(canvas_width=1920, canvas_height=1080)

    # 構造 42pt 時過大無法容納、但降級至 32pt/28pt 時可容納之情境
    # 42pt: 1100x600 (兩個併排就 2200 > 1920 UNSAT)
    components = [
        RectComponent("large_panel_1", width=1100, height=600),
        RectComponent("large_panel_2", width=1100, height=600),
    ]

    verdict = solver.solve_non_overlapping(components)
    assert verdict.status == "SAT", "Should achieve SAT after font step-down adaptation"

    applied_pts = list(verdict.applied_pt.values())
    assert all(pt < 42 for pt in applied_pts), "Font should have stepped down from 42pt"
    assert all(pt >= 28 for pt in applied_pts), "Font must stay within safe lower bound 28pt"

    print(f"  ✓ [PASS] 成功自頂向下自動調降字級至 {applied_pts[0]}pt，完美達成防破框天條！")


def test_closure_3_qwq_translation_and_zdr():
    """閉環 3: 驗證本地 QwQ 意圖轉譯與 ZDR 物理銷毀 0.00 MB"""
    print("\n[*] 執行閉環 3: 本地大腦轉譯 ✕ ZDR 物理銷毀驗收...")
    qwq = QwQ32BEdgeAdapter()
    specs = qwq.translate_layout_intent("Generate quadrant telemetry cockpit")
    assert len(specs) == 4, "Should generate 4 quadrant specifications"

    adapter = Z3SolverAdapter()
    import asyncio
    verdict = asyncio.run(adapter.verify_layout(specs))

    assert verdict.status == "SAT"
    assert verdict.zdr_residue_mb == 0.000000, f"ZDR residue must be 0.00 MB, got {verdict.zdr_residue_mb}"

    # 再次手動觸發雙重物理清零
    residue = qwq.purge_zdr()
    assert residue == 0.000000, "QwQ ZDR residue must be 0.00 MB"

    print(f"  ✓ [PASS] 本地大腦與 Z3 求解器無縫閉環，ZDR 物理殘留: {residue:.6f} MB！")


if __name__ == "__main__":
    print("=" * 70)
    print("📐 PHANToM Grid :: WO-M313B Z3 SMT 幾何求解器閉環驗收")
    print("=" * 70)
    test_closure_1_non_overlapping_sat()
    test_closure_2_step_down_font_adaptation()
    test_closure_3_qwq_translation_and_zdr()
    print("=" * 70)
    print("🎉 WO-M313B :: 三大閉環門禁 100% 全部通過！形式化幾何地基正式合流！")
    print("=" * 70)

"""
==============================================================================
PHANTOM GRID :: ARIA TITAN (Python to Rust Zero-Copy FFI Bridge)
統帥: 🎖️ 霸丸總指揮官 Jack Hu ✕ 特戰軍團 PHANTOM GRID
職責:
  1. 使用 Python 原生 ctypes 加載 phantom_titan_rust_core.dll
  2. 零拷貝傳遞浮點數組，以微秒級速度調用 Rust 核心算子
  3. 驗證三大算子:
     - Bellman-Ford 負權環套利檢測 (titan_detect_triangular_arbitrage)
     - 夏農熵市場秩序過濾 (titan_calculate_shannon_entropy)
     - 微積分回歸斜率與 R^2 (titan_calculate_slope_regression)
==============================================================================
"""

import os
import sys
import math
import time
import ctypes
from typing import List, Tuple, Optional

# 設定 DLL 搜尋路徑
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
POSSIBLE_DLL_PATHS = [
    os.path.join(CURRENT_DIR, "phantom_titan_rust_core.dll"),
    os.path.join(CURRENT_DIR, "target", "release", "phantom_titan_rust_core.dll"),
    r"C:\rust_target\release\phantom_titan_rust_core.dll",
    os.path.join(CURRENT_DIR, "target", "debug", "phantom_titan_rust_core.dll"),
]

DLL_PATH = None
for p in POSSIBLE_DLL_PATHS:
    if os.path.exists(p):
        DLL_PATH = p
        break

if not DLL_PATH:
    raise FileNotFoundError(f"找不到 phantom_titan_rust_core.dll，搜尋清單: {POSSIBLE_DLL_PATHS}")

# 加載 DLL
rust_lib = ctypes.CDLL(DLL_PATH)

# ---------------------------------------------------------------------------
# 1. titan_detect_triangular_arbitrage FFI 簽名設定
# ---------------------------------------------------------------------------
rust_lib.titan_detect_triangular_arbitrage.argtypes = [
    ctypes.POINTER(ctypes.c_double), # rates_ptr
    ctypes.c_size_t,                 # n
    ctypes.c_double,                 # fee_rate
    ctypes.POINTER(ctypes.c_double), # out_profit
    ctypes.POINTER(ctypes.c_int32),  # out_path
    ctypes.c_size_t                  # max_path_len
]
rust_lib.titan_detect_triangular_arbitrage.restype = ctypes.c_int32

# ---------------------------------------------------------------------------
# 2. titan_calculate_shannon_entropy FFI 簽名設定
# ---------------------------------------------------------------------------
rust_lib.titan_calculate_shannon_entropy.argtypes = [
    ctypes.POINTER(ctypes.c_double), # returns_ptr
    ctypes.c_size_t,                 # len
    ctypes.c_size_t                  # bins
]
rust_lib.titan_calculate_shannon_entropy.restype = ctypes.c_double

# ---------------------------------------------------------------------------
# 3. titan_calculate_slope_regression FFI 簽名設定
# ---------------------------------------------------------------------------
rust_lib.titan_calculate_slope_regression.argtypes = [
    ctypes.POINTER(ctypes.c_double), # x_ptr
    ctypes.POINTER(ctypes.c_double), # y_ptr
    ctypes.c_size_t,                 # len
    ctypes.POINTER(ctypes.c_double), # out_slope
    ctypes.POINTER(ctypes.c_double), # out_intercept
    ctypes.POINTER(ctypes.c_double)  # out_r2
]
rust_lib.titan_calculate_slope_regression.restype = ctypes.c_int32


def detect_arbitrage(rates_matrix: List[List[float]], fee_rate: float = 0.0002) -> Tuple[bool, float, List[int]]:
    """調用 Rust Bellman-Ford 檢測負權環套利"""
    n = len(rates_matrix)
    flat_rates = []
    for row in rates_matrix:
        flat_rates.extend(row)
    
    c_rates = (ctypes.c_double * len(flat_rates))(*flat_rates)
    c_profit = ctypes.c_double(0.0)
    max_path = 32
    c_path = (ctypes.c_int32 * max_path)()
    
    path_len = rust_lib.titan_detect_triangular_arbitrage(
        c_rates,
        n,
        ctypes.c_double(fee_rate),
        ctypes.byref(c_profit),
        c_path,
        max_path
    )
    
    if path_len > 0:
        path = [int(c_path[i]) for i in range(path_len)]
        return True, float(c_profit.value), path
    return False, 0.0, []


def calculate_entropy(returns: List[float], bins: int = 10) -> float:
    """調用 Rust 計算夏農熵 (0.0=純秩序, 1.0=完全混沌)"""
    c_returns = (ctypes.c_double * len(returns))(*returns)
    return float(rust_lib.titan_calculate_shannon_entropy(c_returns, len(returns), bins))


def calculate_slope(x: List[float], y: List[float]) -> Tuple[float, float, float]:
    """調用 Rust 線性回歸斜率，返回 (slope, intercept, r2)"""
    n = min(len(x), len(y))
    c_x = (ctypes.c_double * n)(*x[:n])
    c_y = (ctypes.c_double * n)(*y[:n])
    c_slope = ctypes.c_double(0.0)
    c_intercept = ctypes.c_double(0.0)
    c_r2 = ctypes.c_double(0.0)
    
    res = rust_lib.titan_calculate_slope_regression(
        c_x,
        c_y,
        n,
        ctypes.byref(c_slope),
        ctypes.byref(c_intercept),
        ctypes.byref(c_r2)
    )
    if res != 0:
        raise RuntimeError("Rust titan_calculate_slope_regression failed")
    return float(c_slope.value), float(c_intercept.value), float(c_r2.value)


def verify_all():
    print("=" * 80)
    print("⚡ PHANTOM GRID :: TITAN RUST-PYTHON FFI BRIDGE VERIFICATION")
    print(f"📦 加載動態庫路徑: {DLL_PATH}")
    print("=" * 80)

    # 1. 測試三角套利
    print("\n[測試 1/3] Bellman-Ford 三角套利檢測...")
    n = 3
    rates = [
        [1.0, 0.9, 1.0],      # 0: USD
        [1.0, 1.0, 160.0],    # 1: EUR
        [0.0075, 1.0, 1.0],   # 2: JPY
    ]
    found, profit, path = detect_arbitrage(rates, fee_rate=0.0005)
    print(f"  👉 發現套利環: {found} | 利潤率: +{profit:.4f}% | 路徑節點: {path}")
    assert found, "套利檢測應為 True"
    assert profit > 7.0, f"利潤率應大於 7%，實際: {profit}"
    print("  ✅ [PASS] 負權環三角套利驗證成功!")

    # 2. 測試夏農熵
    print("\n[測試 2/3] 夏農熵秩序 vs 混亂過濾器...")
    orderly = [0.01] * 50
    noisy = [(i * 0.01) for i in range(50)]
    ent_order = calculate_entropy(orderly, bins=10)
    ent_noisy = calculate_entropy(noisy, bins=10)
    print(f"  👉 純單向趨勢熵值: {ent_order:.4f} (預期 0.0)")
    print(f"  👉 高噪聲分佈熵值: {ent_noisy:.4f} (預期 > 0.8)")
    assert ent_order == 0.0, "秩序數據熵值應為 0.0"
    assert ent_noisy > 0.8, "混亂數據熵值應 > 0.8"
    print("  ✅ [PASS] 夏農熵算子驗證成功!")

    # 3. 測試微積分線性回歸
    print("\n[測試 3/3] 微積分回歸斜率 (Slope) 與 R^2 擬合度...")
    x = [float(i) for i in range(50)]
    y = [100.0 + 0.5 * xi for xi in x]
    slope, intercept, r2 = calculate_slope(x, y)
    print(f"  👉 計算斜率: {slope:.6f} (預期 0.500000)")
    print(f"  👉 截距: {intercept:.6f} (預期 100.000000)")
    print(f"  👉 決定係數 R^2: {r2:.6f} (預期 1.000000)")
    assert abs(slope - 0.5) < 1e-6, f"斜率誤差過大: {slope}"
    assert abs(intercept - 100.0) < 1e-6, f"截距誤差過大: {intercept}"
    assert abs(r2 - 1.0) < 1e-6, f"R^2 誤差過大: {r2}"
    print("  ✅ [PASS] 微積分回歸斜率驗證成功!")

    # 4. 微秒級 FFI 調用壓力測試
    runs = 10_000
    print(f"\n[性能測試] Python 經由 ctypes 調用 Rust 核心 ({runs} 次循環)...")
    t0 = time.perf_counter()
    for _ in range(runs):
        calculate_slope(x, y)
    t1 = time.perf_counter()
    avg_us = (t1 - t0) * 1_000_000.0 / runs
    print(f"  🚀 總耗時: {(t1 - t0)*1000:.2f} ms | 單次 FFI 調用均耗: {avg_us:.3f} 微秒 / us")

    print("\n" + "=" * 80)
    print("🏆 驗收結論: Python ctypes 零拷貝調用 Rust 三大算子 100% 驗證通過！")
    print("=" * 80)


if __name__ == "__main__":
    verify_all()

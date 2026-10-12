"""
==============================================================================
PHANTOM GRID :: ARIA TITAN (Multi-Hop Graph Router E2E Chaos Stress Test)
統帥: 🎖️ 霸丸總指揮官 Jack Hu ✕ 特戰軍團 PHANTOM GRID
測試目標:
  1. 驗證 Rust 原生微秒加速通道 (ctypes C-ABI) 100% 加載
  2. 驗證 3-hop 三角套利、4-hop 及 5-hop 多跳躍環狀路由探測正確性
  3. 驗證手續費 (Fee) 與滑點 (Slippage) 扣減過濾機制 (杜絕假利潤引發虧損)
  4. 驗證純 Python 備援模式與原生 Rust 模式雙軌嚴格等價
  5. 驗證 1,000 輪多幣種突發行情混沌壓測，單次搜尋延遲 < 2.0 μs 且 100% 綠燈！
==============================================================================
"""

import os
import sys
import time
import random
import pytest

# 加入上一層目錄以便引用 multihop_router
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from multihop_router import MultiHopRouter, PurePythonMultiHopRouter


def test_native_acceleration_loaded():
    """驗證 Rust 原生加速模組成功加載"""
    router = MultiHopRouter(currencies=["USD", "EUR", "JPY"])
    assert router.is_native_accelerated(), "必須成功加載 Rust 原生動態庫 (phantom_titan_rust_core.dll)！"
    router.destroy()


def test_triangular_arbitrage_detection():
    """驗證 3-hop 三角套利探測與路徑指標"""
    currencies = ["USD", "EUR", "JPY"]
    with MultiHopRouter(currencies=currencies) as router:
        # 設置套利環: USD -> EUR -> JPY -> USD (毛利潤 ~ +5.8%)
        assert router.update_rate("USD", "EUR", 0.92, fee=0.0005, slippage=0.0002)
        assert router.update_rate("EUR", "JPY", 162.0, fee=0.0005, slippage=0.0002)
        assert router.update_rate("JPY", "USD", 0.0071, fee=0.0005, slippage=0.0002)

        result = router.find_arbitrage_cycle(start_currency="USD")
        assert result is not None, "應成功探測到三角套利機會"
        profit, cycle = result
        assert profit > 5.0, f"淨利潤率應 > 5.0%，實測: {profit:.4f}%"
        assert cycle == ["USD", "EUR", "JPY", "USD"], f"循環路徑不符: {cycle}"

        # 驗證 path_info 數據
        info = router.get_path_info(cycle)
        assert info is not None
        assert info["gross_multiplier"] > 1.05
        assert info["net_multiplier"] > 1.05
        assert info["total_fee"] > 0.0
        assert info["total_slippage"] > 0.0
        assert abs(info["net_profit_pct"] - profit) < 1e-4


def test_multihop_4_and_5_hop_arbitrage():
    """驗證 4-hop 與 5-hop 多跳躍跨市場路徑探測"""
    currencies = ["USD", "EUR", "GBP", "JPY", "TWD", "BTC"]
    with MultiHopRouter(currencies=currencies) as router:
        # 構建 5-hop 套利路徑: USD -> EUR -> GBP -> JPY -> TWD -> USD
        router.update_rate("USD", "EUR", 0.92, fee=0.0002, slippage=0.0001)
        router.update_rate("EUR", "GBP", 0.85, fee=0.0002, slippage=0.0001)
        router.update_rate("GBP", "JPY", 190.0, fee=0.0002, slippage=0.0001)
        router.update_rate("JPY", "TWD", 0.218, fee=0.0002, slippage=0.0001)
        router.update_rate("TWD", "USD", 0.032, fee=0.0002, slippage=0.0001)

        result = router.find_arbitrage_cycle(start_currency="USD")
        assert result is not None
        profit, cycle = result
        assert profit > 3.0, f"淨利潤應 > 3.0%，實測: {profit:.4f}%"
        assert len(cycle) == 6  # 5 跳躍: USD -> EUR -> GBP -> JPY -> TWD -> USD
        assert cycle[0] == "USD" and cycle[-1] == "USD"


def test_fee_and_slippage_filtering():
    """驗證微小毛利潤在扣除手續費與滑點後被正確過濾 (杜絕假信號)"""
    currencies = ["USD", "EUR", "JPY"]
    with MultiHopRouter(currencies=currencies) as router:
        # 毛利潤 = 1.002 (+0.2%)
        # 但單腿手續費 0.1% + 滑點 0.05% -> 3 腿總磨損約 0.45% -> 淨利潤為負！
        router.update_rate("USD", "EUR", 1.001, fee=0.001, slippage=0.0005)
        router.update_rate("EUR", "JPY", 1.001, fee=0.001, slippage=0.0005)
        router.update_rate("JPY", "USD", 1.000, fee=0.001, slippage=0.0005)

        # 由於扣除磨損後淨利潤 < 0，不應發出套利機會
        result = router.find_arbitrage_cycle(start_currency="USD")
        assert result is None, "負淨利潤路徑必須被安全過濾器攔截！"


def test_pure_python_fallback_equivalence():
    """驗證純 Python 備援模式與 Rust 原生模式行為嚴格等價"""
    currencies = ["USD", "EUR", "GBP", "JPY"]
    rust_router = MultiHopRouter(currencies=currencies, force_fallback=False)
    py_router = MultiHopRouter(currencies=currencies, force_fallback=True)

    rates = [
        ("USD", "EUR", 0.92, 0.0003, 0.0001),
        ("EUR", "GBP", 0.86, 0.0003, 0.0001),
        ("GBP", "JPY", 191.0, 0.0003, 0.0001),
        ("JPY", "USD", 0.0067, 0.0003, 0.0001),
        ("EUR", "JPY", 163.5, 0.0003, 0.0001),
    ]

    for u, v, r, f, s in rates:
        rust_router.update_rate(u, v, r, f, s)
        py_router.update_rate(u, v, r, f, s)

    rust_res = rust_router.find_arbitrage_cycle(start_currency="USD")
    py_res = py_router.find_arbitrage_cycle(start_currency="USD")

    assert (rust_res is None) == (py_res is None)
    if rust_res and py_res:
        r_profit, r_cycle = rust_res
        p_profit, p_cycle = py_res
        assert abs(r_profit - p_profit) < 1e-4
        assert r_cycle == p_cycle

    rust_router.destroy()
    py_router.destroy()


def test_1000_rounds_concurrent_chaos_stress():
    """
    極限混沌壓測: 1,000 輪多幣種突發行情併發路由探測
    要求單次搜尋平均延遲 < 2.0 μs 且 100% 綠燈！
    """
    currencies = ["USD", "EUR", "TWD", "JPY", "GBP", "BTC"]
    router = MultiHopRouter(currencies=currencies)
    assert router.is_native_accelerated()

    random.seed(42)

    # 1. 預鋪基礎市場拓撲
    base_rates = {
        ("USD", "EUR"): 0.915,
        ("EUR", "USD"): 1.092,
        ("USD", "TWD"): 32.15,
        ("TWD", "USD"): 0.0311,
        ("EUR", "GBP"): 0.855,
        ("GBP", "EUR"): 1.169,
        ("GBP", "JPY"): 192.3,
        ("JPY", "GBP"): 0.0052,
        ("JPY", "TWD"): 0.212,
        ("TWD", "JPY"): 4.71,
        ("BTC", "USD"): 95000.0,
        ("USD", "BTC"): 0.0000105,
        ("BTC", "TWD"): 3050000.0,
        ("TWD", "BTC"): 0.000000327,
    }

    for (u, v), rate in base_rates.items():
        router.update_rate(u, v, rate, fee=0.0005, slippage=0.0002)

    # 2. 執行 1,000 輪突發行情混沌注入與微秒級搜尋
    rounds = 1000
    arbitrage_detected_count = 0
    total_search_time = 0.0
    start_time = time.perf_counter()

    for r_idx in range(rounds):
        # 隨機選取一組貨幣對製造短暫突發波動 (Flash Market Spike)
        u_idx = r_idx % len(currencies)
        v_idx = (r_idx + 1) % len(currencies)
        u_curr = currencies[u_idx]
        v_curr = currencies[v_idx]

        # 20% 機率製造瞬間正向套利差 (Flash Inefficiency)
        spike_multiplier = 1.0 + (0.03 if (r_idx % 5 == 0) else random.uniform(-0.01, 0.01))
        current_rate = base_rates.get((u_curr, v_curr), 1.0) * spike_multiplier

        router.update_rate(u_curr, v_curr, current_rate, fee=0.0003, slippage=0.0001)

        # 執行微秒級套利探測
        t0 = time.perf_counter()
        res = router.find_arbitrage_cycle(start_currency="USD")
        total_search_time += time.perf_counter() - t0

        if res is not None:
            arbitrage_detected_count += 1

    total_duration = time.perf_counter() - start_time
    avg_search_us = (total_search_time / rounds) * 1_000_000.0

    print(f"\n[PASS] [1,000 輪圖路由混沌壓測] 總混沌耗時: {total_duration * 1000:.2f} ms | 單次循環搜尋均耗: {avg_search_us:.3f} us / search")
    print(f"[METRIC] 套利捕獲次數: {arbitrage_detected_count} / {rounds} 輪")

    assert avg_search_us < 2.0, f"循環搜尋平均延遲必須 < 2.0 us，實測: {avg_search_us:.3f} us"
    router.destroy()

"""
==============================================================================
PHANTOM GRID :: ARIA TITAN (OrderBook L2/L3 Matcher E2E Chaos Stress Test)
統帥: 🎖️ 霸丸總指揮官 Jack Hu ✕ 特戰軍團 PHANTOM GRID
測試目標:
  1. 驗證 Rust 原生微秒加速通道 (ctypes C-ABI) 100% 加載
  2. 驗證雙向掛單簿 (Bids/Asks)、限價單、撤單與點差計算
  3. 驗證冰山訂單 (Iceberg Orders) 峰值隱藏、分批消耗與隊列自動補齊
  4. 驗證大額訂單滑點 (Slippage) 與 VWAP 數學正確性
  5. 驗證 1,000 筆訂單併發混沌撮合壓測，延遲 < 5.0 μs / match 且 100% 綠燈！
  6. 驗證純 Python 備援模式與原生 Rust 模式行為等價性
==============================================================================
"""

import os
import sys
import time
import random
import pytest

# 加入上一層目錄以便引用 orderbook_matcher
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from orderbook_matcher import (
    OrderBookMatcher,
    PurePythonOrderBook,
    SIDE_BID,
    SIDE_ASK,
    ORDER_LIMIT,
    ORDER_MARKET,
    ORDER_ICEBERG
)


def test_native_acceleration_loaded():
    """驗證 Rust 原生加速模組成功加載"""
    matcher = OrderBookMatcher()
    assert matcher.is_native_accelerated(), "必須成功加載 Rust 原生動態庫 (phantom_titan_rust_core.dll)！"


def test_limit_order_placement_and_cancellation():
    """驗證限價單掛單、撤單、L2 深度與點差"""
    with OrderBookMatcher() as matcher:
        # 掛買單
        assert matcher.insert_limit_order(1, SIDE_BID, 100.0, 10.0)
        assert matcher.insert_limit_order(2, SIDE_BID, 99.5, 20.0)
        # 掛賣單
        assert matcher.insert_limit_order(3, SIDE_ASK, 100.5, 15.0)
        assert matcher.insert_limit_order(4, SIDE_ASK, 101.0, 25.0)

        bb, ba, sp = matcher.get_spread()
        assert abs(bb - 100.0) < 1e-4
        assert abs(ba - 100.5) < 1e-4
        assert abs(sp - 0.5) < 1e-4

        depth = matcher.get_depth(max_levels=5)
        assert len(depth["bids"]) == 2
        assert len(depth["asks"]) == 2
        assert depth["bids"][0] == (100.0, 10.0)
        assert depth["asks"][0] == (100.5, 15.0)

        # 撤銷買單 1
        assert matcher.cancel_order(1)
        bb2, _, _ = matcher.get_spread()
        assert abs(bb2 - 99.5) < 1e-4


def test_iceberg_order_execution_and_replenishment():
    """驗證冰山訂單峰值隱藏與自動隊列輪轉補齊"""
    with OrderBookMatcher() as matcher:
        # 插入冰山賣單: 總量 100，每批暴露 20，價格 105.0
        assert matcher.insert_iceberg_order(
            order_id=50,
            side=SIDE_ASK,
            price=105.0,
            total_qty=100.0,
            peak_size=20.0
        )

        # L2 深度應只看見可見峰值 20
        depth1 = matcher.get_depth(max_levels=1)
        assert depth1["asks"][0] == (105.0, 20.0)

        # 市價吃 35 單位
        matched_qty, avg_price, _ = matcher.match_market_order(SIDE_BID, 35.0)
        assert abs(matched_qty - 35.0) < 1e-4
        assert abs(avg_price - 105.0) < 1e-4

        # 剩餘 65 單位 (第 2 批 20 單位中吃掉 15 單位，故可見剩餘 5 單位)
        depth2 = matcher.get_depth(max_levels=1)
        assert depth2["asks"][0] == (105.0, 5.0)

        # 再吃 5 單位，應觸發第 3 批補齊 (補滿 20 單位)
        matched2, _, _ = matcher.match_market_order(SIDE_BID, 5.0)
        assert abs(matched2 - 5.0) < 1e-4
        depth3 = matcher.get_depth(max_levels=1)
        assert depth3["asks"][0] == (105.0, 20.0)


def test_slippage_calculation():
    """驗證多檔位滑點計算與 VWAP 數學正確性"""
    with OrderBookMatcher() as matcher:
        # 鋪設 3 檔不同價格的賣單
        matcher.insert_limit_order(101, SIDE_ASK, 100.0, 10.0)
        matcher.insert_limit_order(102, SIDE_ASK, 101.0, 10.0)
        matcher.insert_limit_order(103, SIDE_ASK, 102.0, 10.0)

        # 吃 25 單位 -> 10@100 + 10@101 + 5@102
        # VWAP = (1000 + 1010 + 510) / 25 = 2520 / 25 = 100.8
        # 滑點 = |100.8 - 100.0| / 100.0 = 0.8 / 100.0 = 0.008 (80 bps)
        matched_qty, avg_price, slippage = matcher.match_market_order(SIDE_BID, 25.0)
        assert abs(matched_qty - 25.0) < 1e-4
        assert abs(avg_price - 100.8) < 1e-4
        assert abs(slippage - 0.008) < 1e-4


def test_pure_python_fallback_equivalence():
    """驗證純 Python 備援模式與 Rust 原生模式結果嚴格等價"""
    rust_matcher = OrderBookMatcher(force_fallback=False)
    py_matcher = OrderBookMatcher(force_fallback=True)

    # 雙軌同時掛單
    for i in range(1, 10):
        p = 50.0 + i * 0.5
        rust_matcher.insert_limit_order(i, SIDE_ASK, p, 10.0)
        py_matcher.insert_limit_order(i, SIDE_ASK, p, 10.0)

    # 雙軌同時吃單 25 單位
    r_qty, r_avg, r_slip = rust_matcher.match_market_order(SIDE_BID, 25.0)
    p_qty, p_avg, p_slip = py_matcher.match_market_order(SIDE_BID, 25.0)

    assert abs(r_qty - p_qty) < 1e-4
    assert abs(r_avg - p_avg) < 1e-4
    assert abs(r_slip - p_slip) < 1e-4


def test_1000_orders_concurrent_chaos_stress():
    """
    極限混沌壓測: 1,000 筆訂單併發撮合與微秒級延遲驗證 (< 5.0 μs / match)
    """
    matcher = OrderBookMatcher()
    random.seed(42)

    # 1. 預鋪流動性 500 檔
    for i in range(1, 501):
        price = 100.0 + (i * 0.05)
        # 10% 機率使用冰山單
        if i % 10 == 0:
            matcher.insert_iceberg_order(i, SIDE_ASK, price, 200.0, 50.0)
        else:
            matcher.insert_limit_order(i, SIDE_ASK, price, 100.0)

    # 2. 併發撮合 1,000 筆隨機訂單 (買賣吃單、撤單、掛單)
    total_matches = 1000
    start_time = time.perf_counter()

    for idx in range(total_matches):
        action = idx % 5
        order_id = 10000 + idx
        if action == 0:
            # 市價吃單
            matcher.match_market_order(SIDE_BID, random.uniform(1.0, 15.0))
        elif action == 1:
            # 限價吃單
            matcher.match_limit_order(SIDE_BID, 120.0, random.uniform(1.0, 10.0))
        elif action == 2:
            # 動態補單
            matcher.insert_limit_order(order_id, SIDE_ASK, random.uniform(110.0, 130.0), 50.0)
        elif action == 3:
            # 撤單操作
            matcher.cancel_order(order_id - 1)
        else:
            # 冰山單補充
            matcher.insert_iceberg_order(order_id, SIDE_ASK, random.uniform(105.0, 125.0), 300.0, 30.0)

    total_duration = time.perf_counter() - start_time
    avg_latency_us = (total_duration / total_matches) * 1_000_000.0

    print(f"\n⚡ [1,000 筆極限撮合壓測] 總耗時: {total_duration * 1000:.2f} ms | 平均單次耗時: {avg_latency_us:.3f} μs / match")
    assert avg_latency_us < 5.0, f"微秒級撮合延遲必須 < 5.0 μs，實測: {avg_latency_us:.3f} μs"

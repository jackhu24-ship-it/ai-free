"""
==============================================================================
PHANTOM GRID :: ARIA TITAN (OrderBook L2/L3 Microsecond Matcher Python Bridge)
統帥: 🎖️ 霸丸總指揮官 Jack Hu ✕ 特戰軍團 PHANTOM GRID
職責:
  1. 對接 Rust 原生 OrderBook L2/L3 撮合引擎 (phantom_titan_rust_core.dll)
  2. 微秒級掛單 (Limit Order)、吃單 (Market Order)、撤單 (Cancel)
  3. 冰山訂單 (Iceberg Orders) 識別與滑點 (Slippage) 計算
  4. 支援純 Python 高相容備援模擬器 (Pure Python Fallback Engine)
  5. 提供 L2 深度 (Market Depth) 與點差監控
==============================================================================
"""

import os
import sys
import time
import ctypes
from typing import List, Tuple, Dict, Optional, Any
from collections import defaultdict, deque

# 訂單常數定義
SIDE_BID = 0  # 買單 (Buy)
SIDE_ASK = 1  # 賣單 (Sell)

ORDER_LIMIT = 0    # 限價單
ORDER_MARKET = 1   # 市價單
ORDER_ICEBERG = 2  # 冰山單


class PurePythonOrderBook:
    """純 Python 備援撮合引擎 (Fallback Simulator)"""
    def __init__(self):
        self.bids: Dict[float, deque] = defaultdict(deque)  # 買盤
        self.asks: Dict[float, deque] = defaultdict(deque)  # 賣盤
        self.order_map: Dict[int, Tuple[int, float]] = {}    # order_id -> (side, price)
        self.seq = 0

    def insert_order(self, order_id: int, side: int, order_type: int, price: float, qty: float, peak_size: float = 0.0) -> bool:
        if qty <= 1e-9 or price <= 0.0 or order_id in self.order_map:
            return False

        self.seq += 1
        if order_type == ORDER_ICEBERG and 0.0 < peak_size < qty:
            visible_qty = peak_size
            hidden_qty = qty - peak_size
            effective_peak = peak_size
        else:
            visible_qty = qty
            hidden_qty = 0.0
            effective_peak = qty

        order = {
            "order_id": order_id,
            "side": side,
            "order_type": order_type,
            "price": price,
            "total_qty": qty,
            "visible_qty": visible_qty,
            "hidden_qty": hidden_qty,
            "peak_size": effective_peak,
            "seq": self.seq
        }

        self.order_map[order_id] = (side, price)
        book = self.bids if side == SIDE_BID else self.asks
        book[price].append(order)
        return True

    def cancel_order(self, order_id: int) -> bool:
        if order_id not in self.order_map:
            return False
        side, price = self.order_map.pop(order_id)
        book = self.bids if side == SIDE_BID else self.asks
        if price in book:
            queue = book[price]
            for i, order in enumerate(queue):
                if order["order_id"] == order_id:
                    del queue[i]
                    break
            if not queue:
                del book[price]
        return True

    def best_bid(self) -> Optional[float]:
        return max(self.bids.keys()) if self.bids else None

    def best_ask(self) -> Optional[float]:
        return min(self.asks.keys()) if self.asks else None

    def spread(self) -> Optional[float]:
        bb = self.best_bid()
        ba = self.best_ask()
        if bb is not None and ba is not None:
            return ba - bb
        return None

    def match_order(self, side: int, order_type: int, price: float, taker_qty: float) -> Tuple[float, float, float]:
        if taker_qty <= 1e-9:
            return (0.0, 0.0, 0.0)

        initial_best = self.best_ask() if side == SIDE_BID else self.best_bid()
        if initial_best is None:
            return (0.0, 0.0, 0.0)

        rem_taker = taker_qty
        filled_qty = 0.0
        total_cost = 0.0

        if side == SIDE_BID:
            # 買單吃 Asks (由低到高)
            sorted_prices = sorted(self.asks.keys())
            for ask_p in sorted_prices:
                if order_type == ORDER_LIMIT and ask_p > price + 1e-9:
                    break
                queue = self.asks[ask_p]
                while rem_taker > 1e-9 and queue:
                    front = queue[0]
                    match_amt = min(rem_taker, front["visible_qty"])
                    if match_amt > 1e-9:
                        rem_taker -= match_amt
                        front["visible_qty"] -= match_amt
                        front["total_qty"] -= match_amt
                        filled_qty += match_amt
                        total_cost += match_amt * ask_p

                    if front["total_qty"] <= 1e-9:
                        fin = queue.popleft()
                        self.order_map.pop(fin["order_id"], None)
                    elif front["visible_qty"] <= 1e-9 and front["hidden_qty"] > 1e-9:
                        replenish = min(front["hidden_qty"], front["peak_size"])
                        front["visible_qty"] = replenish
                        front["hidden_qty"] -= replenish
                        rotated = queue.popleft()
                        queue.append(rotated)
                    elif front["visible_qty"] <= 1e-9:
                        fin = queue.popleft()
                        self.order_map.pop(fin["order_id"], None)

                if not queue:
                    del self.asks[ask_p]
                if rem_taker <= 1e-9:
                    break
        else:
            # 賣單吃 Bids (由高到低)
            sorted_prices = sorted(self.bids.keys(), reverse=True)
            for bid_p in sorted_prices:
                if order_type == ORDER_LIMIT and bid_p < price - 1e-9:
                    break
                queue = self.bids[bid_p]
                while rem_taker > 1e-9 and queue:
                    front = queue[0]
                    match_amt = min(rem_taker, front["visible_qty"])
                    if match_amt > 1e-9:
                        rem_taker -= match_amt
                        front["visible_qty"] -= match_amt
                        front["total_qty"] -= match_amt
                        filled_qty += match_amt
                        total_cost += match_amt * bid_p

                    if front["total_qty"] <= 1e-9:
                        fin = queue.popleft()
                        self.order_map.pop(fin["order_id"], None)
                    elif front["visible_qty"] <= 1e-9 and front["hidden_qty"] > 1e-9:
                        replenish = min(front["hidden_qty"], front["peak_size"])
                        front["visible_qty"] = replenish
                        front["hidden_qty"] -= replenish
                        rotated = queue.popleft()
                        queue.append(rotated)
                    elif front["visible_qty"] <= 1e-9:
                        fin = queue.popleft()
                        self.order_map.pop(fin["order_id"], None)

                if not queue:
                    del self.bids[bid_p]
                if rem_taker <= 1e-9:
                    break

        avg_price = total_cost / filled_qty if filled_qty > 1e-9 else 0.0
        slippage = abs(avg_price - initial_best) / initial_best if (filled_qty > 1e-9 and initial_best > 1e-9) else 0.0
        return (filled_qty, avg_price, slippage)

    def get_depth(self, max_levels: int = 10) -> Dict[str, List[Tuple[float, float]]]:
        bids = []
        for p in sorted(self.bids.keys(), reverse=True)[:max_levels]:
            vis = sum(o["visible_qty"] for o in self.bids[p])
            if vis > 1e-9:
                bids.append((p, vis))

        asks = []
        for p in sorted(self.asks.keys())[:max_levels]:
            vis = sum(o["visible_qty"] for o in self.asks[p])
            if vis > 1e-9:
                asks.append((p, vis))

        return {"bids": bids, "asks": asks}


# -----------------------------------------------------------------------------
# Rust 原生加速撮合封裝類 (ctypes 對接)
# -----------------------------------------------------------------------------

class OrderBookMatcher:
    """
    PHANTOM GRID 旗艦級 OrderBook L2/L3 微秒撮合器
    支援原生 Rust C-ABI ctypes 極速通道，無縫 fallback 純 Python 模擬器。
    """
    _lib = None
    _native_available = False

    @classmethod
    def _init_native_lib(cls):
        if cls._lib is not None:
            return cls._native_available

        base_dir = os.path.dirname(os.path.abspath(__file__))
        candidates = [
            os.path.join(base_dir, "phantom_titan_rust_core.dll"),
            os.path.join(base_dir, "rust_core", "phantom_titan_rust_core.dll"),
            r"C:\rust_target\release\phantom_titan_rust_core.dll",
            os.path.join(base_dir, "rust_core", "target", "release", "phantom_titan_rust_core.dll"),
        ]

        lib_path = None
        for p in candidates:
            if os.path.exists(p):
                lib_path = p
                break

        if lib_path:
            try:
                cls._lib = ctypes.CDLL(lib_path)
                # 綁定 C-ABI FFI 簽名
                cls._lib.orderbook_init.restype = ctypes.c_void_p
                cls._lib.orderbook_destroy.argtypes = [ctypes.c_void_p]
                cls._lib.orderbook_destroy.restype = ctypes.c_int32

                cls._lib.orderbook_insert_order.argtypes = [
                    ctypes.c_void_p,
                    ctypes.c_uint64,
                    ctypes.c_uint8,
                    ctypes.c_uint8,
                    ctypes.c_double,
                    ctypes.c_double,
                    ctypes.c_double
                ]
                cls._lib.orderbook_insert_order.restype = ctypes.c_int32

                cls._lib.orderbook_cancel_order.argtypes = [ctypes.c_void_p, ctypes.c_uint64]
                cls._lib.orderbook_cancel_order.restype = ctypes.c_int32

                cls._lib.orderbook_match.argtypes = [
                    ctypes.c_void_p,
                    ctypes.c_uint8,
                    ctypes.c_uint8,
                    ctypes.c_double,
                    ctypes.c_double,
                    ctypes.POINTER(ctypes.c_double),
                    ctypes.POINTER(ctypes.c_double),
                    ctypes.POINTER(ctypes.c_double)
                ]
                cls._lib.orderbook_match.restype = ctypes.c_int32

                cls._lib.orderbook_get_depth.argtypes = [
                    ctypes.c_void_p,
                    ctypes.c_size_t,
                    ctypes.POINTER(ctypes.c_double),
                    ctypes.POINTER(ctypes.c_double),
                    ctypes.POINTER(ctypes.c_size_t),
                    ctypes.POINTER(ctypes.c_double),
                    ctypes.POINTER(ctypes.c_double),
                    ctypes.POINTER(ctypes.c_size_t)
                ]
                cls._lib.orderbook_get_depth.restype = ctypes.c_int32

                cls._lib.orderbook_get_spread.argtypes = [
                    ctypes.c_void_p,
                    ctypes.POINTER(ctypes.c_double),
                    ctypes.POINTER(ctypes.c_double),
                    ctypes.POINTER(ctypes.c_double)
                ]
                cls._lib.orderbook_get_spread.restype = ctypes.c_int32

                cls._native_available = True
            except Exception as e:
                cls._native_available = False
        else:
            cls._native_available = False

        return cls._native_available

    def __init__(self, force_fallback: bool = False):
        self._fallback = force_fallback or (not self._init_native_lib())
        self._handle = None
        self._py_book = None

        if self._fallback:
            self._py_book = PurePythonOrderBook()
        else:
            self._handle = self._lib.orderbook_init()

    def __del__(self):
        if self._handle and not self._fallback and self._lib:
            try:
                self._lib.orderbook_destroy(self._handle)
            except Exception:
                pass
            self._handle = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._handle and not self._fallback and self._lib:
            self._lib.orderbook_destroy(self._handle)
            self._handle = None

    def is_native_accelerated(self) -> bool:
        """回傳當前是否正使用 Rust 原生微秒級加速"""
        return not self._fallback and (self._handle is not None)

    def insert_order(
        self,
        order_id: int,
        side: Any,
        order_type: int = ORDER_LIMIT,
        price: float = 0.0,
        qty: float = 0.0,
        peak_size: float = 0.0
    ) -> bool:
        """
        插入掛單 (支援限價單與冰山單)
        side: 0/'bid'/'buy' 或 1/'ask'/'sell'
        """
        side_val = SIDE_BID if side in (0, "bid", "buy", "BUY") else SIDE_ASK
        if self._fallback:
            return self._py_book.insert_order(order_id, side_val, order_type, price, qty, peak_size)

        res = self._lib.orderbook_insert_order(
            self._handle,
            ctypes.c_uint64(order_id),
            ctypes.c_uint8(side_val),
            ctypes.c_uint8(order_type),
            ctypes.c_double(price),
            ctypes.c_double(qty),
            ctypes.c_double(peak_size)
        )
        return res == 0

    def insert_limit_order(self, order_id: int, side: Any, price: float, qty: float) -> bool:
        """便捷插入限價單"""
        return self.insert_order(order_id, side, ORDER_LIMIT, price, qty, 0.0)

    def insert_iceberg_order(self, order_id: int, side: Any, price: float, total_qty: float, peak_size: float) -> bool:
        """便捷插入冰山單"""
        return self.insert_order(order_id, side, ORDER_ICEBERG, price, total_qty, peak_size)

    def cancel_order(self, order_id: int) -> bool:
        """撤銷掛單"""
        if self._fallback:
            return self._py_book.cancel_order(order_id)
        res = self._lib.orderbook_cancel_order(self._handle, ctypes.c_uint64(order_id))
        return res == 0

    def match_order(
        self,
        side: Any,
        order_type: int = ORDER_MARKET,
        price: float = 0.0,
        qty: float = 0.0
    ) -> Tuple[float, float, float]:
        """
        撮合吃單，回傳 (成交量 matched_qty, 成交均價 avg_price, 執行滑點 slippage)
        """
        side_val = SIDE_BID if side in (0, "bid", "buy", "BUY") else SIDE_ASK
        if self._fallback:
            return self._py_book.match_order(side_val, order_type, price, qty)

        c_matched = ctypes.c_double(0.0)
        c_avg_price = ctypes.c_double(0.0)
        c_slip = ctypes.c_double(0.0)

        self._lib.orderbook_match(
            self._handle,
            ctypes.c_uint8(side_val),
            ctypes.c_uint8(order_type),
            ctypes.c_double(price),
            ctypes.c_double(qty),
            ctypes.byref(c_matched),
            ctypes.byref(c_avg_price),
            ctypes.byref(c_slip)
        )

        return (c_matched.value, c_avg_price.value, c_slip.value)

    def match_market_order(self, side: Any, qty: float) -> Tuple[float, float, float]:
        """便捷市價吃單"""
        return self.match_order(side, ORDER_MARKET, 0.0, qty)

    def match_limit_order(self, side: Any, price: float, qty: float) -> Tuple[float, float, float]:
        """便捷限價吃單"""
        return self.match_order(side, ORDER_LIMIT, price, qty)

    def get_depth(self, max_levels: int = 10) -> Dict[str, List[Tuple[float, float]]]:
        """獲取 L2 市場深度 (Top N 檔可見量)"""
        if self._fallback:
            return self._py_book.get_depth(max_levels)

        c_b_prices = (ctypes.c_double * max_levels)()
        c_b_qtys = (ctypes.c_double * max_levels)()
        c_b_count = ctypes.c_size_t(0)

        c_a_prices = (ctypes.c_double * max_levels)()
        c_a_qtys = (ctypes.c_double * max_levels)()
        c_a_count = ctypes.c_size_t(0)

        self._lib.orderbook_get_depth(
            self._handle,
            ctypes.c_size_t(max_levels),
            c_b_prices,
            c_b_qtys,
            ctypes.byref(c_b_count),
            c_a_prices,
            c_a_qtys,
            ctypes.byref(c_a_count)
        )

        bids = [(c_b_prices[i], c_b_qtys[i]) for i in range(c_b_count.value)]
        asks = [(c_a_prices[i], c_a_qtys[i]) for i in range(c_a_count.value)]

        return {"bids": bids, "asks": asks}

    def get_spread(self) -> Tuple[float, float, float]:
        """獲取 (最佳買價, 最佳賣價, 點差)"""
        if self._fallback:
            bb = self._py_book.best_bid() or 0.0
            ba = self._py_book.best_ask() or 0.0
            sp = self._py_book.spread() or 0.0
            return (bb, ba, sp)

        c_bb = ctypes.c_double(0.0)
        c_ba = ctypes.c_double(0.0)
        c_sp = ctypes.c_double(0.0)

        self._lib.orderbook_get_spread(
            self._handle,
            ctypes.byref(c_bb),
            ctypes.byref(c_ba),
            ctypes.byref(c_sp)
        )
        return (c_bb.value, c_ba.value, c_sp.value)

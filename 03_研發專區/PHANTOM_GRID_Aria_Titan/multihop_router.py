"""
==============================================================================
PHANTOM GRID :: ARIA TITAN (Multi-Hop Graph Router Python Bridge)
統帥: 🎖️ 霸丸總指揮官 Jack Hu ✕ 特戰軍團 PHANTOM GRID
職責:
  1. 對接 Rust 原生 Multi-Hop Graph Router 模組 (phantom_titan_rust_core.dll)
  2. 動態貨幣拓撲有向圖構建 (USD, EUR, TWD, JPY, GBP, BTC 等多節點)
  3. 多跳躍路徑遍歷與負權環偵測 (Extended Bellman-Ford / Floyd-Warshall 最優循環匯率探測)
  4. 手續費損耗 (Taker/Maker Fee) 扣除與微秒級滑點扣減後的淨利潤 (Net Profit) 篩選
  5. 支援純 Python 高相容備援模擬器 (Pure Python Fallback Engine)，雙軌嚴格等價
==============================================================================
"""

import os
import sys
import math
import ctypes
from typing import List, Tuple, Dict, Optional, Union, Any


class PurePythonMultiHopRouter:
    """純 Python 備援多跳躍圖路由模擬器 (Fallback Engine)"""

    def __init__(self, num_nodes: int = 16):
        self.num_nodes = min(num_nodes, 32)
        # edges[u][v] = {"rate": float, "fee": float, "slippage": float, "net_rate": float, "active": bool}
        self.edges = [
            [
                {"rate": 0.0, "fee": 0.0, "slippage": 0.0, "net_rate": 0.0, "active": False}
                for _ in range(self.num_nodes)
            ]
            for _ in range(self.num_nodes)
        ]

    def clear(self):
        for u in range(self.num_nodes):
            for v in range(self.num_nodes):
                self.edges[u][v] = {
                    "rate": 0.0,
                    "fee": 0.0,
                    "slippage": 0.0,
                    "net_rate": 0.0,
                    "active": False
                }

    def update_rate(self, from_idx: int, to_idx: int, rate: float, fee: float = 0.0, slippage: float = 0.0) -> bool:
        if from_idx >= self.num_nodes or to_idx >= self.num_nodes or from_idx == to_idx or rate <= 0.0:
            return False

        fee_clamped = max(0.0, min(0.9999, fee))
        slippage_clamped = max(0.0, min(0.9999, slippage))
        net_rate = rate * (1.0 - fee_clamped) * (1.0 - slippage_clamped)
        if net_rate <= 0.0:
            return False

        self.edges[from_idx][to_idx] = {
            "rate": rate,
            "fee": fee_clamped,
            "slippage": slippage_clamped,
            "net_rate": net_rate,
            "active": True
        }
        return True

    def get_path_info(self, path: List[int]) -> Optional[Tuple[float, float, float, float]]:
        if len(path) < 2:
            return None

        gross_mult = 1.0
        net_mult = 1.0
        fee_retention = 1.0
        slippage_retention = 1.0

        for i in range(len(path) - 1):
            u = path[i]
            v = path[i + 1]
            if u >= self.num_nodes or v >= self.num_nodes:
                return None
            edge = self.edges[u][v]
            if not edge["active"] or edge["rate"] <= 0.0:
                return None

            gross_mult *= edge["rate"]
            net_mult *= edge["net_rate"]
            fee_retention *= (1.0 - edge["fee"])
            slippage_retention *= (1.0 - edge["slippage"])

        total_fee = 1.0 - fee_retention
        total_slippage = 1.0 - slippage_retention
        return (gross_mult, net_mult, total_fee, total_slippage)

    def find_arbitrage_cycle(self, start_node: int = -1) -> Optional[Tuple[float, List[int]]]:
        if self.num_nodes < 3:
            return None

        if 0 <= start_node < self.num_nodes:
            return self._find_best_cycle_from_node(start_node)
        else:
            best_profit = 0.0
            best_cycle = []
            for s in range(self.num_nodes):
                res = self._find_best_cycle_from_node(s)
                if res and res[0] > best_profit:
                    best_profit, best_cycle = res

            if best_profit > 0.0 and best_cycle:
                return (best_profit, best_cycle)
            return None

    def _find_best_cycle_from_node(self, start: int) -> Optional[Tuple[float, List[int]]]:
        best_net_mult = 1.0
        best_path = []

        # 3-hop, 4-hop, 5-hop
        for n1 in range(self.num_nodes):
            if n1 == start or not self.edges[start][n1]["active"]:
                continue
            mult1 = self.edges[start][n1]["net_rate"]

            for n2 in range(self.num_nodes):
                if n2 in (start, n1) or not self.edges[n1][n2]["active"]:
                    continue
                mult2 = mult1 * self.edges[n1][n2]["net_rate"]

                # 3-hop check
                if self.edges[n2][start]["active"]:
                    total3 = mult2 * self.edges[n2][start]["net_rate"]
                    if total3 > best_net_mult:
                        best_net_mult = total3
                        best_path = [start, n1, n2, start]

                # 4-hop
                for n3 in range(self.num_nodes):
                    if n3 in (start, n1, n2) or not self.edges[n2][n3]["active"]:
                        continue
                    mult3 = mult2 * self.edges[n2][n3]["net_rate"]

                    if self.edges[n3][start]["active"]:
                        total4 = mult3 * self.edges[n3][start]["net_rate"]
                        if total4 > best_net_mult:
                            best_net_mult = total4
                            best_path = [start, n1, n2, n3, start]

                    # 5-hop
                    for n4 in range(self.num_nodes):
                        if n4 in (start, n1, n2, n3) or not self.edges[n3][n4]["active"]:
                            continue
                        mult4 = mult3 * self.edges[n3][n4]["net_rate"]

                        if self.edges[n4][start]["active"]:
                            total5 = mult4 * self.edges[n4][start]["net_rate"]
                            if total5 > best_net_mult:
                                best_net_mult = total5
                                best_path = [start, n1, n2, n3, n4, start]

                        # 6-hop
                        for n5 in range(self.num_nodes):
                            if n5 in (start, n1, n2, n3, n4) or not self.edges[n4][n5]["active"]:
                                continue
                            mult5 = mult4 * self.edges[n4][n5]["net_rate"]

                            if self.edges[n5][start]["active"]:
                                total6 = mult5 * self.edges[n5][start]["net_rate"]
                                if total6 > best_net_mult:
                                    best_net_mult = total6
                                    best_path = [start, n1, n2, n3, n4, n5, start]

        if best_net_mult > 1.0 and best_path:
            profit_pct = (best_net_mult - 1.0) * 100.0
            return (profit_pct, best_path)
        return None


class MultiHopRouter:
    """
    PHANTOM GRID Multi-Hop Graph Router
    支援原生 Rust C-ABI ctypes 微秒級加速通道，無縫 fallback 純 Python 模擬器。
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
                cls._lib.router_init.argtypes = [ctypes.c_size_t]
                cls._lib.router_init.restype = ctypes.c_void_p

                cls._lib.router_destroy.argtypes = [ctypes.c_void_p]
                cls._lib.router_destroy.restype = ctypes.c_int32

                cls._lib.router_update_rate.argtypes = [
                    ctypes.c_void_p,
                    ctypes.c_size_t,
                    ctypes.c_size_t,
                    ctypes.c_double,
                    ctypes.c_double,
                    ctypes.c_double
                ]
                cls._lib.router_update_rate.restype = ctypes.c_int32

                cls._lib.router_find_arbitrage_cycle.argtypes = [
                    ctypes.c_void_p,
                    ctypes.c_int32,
                    ctypes.POINTER(ctypes.c_size_t),
                    ctypes.c_size_t,
                    ctypes.POINTER(ctypes.c_double)
                ]
                cls._lib.router_find_arbitrage_cycle.restype = ctypes.c_int32

                cls._lib.router_get_path_info.argtypes = [
                    ctypes.c_void_p,
                    ctypes.POINTER(ctypes.c_size_t),
                    ctypes.c_size_t,
                    ctypes.POINTER(ctypes.c_double),
                    ctypes.POINTER(ctypes.c_double),
                    ctypes.POINTER(ctypes.c_double),
                    ctypes.POINTER(ctypes.c_double)
                ]
                cls._lib.router_get_path_info.restype = ctypes.c_int32

                cls._native_available = True
            except Exception as e:
                cls._native_available = False
                cls._lib = None
        else:
            cls._native_available = False

        return cls._native_available

    def __init__(
        self,
        currencies: Optional[List[str]] = None,
        max_currencies: int = 16,
        force_fallback: bool = False
    ):
        self.force_fallback = force_fallback
        self.native_available = self._init_native_lib() and not force_fallback

        if currencies:
            self.currency_names = list(currencies)
            self.num_nodes = len(self.currency_names)
        else:
            self.num_nodes = min(max_currencies, 32)
            self.currency_names = [f"CURR_{i}" for i in range(self.num_nodes)]

        self.name_to_idx = {name: idx for idx, name in enumerate(self.currency_names)}

        if self.native_available:
            self.handle = self._lib.router_init(self.num_nodes)
            self.py_engine = None
            self._max_buf_len = 16
            self._max_buf_len_c = ctypes.c_size_t(self._max_buf_len)
            self._cycle_buf = (ctypes.c_size_t * self._max_buf_len)()
            self._profit_c = ctypes.c_double(0.0)
            self._profit_ref = ctypes.byref(self._profit_c)
        else:
            self.handle = None
            self.py_engine = PurePythonMultiHopRouter(num_nodes=self.num_nodes)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.destroy()

    def destroy(self):
        if self.handle is not None and self._lib is not None:
            self._lib.router_destroy(self.handle)
            self.handle = None

    def is_native_accelerated(self) -> bool:
        return self.native_available and (self.handle is not None)

    def _resolve_idx(self, currency: Union[str, int]) -> int:
        if isinstance(currency, int):
            return currency
        if isinstance(currency, str):
            if currency in self.name_to_idx:
                return self.name_to_idx[currency]
            raise ValueError(f"Unknown currency symbol: {currency}")
        raise TypeError(f"Invalid currency identifier type: {type(currency)}")

    def update_rate(
        self,
        from_curr: Union[str, int],
        to_curr: Union[str, int],
        rate: float,
        fee: float = 0.0,
        slippage: float = 0.0
    ) -> bool:
        u = self._resolve_idx(from_curr)
        v = self._resolve_idx(to_curr)

        if self.is_native_accelerated():
            res = self._lib.router_update_rate(
                self.handle,
                ctypes.c_size_t(u),
                ctypes.c_size_t(v),
                ctypes.c_double(rate),
                ctypes.c_double(fee),
                ctypes.c_double(slippage)
            )
            return res == 0
        else:
            return self.py_engine.update_rate(u, v, rate, fee, slippage)

    def find_arbitrage_cycle(
        self,
        start_currency: Optional[Union[str, int]] = None
    ) -> Optional[Tuple[float, List[str]]]:
        start_node = -1
        if start_currency is not None:
            start_node = self._resolve_idx(start_currency)

        if self.is_native_accelerated():
            ret = self._lib.router_find_arbitrage_cycle(
                self.handle,
                ctypes.c_int32(start_node),
                self._cycle_buf,
                self._max_buf_len_c,
                self._profit_ref
            )

            if ret > 0:
                cycle_symbols = [
                    self.currency_names[self._cycle_buf[i]]
                    if self._cycle_buf[i] < len(self.currency_names)
                    else f"ID_{self._cycle_buf[i]}"
                    for i in range(ret)
                ]
                return (self._profit_c.value, cycle_symbols)
            return None
        else:
            res = self.py_engine.find_arbitrage_cycle(start_node)
            if res:
                profit, cycle_indices = res
                cycle_symbols = [
                    self.currency_names[idx] if idx < len(self.currency_names) else f"ID_{idx}"
                    for idx in cycle_indices
                ]
                return (profit, cycle_symbols)
            return None

    def get_path_info(self, path: List[Union[str, int]]) -> Optional[Dict[str, float]]:
        if len(path) < 2:
            return None

        node_indices = [self._resolve_idx(c) for c in path]

        if self.is_native_accelerated():
            path_len = len(node_indices)
            path_arr = (ctypes.c_size_t * path_len)(*node_indices)
            gross = ctypes.c_double(0.0)
            net = ctypes.c_double(0.0)
            fee = ctypes.c_double(0.0)
            slip = ctypes.c_double(0.0)

            res = self._lib.router_get_path_info(
                self.handle,
                path_arr,
                ctypes.c_size_t(path_len),
                ctypes.byref(gross),
                ctypes.byref(net),
                ctypes.byref(fee),
                ctypes.byref(slip)
            )

            if res == 0:
                net_val = net.value
                return {
                    "gross_multiplier": gross.value,
                    "net_multiplier": net_val,
                    "total_fee": fee.value,
                    "total_slippage": slip.value,
                    "net_profit_pct": (net_val - 1.0) * 100.0
                }
            return None
        else:
            res = self.py_engine.get_path_info(node_indices)
            if res:
                gross, net, fee, slip = res
                return {
                    "gross_multiplier": gross,
                    "net_multiplier": net,
                    "total_fee": fee,
                    "total_slippage": slip,
                    "net_profit_pct": (net - 1.0) * 100.0
                }
            return None

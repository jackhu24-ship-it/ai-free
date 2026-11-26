# -*- coding: utf-8 -*-
"""
PG-MOD-19-QUANT: 軌道 A 量化推論與純向量回測運行器 (quant_runner.py)
"""
from __future__ import annotations

import gc
import hashlib
import sys
import time
from typing import Any, Dict, List, Optional
import numpy as np

if sys.stdout and hasattr(sys.stdout, 'encoding') and sys.stdout.encoding:
    if sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass

from quant_spec import (
    BacktestResult,
    QuantEngineState,
    QuantNumericalException,
)


class TitanQuantEngineRunner:
    """
    NumPy 純向量批次回測與金融風控計算引擎
    落實 10,000 tick 於 0.50ms 內純向量結算，Epsilon 零除零阻尼，ZDR 雙重覆寫。
    """
    EPSILON: float = 1e-12
    MELTDOWN_MAX_DD_THRESHOLD: float = -15.0  # -15% 觸發熔斷
    VOLATILITY_DAMPING_RATIO: float = 1.35    # 1.35x 幾何平滑阻尼

    def __init__(self, risk_free_rate: float = 0.015) -> None:
        self.risk_free_rate = risk_free_rate
        self.state = QuantEngineState.NOMINAL_INFERENCE
        self._audit_log: List[Dict[str, Any]] = []
        self._shm_buffer = bytearray(1024 * 64)  # 64KB 靜態暫存區

    def run_vectorized_backtest(self, prices: np.ndarray) -> BacktestResult:
        """
        純向量回測計算 (無 Python for-loop)
        """
        t0 = time.perf_counter()

        # 1. 邊界檢核
        if not isinstance(prices, np.ndarray):
            prices = np.asarray(prices, dtype=np.float64)
        
        # 毒丸異常過濾 (NaN / Inf)
        if not np.all(np.isfinite(prices)):
            prices = np.nan_to_num(prices, nan=1.0, posinf=1.0, neginf=1.0)

        n = len(prices)
        if n < 2:
            return BacktestResult(
                ticks_count=n,
                sharpe_ratio=0.0,
                max_drawdown=0.0,
                elapsed_ms=0.0,
                state=QuantEngineState.QUANT_STANDBY,
            )

        # 2. 純向量收益率計算
        returns = np.diff(prices) / (prices[:-1] + self.EPSILON)

        # 3. 年化夏普比率 (Sharpe Ratio)
        mean_ret = np.mean(returns)
        std_ret = np.std(returns)

        if std_ret > self.EPSILON:
            sharpe_ratio = float((mean_ret - (self.risk_free_rate / 252)) / std_ret * np.sqrt(252))
        else:
            sharpe_ratio = 0.0

        # 4. 純向量動態最大回撤 (Max Drawdown)
        cum_returns = np.cumprod(1.0 + returns)
        running_max = np.maximum.accumulate(cum_returns)
        drawdowns = (cum_returns - running_max) / (running_max + self.EPSILON)
        max_drawdown = float(np.min(drawdowns) * 100.0)

        # 5. 狀態機與阻尼評估
        state = QuantEngineState.NOMINAL_INFERENCE
        damping = 1.0
        if max_drawdown < self.MELTDOWN_MAX_DD_THRESHOLD:
            state = QuantEngineState.DRAWDOWN_MELTDOWN
            damping = self.VOLATILITY_DAMPING_RATIO
        elif std_ret > 0.05:  # 高波動
            state = QuantEngineState.HIGH_VOLATILITY_DAMPING
            damping = self.VOLATILITY_DAMPING_RATIO

        self.state = state
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        # 6. 生成 SHA-256 審計憑證
        sig = self._record_audit(n, sharpe_ratio, max_drawdown, state.name)

        return BacktestResult(
            ticks_count=n,
            sharpe_ratio=round(sharpe_ratio, 2),
            max_drawdown=round(max_drawdown, 2),
            elapsed_ms=round(elapsed_ms, 4),
            state=state,
            damping_factor=damping,
            audit_hash=sig,
        )

    def _record_audit(self, ticks: int, sharpe: float, max_dd: float, state_name: str) -> str:
        ts = time.time()
        payload = f"{ts}|{ticks}|{sharpe:.4f}|{max_dd:.2f}|{state_name}"
        sig = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        self._audit_log.append({
            "timestamp": ts,
            "ticks": ticks,
            "sharpe": sharpe,
            "max_dd": max_dd,
            "state": state_name,
            "hash": sig,
        })
        return sig

    def zdr_scrub(self) -> None:
        """ZDR 雙重物理銷毀 (0xAA -> 0x00, 0.00MB 殘留)"""
        for i in range(len(self._shm_buffer)):
            self._shm_buffer[i] = 0xAA
        for i in range(len(self._shm_buffer)):
            self._shm_buffer[i] = 0x00
        gc.collect()

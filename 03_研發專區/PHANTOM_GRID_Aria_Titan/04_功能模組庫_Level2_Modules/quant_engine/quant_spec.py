# -*- coding: utf-8 -*-
"""
PG-MOD-19-QUANT: 軌道 B 抽象規格契約與量化常數 (quant_spec.py)
"""
from __future__ import annotations

import enum
from dataclasses import dataclass, field
import time
from typing import Any, Dict, Optional


class QuantEngineState(enum.IntEnum):
    """量化引擎運行狀態機列舉"""
    QUANT_STANDBY = 0
    NOMINAL_INFERENCE = 1
    HIGH_VOLATILITY_DAMPING = 2
    DRAWDOWN_MELTDOWN = 3


@dataclass
class BacktestResult:
    """純向量回測結算數據契約"""
    ticks_count: int
    sharpe_ratio: float
    max_drawdown: float
    elapsed_ms: float
    state: QuantEngineState = QuantEngineState.NOMINAL_INFERENCE
    damping_factor: float = 1.0
    audit_hash: str = ""
    timestamp: float = field(default_factory=time.time)


class QuantNumericalException(Exception):
    """量化數值異常"""
    pass

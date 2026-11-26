# -*- coding: utf-8 -*-
"""
PG-MOD-18-FAILSAFE: 軌道 B 抽象規格契約與車規常數 (failsafe_spec.py)
Conforms to ISO 26262 ASIL-D, IEC 61508 SIL 3, and AUTOSAR Safety.
"""
from __future__ import annotations

import enum
import time
from dataclasses import dataclass, field
from typing import Any, Dict, Optional


class FailSafeState(enum.IntEnum):
    """ASIL-D 五階段確定性安全狀態機列舉"""
    FS_INIT = 0                 # 冷啟動初始化中
    NOMINAL_MONITORING = 1      # 標稱監控健康巡檢 (繼電器閉合，全功率輸出)
    FAULT_DETECTED = 2          # 捕獲故障信號，進入仲裁評估期
    DEGRADED_SAFE_STATE = 3     # 降額安全運行狀態 (功率受限 <= 30%)
    EMERGENCY_LOCKOUT = 4       # 緊急硬鎖定 (物理繼電器斷開，扭矩 0%，不可逆)


class FaultSeverity(enum.IntEnum):
    """故障嚴重度階梯"""
    INFO = 0                    # 提示訊息，無功能影響
    WARNING = 1                 # 輕微警告 (如單次 CRC 重傳)
    DEGRADED = 2                # 降額級故障 (如電芯微溫)
    CRITICAL = 3                # 致命級故障 (如總線短路、熱失控、看門狗超時)


class RelayStatus(enum.IntEnum):
    """實體安全繼電器硬體狀態"""
    RELAY_CLOSED = 1            # 閉合使能 (供電正常)
    RELAY_OPEN = 0              # 斷開釋放 (斷電抱閘)


@dataclass(frozen=True)
class FaultEvent:
    """故障注入與事件結構"""
    source: str
    fault_code: int
    severity: FaultSeverity
    description: str
    timestamp: float = field(default_factory=time.time)


@dataclass
class FailSafeStatusReport:
    """狀態機運行回執"""
    state: FailSafeState
    relay_status: RelayStatus
    torque_limit_pct: float
    watchdog_alive: bool
    ftti_latency_ms: float
    last_fault: Optional[FaultEvent] = None
    is_locked: bool = False
    audit_hash: str = ""
    timestamp: float = field(default_factory=time.time)


class FailSafeException(Exception):
    """故障安全核心異常"""
    pass


class LockoutViolationException(FailSafeException):
    """嘗試非法重置 EMERGENCY_LOCKOUT 鎖定時拋出"""
    pass

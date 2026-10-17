# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Cognitive Reasoning Engine (PG-MOD-10-COG)
Step 2 [軌道 B]: 規格契約、數值常數與狀態機合約定義
"""
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List
from enum import Enum

# ==============================================================================
# 1. 物理邊界與硬性安全常數 (Security Invariants)
# ==============================================================================
MAX_PAYLOAD_BYTES: int = 64 * 1024          # 64 KB 封包上限
MAX_VRAM_GIB: float = 50.0                  # 50.0 GiB 顯存熔斷警戒線
NOMINAL_LATENCY_BUDGET_MS: float = 5.0      # Fast-Path 延遲上限 (< 5ms)
SLOW_PATH_BUDGET_MS: float = 50.0           # Slow-Path 延遲上限 (< 50ms)
NOMINAL_DRIFT_THRESHOLD: float = 0.08       # 幾何漂移標稱閾值
CRITICAL_DRIFT_THRESHOLD: float = 0.15      # 幾何漂移極限抱閘閾值
RIGID_DAMPING_FACTOR: float = 1.35          # 1.35x 剛性幾何阻尼
FTTI_ESTOP_TIMEOUT_MS: float = 50.0         # 50ms ASIL-D 故障容忍時間間隔 (FTTI)

class CognitiveState(Enum):
    STANDBY = "STANDBY"
    INGRESS = "INGRESS"
    STAGING = "STAGING"
    COMPUTING = "COMPUTING"
    GOVERNANCE = "GOVERNANCE"
    DISPATCHED = "DISPATCHED"
    EMERGENCY_TRIP = "EMERGENCY_TRIP"

@dataclass
class CognitiveRequest:
    jsonrpc: str
    method: str
    params: Dict[str, Any]
    id: int

@dataclass
class CognitiveResponse:
    jsonrpc: str
    result: Optional[Dict[str, Any]]
    error: Optional[Dict[str, Any]]
    id: int

@dataclass
class TrajectoryWaypoint:
    x: float
    y: float
    v: float
    heading: float

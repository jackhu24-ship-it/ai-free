# -*- coding: utf-8 -*-
"""
PG-MOD-20-BUS: 軌道 B 微總線資料契約與狀態列舉 (bus_spec.py)
"""
from __future__ import annotations

import enum
from dataclasses import dataclass, field
import time
from typing import Any, Dict, List, Optional


class BusStage(enum.IntEnum):
    """五階段微總線狀態列舉"""
    BUS_INIT = 0
    SENSOR_INGRESS_STAGE = 1        # MOD-12 6DoF
    COGNITIVE_DECISION_STAGE = 2    # MOD-10 Intent
    DAG_ORCHESTRATION_STAGE = 3     # MOD-09 DAG
    EMBODIED_ACTUATION_STAGE = 4    # MOD-11 Servo
    GOVERNANCE_PURGE_STAGE = 5      # ZDR Purge


@dataclass
class BusMessagePayload:
    """微總線承載資料"""
    pose_residual: float = 0.03
    intent: str = "SAFE_NAVIGATE_FORWARD"
    dag_nodes_count: int = 4
    jerk_value: float = 0.8
    timestamp: float = field(default_factory=time.time)


@dataclass
class BusPipelineResult:
    """微總線五階流水線結算回執"""
    stage: BusStage
    success: bool
    latency_ms: float
    bus_receipt: str
    zdr_residual_mb: float = 0.0
    audit_hash: str = ""
    timestamp: float = field(default_factory=time.time)


class BusValidationException(Exception):
    """微總線檢驗失敗異常"""
    pass

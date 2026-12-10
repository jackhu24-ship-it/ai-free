# -*- coding: utf-8 -*-
from dataclasses import dataclass
from enum import Enum
from typing import Optional

class CriticState(Enum):
    STANDBY = "CRITIC_STANDBY"
    EVALUATING = "METRIC_EVALUATION"
    NOMINAL = "CRITIC_NOMINAL"
    DAMPED_DEGRADED = "DAMPED_DEGRADED"
    EMERGENCY_TRIPPED = "EMERGENCY_TRIPPED"
    ZDR_GOVERNANCE = "ZDR_GOVERNANCE"

@dataclass(frozen=True)
class CriticCeilings:
    MAX_TORQUE_NM: float = 85.0
    NOMINAL_TORQUE_NM: float = 45.0
    MAX_ACC_MPS2: float = 12.0
    MAX_COMPUTE_LATENCY_MS: float = 0.0015
    NOMINAL_DRIFT_THRESHOLD: float = 0.08
    CRITICAL_DRIFT_THRESHOLD: float = 0.15
    MAX_CONSECUTIVE_DRIFT: int = 3
    RIGID_DAMPING_FACTOR: float = 1.35
    MAX_FTTI_LATENCY_MS: float = 50.0
    MAX_ZDR_RESIDUAL_MB: float = 0.00

@dataclass
class CriticFrame:
    frame_id: int
    torque_nm: float
    acc_mps2: float
    geodesic_residual: float
    timestamp_ns: int

@dataclass
class CriticTelemetry:
    frame_id: int
    state: CriticState
    damping_factor: float
    compute_latency_ms: float
    e_stop_active: bool
    zdr_residual_mb: float
    worm_hash: str = ""
    error_message: Optional[str] = None
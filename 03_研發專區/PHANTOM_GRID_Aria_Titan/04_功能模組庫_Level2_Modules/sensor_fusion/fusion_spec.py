# -*- coding: utf-8 -*-
from dataclasses import dataclass
from enum import Enum
from typing import Optional, Dict, Any

class FusionState(Enum):
    STANDBY = "FUSION_STANDBY"
    INGRESS = "FUSION_INGRESS"
    COMMITTED = "POSITION_COMMITTED"
    DAMPED = "DAMPED_DEGRADED"
    EMERGENCY_TRIPPED = "EMERGENCY_TRIPPED"
    ZDR_GOVERNANCE = "ZDR_GOVERNANCE"

@dataclass(frozen=True)
class FusionCeilings:
    MAX_RESIDUAL_THRESHOLD: float = 0.20
    NOMINAL_RESIDUAL_THRESHOLD: float = 0.08
    MAX_FUSION_LATENCY_MS: float = 2.5
    NOMINAL_FUSION_LATENCY_MS: float = 1.5
    MAX_FTTI_LATENCY_MS: float = 50.0
    RIGID_DAMPING_FACTOR: float = 1.35
    MAX_ZDR_RESIDUAL_MB: float = 0.00

@dataclass
class SensorDataPacket:
    packet_id: str
    residual_error: float
    fusion_latency_ms: float
    is_safe_valence: bool
    payload_data: Dict[str, Any]
    timestamp_ns: int

@dataclass
class FusionTelemetry:
    packet_id: str
    state: FusionState
    damping_factor: float
    fusion_latency_ms: float
    e_stop_active: bool
    zdr_residual_mb: float
    worm_hash: str = ""
    error_message: Optional[str] = None
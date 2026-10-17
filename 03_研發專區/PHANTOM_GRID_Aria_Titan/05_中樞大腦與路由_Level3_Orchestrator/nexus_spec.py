# -*- coding: utf-8 -*-
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Any, Optional

class NexusState(Enum):
    STANDBY = "NEXUS_STANDBY"
    INGRESS_SYNC = "INGRESS_SYNC"
    ROUTING_NOMINAL = "ROUTING_NOMINAL"
    DAMPED_DEGRADED = "DAMPED_DEGRADED"
    EMERGENCY_TRIPPED = "EMERGENCY_TRIPPED"
    ZDR_GOVERNANCE = "ZDR_GOVERNANCE"

class BusChannel(Enum):
    CAN_FD = "CAN_FD_64B"
    SOME_IP = "SOME_IP_128B"
    PTP_CLOCK = "PTP_IEEE1588"

@dataclass(frozen=True)
class NexusCeilings:
    MAX_PTP_SKEW_MS: float = 5.0
    MAX_VRAM_PEAK_GB: float = 50.0
    WARN_VRAM_PEAK_GB: float = 45.0
    MAX_CROSS_BUS_LATENCY_MS: float = 0.05
    MIN_COMM_OVERLAP_RATIO: float = 0.85
    CRITICAL_COMM_OVERLAP_RATIO: float = 0.70
    NOMINAL_DRIFT_THRESHOLD: float = 0.08
    CRITICAL_DRIFT_THRESHOLD: float = 0.15
    MAX_FTTI_LATENCY_MS: float = 50.0
    NOMINAL_FTTI_LATENCY_MS: float = 20.0
    RIGID_DAMPING_FACTOR: float = 1.35
    DRIFT_DAMPING_FACTOR: float = 1.25
    MAX_ZDR_RESIDUAL_MB: float = 0.00

@dataclass
class NexusPacket:
    frame_id: int
    channel: BusChannel
    payload_size: int
    timestamp_ns: int
    data_hash: str
    geodesic_residual: float = 0.01
    ptp_skew_ms: float = 0.5
    allocated_vram_gb: float = 20.0
    is_corrupted: bool = False

@dataclass
class NexusTelemetry:
    cycle_index: int
    state: NexusState
    cross_bus_latency_ms: float
    current_damping: float
    vram_peak_gb: float
    ptp_skew_ms: float
    e_stop_active: bool
    zdr_residual_mb: float
    worm_hash: str = ""
    error_message: Optional[str] = None
# -*- coding: utf-8 -*-
from dataclasses import dataclass
from enum import Enum
from typing import Optional, List, Dict, Any

class VaultState(Enum):
    STANDBY = "VAULT_STANDBY"
    STATE_INGRESS = "STATE_INGRESS"
    VAULT_COMMITTED = "VAULT_COMMITTED"
    DAMPED_DEGRADED = "DAMPED_DEGRADED"
    EMERGENCY_TRIPPED = "EMERGENCY_TRIPPED"
    ZDR_GOVERNANCE = "ZDR_GOVERNANCE"

@dataclass(frozen=True)
class VaultCeilings:
    MIN_TMR_RATIO: float = 0.67
    NOMINAL_WAL_LATENCY_MS: float = 0.50
    MAX_WAL_LATENCY_MS: float = 1.00
    CRITICAL_TIMEOUT_MS: float = 2.00
    MAX_FTTI_LATENCY_MS: float = 50.0
    RIGID_DAMPING_FACTOR: float = 1.35
    MAX_DRIFT_DELTA: float = 0.08
    MAX_ZDR_RESIDUAL_MB: float = 0.00

@dataclass
class StateTransaction:
    tx_id: str
    state_payload: Dict[str, Any]
    channel_hashes: List[str]
    is_valid_digest: bool
    drift_delta: float
    timestamp_ns: int

@dataclass
class VaultTelemetry:
    tx_id: str
    state: VaultState
    tmr_passed: bool
    damping_factor: float
    latency_ms: float
    e_stop_active: bool
    zdr_residual_mb: float
    worm_hash: str = ""
    error_message: Optional[str] = None
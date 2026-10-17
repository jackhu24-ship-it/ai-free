# -*- coding: utf-8 -*-
from dataclasses import dataclass
from enum import Enum
from typing import Optional, Dict, Any

class MCPState(Enum):
    STANDBY = "MCP_STANDBY"
    INGRESS_VALIDATION = "RPC_INGRESS"
    TOOL_DISPATCHING = "TOOL_DISPATCH"
    EMERGENCY_TRIPPED = "EMERGENCY_TRIPPED"
    ZDR_GOVERNANCE = "ZDR_GOVERNANCE"

@dataclass(frozen=True)
class MCPCeilings:
    MAX_DISPATCH_LATENCY_MS: float = 5.0
    NOMINAL_DISPATCH_LATENCY_MS: float = 1.0
    MAX_FTTI_LATENCY_MS: float = 50.0
    MAX_TORQUE_LIMIT_NM: float = 85.0
    MAX_BURST_QPS: int = 2000
    MAX_ZDR_RESIDUAL_MB: float = 0.00

@dataclass
class MCPRequest:
    call_id: str
    method: str
    params: Dict[str, Any]
    timestamp_ns: int
    is_malicious: bool = False

@dataclass
class MCPResponse:
    call_id: str
    state: MCPState
    success: bool
    latency_ms: float
    e_stop_active: bool
    zdr_residual_mb: float
    worm_hash: str = ""
    error_message: Optional[str] = None
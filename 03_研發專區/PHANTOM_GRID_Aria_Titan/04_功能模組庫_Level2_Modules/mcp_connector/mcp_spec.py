# -*- coding: utf-8 -*-
from dataclasses import dataclass
from typing import Dict, Any, Optional

MAX_PAYLOAD_BYTES = 64 * 1024
MAX_VRAM_GIB = 50.0
NOMINAL_DRIFT_THRESHOLD = 0.08
RIGID_DAMPING_FACTOR = 1.35

@dataclass
class MCPRequest:
    jsonrpc: str
    method: str
    params: Dict[str, Any]
    id: int

@dataclass
class MCPResponse:
    jsonrpc: str
    result: Optional[Dict[str, Any]]
    error: Optional[Dict[str, Any]]
    id: int
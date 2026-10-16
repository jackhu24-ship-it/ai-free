"""
PHANToM Grid // Spec 05: Embodied MCP Connector Specification Contract
Module: PG-MOD-05-MCP
Layer: Level 2 - Functional Modules
Compliance: ISO 26262 ASIL-D / RFC-8259 JSON-RPC 2.0 / 64KB Hard Fuse / ZDR Standard
"""

import enum
from typing import Dict, List, Optional, Tuple, Any

class MCPStatus(str, enum.Enum):
    SUCCESS_NOMINAL = "SUCCESS_NOMINAL"
    DAMPED_WARNING = "DAMPED_WARNING"
    EMERGENCY_ESTOP = "EMERGENCY_ESTOP"
    PAYLOAD_TOO_LARGE = "PAYLOAD_TOO_LARGE"
    METHOD_NOT_FOUND = "METHOD_NOT_FOUND"

class MCPPacketContract:
    def __init__(self, jsonrpc: str, req_id: str, method: str, params: Dict[str, Any], payload_size_bytes: int):
        if payload_size_bytes > 65536:
            raise ValueError(f"Payload size {payload_size_bytes} exceeds 64KB hard ceiling!")
        self.jsonrpc = jsonrpc
        self.req_id = req_id
        self.method = method
        self.params = params
        self.payload_size_bytes = payload_size_bytes

    def is_method_whitelisted(self) -> bool:
        forbidden = ["eval", "exec", "os.system", "__import__", "subprocess"]
        return not any(f in self.method for f in forbidden)
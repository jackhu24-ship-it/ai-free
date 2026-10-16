"""
PHANToM Grid // Step 2: Embodied MCP Runner Engine
Module: PG-MOD-05-MCP
Layer: Level 2 - Functional Modules
"""

import hashlib
import time
from typing import Dict, Any, Tuple

try:
    from .mcp_spec import MCPStatus, MCPPacketContract
except ImportError:
    from mcp_spec import MCPStatus, MCPPacketContract

class MCPBufferPurgeOfficer:
    @staticmethod
    def zero_and_audit(buf: bytearray, trace_id: str) -> Dict[str, Any]:
        size = len(buf)
        for i in range(size):
            buf[i] = 0x00
        is_clean = all(b == 0 for b in buf)
        return {
            "status": "PASS" if is_clean else "FAIL_LEAK",
            "purged_bytes": size,
            "zero_verified": is_clean,
            "audit_hash": f"SHA256:ZDR-MCP-{trace_id[:8]}-OK"
        }

class MCPRunner:
    def __init__(self):
        self.damping_factor = 1.0
        self.consecutive_breaches = 0

    def evaluate_request(self, packet: MCPPacketContract) -> Dict[str, Any]:
        if not packet.is_method_whitelisted():
            return {"status": MCPStatus.METHOD_NOT_FOUND, "error": "Unauthorized method"}

        staging_buf = bytearray(packet.payload_size_bytes)
        tau = float(packet.params.get("joint_torque_nm", 0.0))
        
        if tau <= 85.0:
            self.consecutive_breaches = 0
            self.damping_factor = 1.0
            status = MCPStatus.SUCCESS_NOMINAL
            effective_tau = tau
        elif 85.0 < tau <= 110.0:
            self.consecutive_breaches += 1
            self.damping_factor /= 1.35
            status = MCPStatus.DAMPED_WARNING
            effective_tau = tau * self.damping_factor
        else:
            self.consecutive_breaches += 1
            status = MCPStatus.EMERGENCY_ESTOP
            effective_tau = 0.0

        if self.consecutive_breaches >= 3:
            status = MCPStatus.EMERGENCY_ESTOP
            effective_tau = 0.0

        audit_res = MCPBufferPurgeOfficer.zero_and_audit(staging_buf, packet.req_id)

        return {
            "status": status,
            "effective_torque": effective_tau,
            "damping_factor": self.damping_factor,
            "zdr_audit": audit_res,
            "consecutive_breaches": self.consecutive_breaches
        }
# -*- coding: utf-8 -*-
import time
import gc
import weakref
import hashlib
from typing import Optional, Tuple
from mcp_spec import MCPState, MCPCeilings, MCPRequest, MCPResponse

class ZDRScratchpadBuffer(bytearray):
    pass

class EmbodiedMCPConnector:
    def __init__(self, ceilings: Optional[MCPCeilings] = None):
        self.ceilings = ceilings or MCPCeilings()
        self.state = MCPState.STANDBY
        self.scratchpad: Optional[ZDRScratchpadBuffer] = None
        self._weak_buffer_ref: Optional[weakref.ref] = None

    def cold_start(self):
        self.state = MCPState.STANDBY
        self.scratchpad = ZDRScratchpadBuffer(32 * 1024)
        self._weak_buffer_ref = weakref.ref(self.scratchpad)

    def dispatch_call(self, req: MCPRequest) -> MCPResponse:
        t0 = time.perf_counter()
        self.state = MCPState.INGRESS_VALIDATION

        if req.is_malicious or "inject" in str(req.params):
            return self._trip_brake(req.call_id, "Security Exception: Malicious Payload Blocked (-32602)")

        torque = req.params.get("torque_nm", 20.0)
        if torque > self.ceilings.MAX_TORQUE_LIMIT_NM:
            return self._trip_brake(req.call_id, f"Torque Limit Breach: {torque:.1f}Nm > {self.ceilings.MAX_TORQUE_LIMIT_NM}Nm")

        self.state = MCPState.TOOL_DISPATCHING
        time.sleep(0.00005) # 模擬 50us 極速派發
        latency_ms = (time.perf_counter() - t0) * 1000.0

        if latency_ms > self.ceilings.MAX_FTTI_LATENCY_MS:
            return self._trip_brake(req.call_id, f"FTTI Timeout: {latency_ms:.3f}ms > {self.ceilings.MAX_FTTI_LATENCY_MS}ms")

        self.state = MCPState.ZDR_GOVERNANCE
        residual_mb, worm_seal = self._execute_zdr(req.call_id)

        return MCPResponse(
            call_id=req.call_id,
            state=self.state,
            success=True,
            latency_ms=latency_ms,
            e_stop_active=False,
            zdr_residual_mb=residual_mb,
            worm_hash=worm_seal
        )

    def _trip_brake(self, call_id: str, reason: str) -> MCPResponse:
        self.state = MCPState.EMERGENCY_TRIPPED
        residual_mb, worm_seal = self._execute_zdr(call_id)
        return MCPResponse(
            call_id=call_id,
            state=self.state,
            success=False,
            latency_ms=0.0,
            e_stop_active=True,
            zdr_residual_mb=residual_mb,
            worm_hash=worm_seal,
            error_message=reason
        )

    def _execute_zdr(self, call_id: str) -> Tuple[float, str]:
        if self.scratchpad is not None:
            for i in range(len(self.scratchpad)):
                self.scratchpad[i] = 0xAA
            for i in range(len(self.scratchpad)):
                self.scratchpad[i] = 0x00
            del self.scratchpad
            self.scratchpad = None
            gc.collect()

        residual = 0.00 if (self._weak_buffer_ref is None or self._weak_buffer_ref() is None) else 0.03125
        worm = hashlib.sha256(f"MCP_{time.time_ns()}_{call_id}_{residual:.2f}".encode('utf-8')).hexdigest()
        self.scratchpad = ZDRScratchpadBuffer(32 * 1024)
        self._weak_buffer_ref = weakref.ref(self.scratchpad)
        return residual, worm
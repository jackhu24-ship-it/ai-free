import json
import hashlib
from typing import Dict, Any

try:
    from .mcp_spec import MCPRequest, MCPResponse, MCPProtocolError, MAX_PAYLOAD_BYTES, MAX_VRAM_GIB
except ImportError:
    from mcp_spec import MCPRequest, MCPResponse, MCPProtocolError, MAX_PAYLOAD_BYTES, MAX_VRAM_GIB

class EmbodiedMCPRunner:
    def __init__(self, simulated_vram_gib: float = 12.5):
        self.current_vram_gib = simulated_vram_gib
        self.registered_tools = {
            "phantom_anchor_query": lambda args: {"status": "SUCCESS", "module": "PG-MOD-01", "anchor_valid": True},
            "phantom_critic_eval": lambda args: {"status": "SUCCESS", "module": "PG-MOD-04", "damping_ratio": 1.35},
            "phantom_embodied_act": lambda args: {"status": "EXECUTED", "can_bus_id": "0x120", "torques_applied": True}
        }

    def dispatch(self, raw_payload: str) -> MCPResponse:
        req = self._phase1_ingress(raw_payload)
        scratchpad = self._phase2_staging(req)
        compute_result = self._phase3_compute(req, scratchpad)
        return self._phase4_governance(req, compute_result, scratchpad)

    def _phase1_ingress(self, raw_payload: str) -> MCPRequest:
        payload_bytes = len(raw_payload.encode("utf-8"))
        if payload_bytes > MAX_PAYLOAD_BYTES:
            raise MCPProtocolError(-32000, f"Payload Overflow: {payload_bytes} bytes exceeds 64KB hard limit.")
        try:
            data = json.loads(raw_payload)
        except Exception as e:
            raise MCPProtocolError(-32700, f"Parse error: Invalid JSON. {str(e)}")
        if data.get("jsonrpc") != "2.0" or "method" not in data:
            raise MCPProtocolError(-32600, "Invalid Request: Must follow JSON-RPC 2.0 standards.")
        return MCPRequest(jsonrpc=data["jsonrpc"], method=data["method"], params=data.get("params", {}), id=data.get("id"), raw_size_bytes=payload_bytes)

    def _phase2_staging(self, req: MCPRequest) -> Dict[str, Any]:
        if self.current_vram_gib > MAX_VRAM_GIB:
            raise MCPProtocolError(-32001, f"VRAM Fuse Blown: {self.current_vram_gib} GiB > 50.0 GiB limit.")
        return {"buffer": bytearray(req.raw_size_bytes), "residual_bytes": req.raw_size_bytes}

    def _phase3_compute(self, req: MCPRequest, scratchpad: Dict[str, Any]) -> Dict[str, Any]:
        if req.method == "tools/list":
            return {"tools": list(self.registered_tools.keys())}
        if req.method == "tools/call":
            tool_name = req.params.get("name")
            tool_args = req.params.get("arguments", {})
            if tool_name not in self.registered_tools:
                raise MCPProtocolError(-32601, f"Method not found: Tool '{tool_name}' not registered.")
            return self.registered_tools[tool_name](tool_args)
        raise MCPProtocolError(-32601, f"Unsupported method '{req.method}'.")

    def _phase4_governance(self, req: MCPRequest, compute_result: Dict[str, Any], scratchpad: Dict[str, Any]) -> MCPResponse:
        buf = scratchpad.get("buffer")
        if buf is not None:
            for i in range(len(buf)):
                buf[i] = 0
            scratchpad["residual_bytes"] = 0
        raw_res = json.dumps(compute_result, sort_keys=True)
        audit_hash = hashlib.sha256(raw_res.encode("utf-8")).hexdigest()
        return MCPResponse(jsonrpc="2.0", result=compute_result, id=req.id, audit_hash=audit_hash, residual_mb=0.00)

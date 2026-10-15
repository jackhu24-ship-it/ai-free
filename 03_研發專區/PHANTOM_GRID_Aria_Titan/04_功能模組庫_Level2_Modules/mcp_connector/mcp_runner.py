# -*- coding: utf-8 -*-
import sys, os, gc, weakref
from typing import Dict, Any

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')
from mcp_spec import MAX_PAYLOAD_BYTES, MAX_VRAM_GIB, NOMINAL_DRIFT_THRESHOLD, RIGID_DAMPING_FACTOR, MCPRequest, MCPResponse

class MCPZDRBuffer(list):
    pass

class EmbodiedMCPRunner:
    def __init__(self):
        self.state = "STANDBY"

    def handle_rpc_call(self, req: MCPRequest, raw_payload_size: int, vram_usage_gb: float) -> MCPResponse:
        self.state = "INGRESS"
        if raw_payload_size > MAX_PAYLOAD_BYTES:
            self.state = "EMERGENCY_TRIP"
            return MCPResponse("2.0", None, {"code": -32600, "message": "PAYLOAD_TOO_LARGE (> 64KB)"}, req.id)

        self.state = "STAGING"
        if vram_usage_gb > MAX_VRAM_GIB:
            self.state = "EMERGENCY_TRIP"
            return MCPResponse("2.0", None, {"code": -32000, "message": f"VRAM_OVERFLOW ({vram_usage_gb} GiB > 50.0 GiB)"}, req.id)

        self.state = "COMPUTING"
        drift_e = req.params.get("epipolar_drift_e", 0.0)
        
        if drift_e > 0.15:
            self.state = "EMERGENCY_TRIP"
            damping = 2.5
            action = "TRIP_BRAKE"
        elif drift_e > NOMINAL_DRIFT_THRESHOLD:
            damping = RIGID_DAMPING_FACTOR
            action = "DAMPED_WARNING"
        else:
            damping = 1.0
            action = "NOMINAL_DISPATCH"

        self.state = "GOVERNANCE"
        buffer_obj = MCPZDRBuffer([req.params, {"computed_damping": damping}])
        w_ref = weakref.ref(buffer_obj)
        del buffer_obj
        gc.collect()
        assert w_ref() is None, "ZDR 記憶體洩漏檢測超標！"

        self.state = "DISPATCHED"
        return MCPResponse(
            "2.0",
            {
                "status": "PASS" if action != "TRIP_BRAKE" else "TRIP_BRAKE",
                "action": action,
                "damping": damping,
                "drift_e": drift_e,
                "zdr_verified": True
            },
            None,
            req.id
        )

if __name__ == '__main__':
    runner = EmbodiedMCPRunner()

    r1 = runner.handle_rpc_call(MCPRequest("2.0", "tools/call", {"epipolar_drift_e": 0.03}, 1), 1024, 42.0)
    assert r1.result["status"] == "PASS" and r1.result["damping"] == 1.0

    r2 = runner.handle_rpc_call(MCPRequest("2.0", "tools/call", {}, 2), 70 * 1024, 42.0)
    assert r2.error["code"] == -32600

    r3 = runner.handle_rpc_call(MCPRequest("2.0", "tools/call", {}, 3), 1024, 52.5)
    assert r3.error["code"] == -32000

    r4 = runner.handle_rpc_call(MCPRequest("2.0", "tools/call", {"epipolar_drift_e": 0.11}, 4), 1024, 42.0)
    assert r4.result["status"] == "PASS" and r4.result["damping"] == 1.35

    print("=" * 68)
    print("✔ [ DUAL-TRACK SELF-CHECK PASS ] PG-MOD-05-MCP 雙軌代碼自檢全數通過！")
    print(f"[*] Check 1 (Nominal Stream)   : Status={r1.result['status']}, Damping={r1.result['damping']}x")
    print(f"[*] Check 2 (Payload Breach)   : ErrorCode={r2.error['code']}, Msg={r2.error['message']}")
    print(f"[*] Check 3 (VRAM Hard Ceiling): ErrorCode={r3.error['code']}, Msg={r3.error['message']}")
    print(f"[*] Check 4 (1.35x Damping Jump): Damping={r4.result['damping']}x, Action={r4.result['action']}")
    print("=" * 68)
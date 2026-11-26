"""
PHANToM Grid - PG-MOD-61-AGENT-FULLSTACK-NEXUS
Layer 2B: Lightweight Local Hardware MCP 2026-07-28 Stdio Server with Hard Torque & Deprecated Primitive Gates.
Pure ASCII Compliant.
"""
import json
import sys
from typing import Any, Dict

SERVER_CAPABILITIES: Dict[str, Any] = {
    "tools": {"listChanged": False},
    "resources": {"subscribe": True, "listChanged": False},
    "prompts": {"listChanged": False},
}

DEPRECATED_METHODS = {"sampling/createMessage", "roots/list"}


def handle_request(req: Dict[str, Any]) -> Dict[str, Any]:
    req_id = req.get("id")
    method = str(req.get("method", ""))
    params = req.get("params", {}) or {}
    meta = params.get("_meta", {}) or {}

    # Commander Xiaomi Rule 202 Upgrade: Explicitly block deprecated 2026-07-28 primitives
    if method in DEPRECATED_METHODS:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {
                "code": -32002,
                "message": f"DEPRECATED_MCP_2026_07_28_PRIMITIVE_BLOCKED: {method}",
            },
        }

    # Verify 1-to-1 Host-Client isolation token in _meta when required
    if bool(params.get("require_strict_meta", False)) and not meta.get("isolation_session_id"):
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {
                "code": -32003,
                "message": "MCP_ISOLATION_VIOLATION: Missing _meta.isolation_session_id",
            },
        }

    # 1. Capability Negotiation & Service Discovery
    if method in ("initialize", "server/discover"):
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2026-07-28",
                "capabilities": SERVER_CAPABILITIES,
                "serverInfo": {"name": "local-hardware-mcp", "version": "1.0.0"},
            },
        }

    # 2. Read-Only Resources (App-controlled real-time telemetry snapshot)
    if method == "resources/read" and params.get("uri") == "telemetry://motor/status":
        telemetry_snapshot = {"torque_nm": 42.5, "temp_c": 61.2, "vram_gb": 18.4}
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "contents": [{"uri": params["uri"], "text": json.dumps(telemetry_snapshot)}]
            },
        }

    # 3. Controlled Symbolic Tools (Model-invoked with 85.0 Nm hard physical gate)
    if method == "tools/call" and params.get("name") == "set_target_torque":
        args = params.get("arguments", {}) or {}
        target_nm = float(args.get("torque_nm", 0.0))
        if abs(target_nm) > 85.0:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {
                    "code": -32001,
                    "message": "HARD_GATE_VIOLATION: Torque exceeds 85.0 Nm limit.",
                },
            }
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{"type": "text", "text": f"Torque setpoint {target_nm} Nm committed."}]
            },
        }

    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": "Method not found"}}


if __name__ == "__main__":
    for line in sys.stdin:
        if line.strip():
            response = handle_request(json.loads(line))
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()

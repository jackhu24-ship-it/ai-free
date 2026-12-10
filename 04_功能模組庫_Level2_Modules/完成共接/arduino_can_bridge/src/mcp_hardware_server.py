"""
PHANToM Grid - PG-MOD-44: MCP 2026-07-28 Isolated Hardware Server (stdio)
Exposes Arduino 0-5V ADC & CAN Bus telemetry as strict-typed MCP Resources/Tools.
Pure ASCII Compliant per Section 3.4.24.
"""
import json
import sys
from unified_hal_bridge import ArduinoCanUnifiedBridge

bridge = ArduinoCanUnifiedBridge()
LATEST_STATE = bridge.decode_arduino_adc(adc_ch1=512)  # Default 2.50V (50.0%)

SERVER_CAPABILITIES = {
    "tools": {"listChanged": False},
    "resources": {"subscribe": True, "listChanged": False},
}


def handle_mcp_request(req: dict) -> dict:
    req_id = req.get("id")
    method = req.get("method")
    params = req.get("params", {})

    if method in ("initialize", "server/discover"):
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2026-07-28",
                "capabilities": SERVER_CAPABILITIES,
                "serverInfo": {"name": "phantom-arduino-can-mcp", "version": "1.0.0"},
            },
        }

    if method == "resources/read" and params.get("uri") == "hardware://vehicle/sensor_frame":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "contents": [
                    {
                        "uri": params["uri"],
                        "text": json.dumps(LATEST_STATE.__dict__),
                    }
                ]
            },
        }

    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": "Method not found"}}


if __name__ == "__main__":
    for line in sys.stdin:
        if line.strip():
            out = handle_mcp_request(json.loads(line))
            sys.stdout.write(json.dumps(out) + "\n")
            sys.stdout.flush()

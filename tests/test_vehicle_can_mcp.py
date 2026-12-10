# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Phase B Vehicle MCP CAN Transceiver Test Suite
=============================================================================
Supreme Sovereign: Jack Hu (霸丸哥) | Commander: Xiaomi (小米)
Rule Alignment: Rule 123 (ASIL-D), Rule 125 (§3.4.49)
"""

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from vehicle_mcp_server import VehicleMCPServer


def test_mcp_probe_can_interfaces():
    server = VehicleMCPServer()
    req = {
        "jsonrpc": "2.0",
        "id": "req-can-01",
        "method": "tools/call",
        "params": {"name": "probe_can_hardware_interfaces", "arguments": {}},
    }
    resp = server.handle_jsonrpc(req)
    assert not resp.get("error")
    assert resp["id"] == "req-can-01"
    content = json.loads(resp["result"]["content"][0]["text"])
    assert "total_interfaces" in content
    assert content["total_interfaces"] >= 1
    assert "vcan_hil_sovereign0" in [i["name"] for i in content["interfaces"]]
    assert content["active_selected"] is not None


def test_mcp_dispatch_sovereign_can_frame():
    server = VehicleMCPServer()
    req = {
        "jsonrpc": "2.0",
        "id": "req-can-02",
        "method": "tools/call",
        "params": {
            "name": "dispatch_sovereign_can_frame",
            "arguments": {
                "can_id": 0x1A4,
                "payload_hex": (
                    "434f4e4e5f484d415f3450000000000004000000"
                    "42f10000423400004366cccd42be66663ffc28f641400000"
                ),
                "is_extended": False,
            },
        },
    }
    resp = server.handle_jsonrpc(req)
    assert not resp.get("error")
    content = json.loads(resp["result"]["content"][0]["text"])
    assert content["status"] == "DISPATCH_SUCCESS"
    assert content["can_id"] == "0x1A4"
    assert content["dlc"] == 44
    assert content["elapsed_us"] < 100.0  # Ultra-fast microsecond transit

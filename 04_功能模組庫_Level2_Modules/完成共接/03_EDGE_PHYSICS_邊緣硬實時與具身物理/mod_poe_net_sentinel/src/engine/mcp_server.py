# -*- coding: utf-8 -*-
"""JSON-RPC 2.0 Stdio MCP Bridge for PG-MOD-93-POE-NET-SENTINEL."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict

from src.engine.runner import PoENetSentinelV3Runner


class StdioMCPPoESentinelServer:
    TOOLS = [
        {"name": "poe_budget_audit", "description": "Audit IEEE 802.3af/at/bt 120W budget, 25kOhm PD & <=100m cable"},
        {"name": "port_status_query", "description": "Query VLAN isolation & rate-degradation port telemetry"},
        {"name": "budget_reallocation", "description": "Engage 1.35x hysteresis shedding on low-priority PoE ports"},
        {"name": "usda_export", "description": "Export OpenUSD .usda PoE switch rack topology with 3-Pass ZDR"},
    ]

    def __init__(self, workspace_root: Path) -> None:
        self.runner = PoENetSentinelV3Runner(workspace_root)

    def handle_request(self, req: Dict[str, Any]) -> Dict[str, Any]:
        req_id = req.get("id", 1)
        method = req.get("method", "")
        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": self.TOOLS}}
        if method == "tools/call":
            params = req.get("params", {})
            args = params.get("arguments", {})
            vram = float(args.get("vram_gb", 22.0))
            conf = float(args.get("topology_confidence", 0.99))
            res = self.runner.run_pipeline(
                rel_output_path="out/mcp_poe.usda",
                vram_channels=(vram, vram, vram),
                topology_confidence=conf,
                export_usda=(params.get("name") == "usda_export"),
                write_receipt=False,
            )
            return {"jsonrpc": "2.0", "id": req_id, "result": res}
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": "Method not found"}}


if __name__ == "__main__":
    srv = StdioMCPPoESentinelServer(Path(__file__).resolve().parents[2])
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        sys.stdout.write(json.dumps(srv.handle_request(json.loads(line))) + "\n")
        sys.stdout.flush()

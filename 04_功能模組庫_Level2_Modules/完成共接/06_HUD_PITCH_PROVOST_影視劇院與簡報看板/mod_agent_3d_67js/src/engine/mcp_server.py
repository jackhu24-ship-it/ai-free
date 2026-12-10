# -*- coding: utf-8 -*-
"""Track A2: JSON-RPC 2.0 Stdio MCP Server for 67js Agent 3D Engine."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict

from src.engine.runner import Agent3D67JSV3Runner


class StdioMCP67JSServer:
    TOOLS = [
        {"name": "scene_map", "description": "Return >=100x compressed L0 3D scene topology"},
        {"name": "render_preview", "description": "Render preview with TMR/Hysteresis/8% HITL Guard"},
        {"name": "rollback_snapshot", "description": "Rollback 67js scene to prior clean snapshot"},
        {"name": "export_usda_mp4", "description": "Export OpenUSD .usda and MP4 with 3-Pass ZDR"},
    ]

    def __init__(self, workspace_root: Path) -> None:
        self.runner = Agent3D67JSV3Runner(workspace_root)

    def handle_request(self, req: Dict[str, Any]) -> Dict[str, Any]:
        req_id = req.get("id", 1)
        method = req.get("method", "")
        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": self.TOOLS}}
        if method == "tools/call":
            params = req.get("params", {})
            tool = str(params.get("name", "render_preview"))
            args = params.get("arguments", {})
            vram = float(args.get("vram_gb", 24.0))
            conf = float(args.get("visual_confidence", 0.98))
            res = self.runner.run_pipeline(
                tool_name=tool,
                rel_output_path="out/mcp_scene.usda",
                vram_channels=(vram, vram, vram),
                visual_confidence=conf,
                write_receipt=False,
            )
            return {"jsonrpc": "2.0", "id": req_id, "result": res}
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": "Method not found"}}


if __name__ == "__main__":
    srv = StdioMCP67JSServer(Path(__file__).resolve().parents[2])
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        out = srv.handle_request(json.loads(line))
        sys.stdout.write(json.dumps(out) + "\n")
        sys.stdout.flush()

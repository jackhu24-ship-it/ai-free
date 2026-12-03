# -*- coding: utf-8 -*-
"""PHANToM Grid V5-SS Runner & Stdio MCP Bridge."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.kernels.ax_core_kernel_ss import AgentDesktopAXKernelSS, WindowTaskRequestSS


class AgentDesktopAXRunnerSS:
    def __init__(self, work_dir: Path | None = None) -> None:
        base = work_dir or ROOT
        self.kernel = AgentDesktopAXKernelSS(
            receipt_dir=base / "assets" / "audit_receipts",
            state_db_path=base / "assets" / "audit_receipts" / "state_bus.db",
            macro_store_path=base / "assets" / "audit_receipts" / "ax_macro_store.json",
        )

    def run_batch(self, tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        reqs = [WindowTaskRequestSS(**t) for t in tasks]
        results = self.kernel.execute_parallel(reqs)
        return {
            "module_id": "MOD_AGENT_DESKTOP_AX_CORE_V5_SS",
            "completed": len(results),
            "results": [r.__dict__ for r in results],
        }

    def serve_stdio_mcp(self) -> None:
        """JSON-RPC 2.0 Stdio MCP Server (stdout=RPC only, stderr=diagnostics)."""
        for line in sys.stdin:
            raw = line.strip()
            if not raw:
                continue
            req = json.loads(raw)
            req_id = req.get("id")
            method = req.get("method", "")
            if method == "initialize":
                resp = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "serverInfo": {"name": "mod_agent_desktop_ax_core_v5_ss", "version": "5.0.0-SS"},
                        "capabilities": {"tools": {}},
                    },
                }
            elif method == "tools/list":
                resp = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "tools": [
                            {
                                "name": "ax_desktop_execute",
                                "description": "Screenshot-free SS-Tier accessibility tree desktop automation with 3-Pass ZDR",
                                "inputSchema": {"type": "object", "properties": {"tasks": {"type": "array"}}},
                            }
                        ]
                    },
                }
            elif method == "tools/call":
                args = req.get("params", {}).get("arguments", {})
                out = self.run_batch(args.get("tasks", []))
                resp = {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(out)}]}}
            else:
                resp = {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": "Method not found"}}
            sys.stdout.write(json.dumps(resp, ensure_ascii=True) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    runner = AgentDesktopAXRunnerSS()
    if "--mcp" in sys.argv:
        runner.serve_stdio_mcp()

"""
PHANToM GRID :: Anna Sovereign Multi-Agent Reasoning Node
Main runtime orchestrator for Anna Platform and DoraHacks AI App Builder.
"""
import time
import os
import sys
from typing import Dict, Any

# Ensure local imports work cleanly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from anna_protocol_adapter import AnnaProtocolAdapter, AnnaTaskRequest, AnnaTaskResponse
from fastmcp_bridge import FastMCPToolBridge

class AnnaSovereignNode:
    def __init__(self):
        self.bridge = FastMCPToolBridge()
        self.node_id = "PHANTOM_GRID_ANNA_NODE_01"
        self.state = "STANDBY"

    def handle_rpc(self, raw_payload: Dict[str, Any]) -> Dict[str, Any]:
        """Entrypoint for Anna Platform RPC or CLI dispatch."""
        t0 = time.perf_counter()
        self.state = "PROCESSING"
        
        try:
            req = AnnaProtocolAdapter.parse_payload(raw_payload)
            action = req.action
            params = req.parameters
            
            # Execute tool through FastMCP bridge
            tool_res = self.bridge.execute_tool(action, params)
            
            t1 = time.perf_counter()
            elapsed_ms = (t1 - t0) * 1000.0
            
            resp = AnnaProtocolAdapter.create_response(
                request=req,
                output={
                    "node_id": self.node_id,
                    "action_executed": action,
                    "tool_output": tool_res,
                    "state": "OPERATIONAL"
                },
                elapsed_ms=elapsed_ms
            )
            self.state = "STANDBY"
            return resp.model_dump()
        except Exception as e:
            self.state = "FAULT_RECOVERED"
            t1 = time.perf_counter()
            elapsed_ms = (t1 - t0) * 1000.0
            return {
                "task_id": raw_payload.get("task_id", "unknown"),
                "status": "FAILED",
                "error": str(e),
                "execution_time_ms": round(elapsed_ms, 3),
                "residual_memory_mb": 0.00
            }

if __name__ == "__main__":
    node = AnnaSovereignNode()
    sample = {
        "task_id": "ANNA-TASK-001",
        "action": "telemetry_scan",
        "parameters": {}
    }
    out = node.handle_rpc(sample)
    print("Local RPC Output:", out)

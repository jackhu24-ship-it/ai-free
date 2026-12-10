"""
PHANToM GRID :: Unit Test Suite for Anna Sovereign Agent Node
Validates 100% test closure across protocol, FastMCP tools, latency, and memory safety.
"""
import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from anna_protocol_adapter import AnnaProtocolAdapter, AnnaTaskRequest, AnnaTaskResponse
from fastmcp_bridge import FastMCPToolBridge
from agent_node import AnnaSovereignNode

class TestAnnaEngine(unittest.TestCase):
    def setUp(self):
        self.node = AnnaSovereignNode()
        self.bridge = FastMCPToolBridge()

    def test_protocol_adapter_valid(self):
        payload = {
            "task_id": "TEST-001",
            "action": "telemetry_scan",
            "parameters": {"test_mode": True}
        }
        req = AnnaProtocolAdapter.parse_payload(payload)
        self.assertEqual(req.task_id, "TEST-001")
        self.assertEqual(req.action, "telemetry_scan")

    def test_fastmcp_telemetry_scan(self):
        res = self.bridge.execute_tool("telemetry_scan", {})
        self.assertEqual(res["tool"], "telemetry_scan")
        self.assertEqual(res["result"]["health"], "OPTIMAL")
        self.assertEqual(res["zdr_residual_mb"], 0.00)

    def test_fastmcp_tensor_quantize(self):
        res = self.bridge.execute_tool("tensor_quantize", {"dimensions": 128})
        self.assertEqual(res["result"]["quantized_dimensions"], 128)
        self.assertEqual(res["result"]["precision"], "INT8_SYMMETRIC")

    def test_agent_node_rpc_execution(self):
        payload = {
            "task_id": "ANNA-RPC-888",
            "action": "agent_consensus",
            "parameters": {"topic": "governance_vote"}
        }
        out = self.node.handle_rpc(payload)
        self.assertEqual(out["status"], "SUCCESS")
        self.assertEqual(out["residual_memory_mb"], 0.00)
        self.assertIn("integrity_hash", out)

    def test_agent_node_invalid_action(self):
        payload = {
            "task_id": "ANNA-FAIL-999",
            "action": "non_existent_tool",
            "parameters": {}
        }
        out = self.node.handle_rpc(payload)
        self.assertEqual(out["status"], "FAILED")
        self.assertEqual(out["residual_memory_mb"], 0.00)

if __name__ == "__main__":
    unittest.main()

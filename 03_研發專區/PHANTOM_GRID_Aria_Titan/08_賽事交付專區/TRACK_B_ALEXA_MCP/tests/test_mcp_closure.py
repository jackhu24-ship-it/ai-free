# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN :: MCP CLOSURE TESTS
模組: tests/test_mcp_closure.py
所屬單位: 第三辦公室 (落地模組工廠／無限 Token 苦工製造廠)
測試目標:
  1. test_mcp_handshake_and_tool_discovery: 握手與工具清單發現
  2. test_chaos_and_zdr_invocation_loop: 混沌注入與 ZDR 熔斷自癒閉環 (<85ms SLA)
  3. test_malformed_rpc_rejection: 畸形 RPC 與未授權工具攔截
"""

import unittest
import json
import os
import sys

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from modules.mcp.sre_controller import PhantomMCPSREController


class TestMCPClosure(unittest.TestCase):
    def setUp(self):
        self.controller = PhantomMCPSREController()

    def test_mcp_handshake_and_tool_discovery(self):
        """1. 握手與工具清單發現驗證"""
        # Step 1: initialize 握手
        init_req = json.dumps({
            "jsonrpc": "2.0",
            "id": "init-001",
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "Alexa-SRE-Hub", "version": "1.0.0"}
            }
        })
        init_resp = json.loads(self.controller.process_rpc_message(init_req))
        self.assertEqual(init_resp["jsonrpc"], "2.0")
        self.assertEqual(init_resp["id"], "init-001")
        self.assertIn("result", init_resp)
        self.assertEqual(init_resp["result"]["protocolVersion"], "2024-11-05")
        self.assertEqual(init_resp["result"]["serverInfo"]["name"], "PHANTOM_GRID_SRE_CONTROLLER")
        self.assertTrue(self.controller.session_initialized)

        # Step 2: tools/list 發現
        list_req = json.dumps({
            "jsonrpc": "2.0",
            "id": "list-002",
            "method": "tools/list",
            "params": {}
        })
        list_resp = json.loads(self.controller.process_rpc_message(list_req))
        self.assertEqual(list_resp["jsonrpc"], "2.0")
        self.assertIn("tools", list_resp["result"])
        tool_names = [t["name"] for t in list_resp["result"]["tools"]]
        self.assertIn("get_grid_telemetry", tool_names)
        self.assertIn("inject_chaos", tool_names)
        self.assertIn("trigger_zdr_meltdown", tool_names)

    def test_chaos_and_zdr_invocation_loop(self):
        """2. 混沌注入與 ZDR 熔斷自癒閉環驗證"""
        # Step 1: 查詢當前遙測狀態
        tel_req = json.dumps({
            "jsonrpc": "2.0",
            "id": "call-001",
            "method": "tools/call",
            "params": {
                "name": "get_grid_telemetry",
                "arguments": {"detailed": True}
            }
        })
        tel_resp = json.loads(self.controller.process_rpc_message(tel_req))
        self.assertIn("result", tel_resp)
        tel_content = json.loads(tel_resp["result"]["content"][0]["text"])
        self.assertEqual(tel_content["total_nodes"], 128)
        self.assertEqual(tel_content["active_nodes"], 128)

        # Step 2: 注入混沌衝擊 (NODE_DROPOUT 30%)
        chaos_req = json.dumps({
            "jsonrpc": "2.0",
            "id": "call-002",
            "method": "tools/call",
            "params": {
                "name": "inject_chaos",
                "arguments": {
                    "chaos_type": "NODE_DROPOUT",
                    "intensity": 0.3
                }
            }
        })
        chaos_resp = json.loads(self.controller.process_rpc_message(chaos_req))
        chaos_content = json.loads(chaos_resp["result"]["content"][0]["text"])
        self.assertEqual(chaos_content["fsm_state"], "DRIFT_CONTAINMENT")
        self.assertLess(chaos_content["impact"]["active_nodes"], 128)

        # Step 3: 觸發 ZDR 物理銷毀與自癒熔斷
        zdr_req = json.dumps({
            "jsonrpc": "2.0",
            "id": "call-003",
            "method": "tools/call",
            "params": {
                "name": "trigger_zdr_meltdown",
                "arguments": {
                    "auth_token": "SRE_ADMIN_TOKEN_SECRET",
                    "buffer_size_kb": 256
                }
            }
        })
        zdr_resp = json.loads(self.controller.process_rpc_message(zdr_req))
        zdr_content = json.loads(zdr_resp["result"]["content"][0]["text"])
        self.assertEqual(zdr_content["status"], "MELTDOWN_PURGED_AND_HEALED")
        self.assertTrue(zdr_content["sla_compliant"], f"銷毀超標: {zdr_content['purge_latency_ms']} ms")
        self.assertLess(zdr_content["purge_latency_ms"], 85.0)
        self.assertEqual(zdr_content["zero_residual_rate"], 0.0)
        self.assertEqual(zdr_content["self_healing_state"], "FALLBACK_RECONFIGURED")
        self.assertEqual(zdr_content["active_nodes_restored"], 128)

    def test_malformed_rpc_rejection(self):
        """3. 畸形 RPC 攔截防護驗證"""
        # Case A: 語法錯誤 JSON
        res_a = json.loads(self.controller.process_rpc_message("MALFORMED_{JSON"))
        self.assertEqual(res_a["error"]["code"], -32700)

        # Case B: 缺失 jsonrpc 標記
        res_b = json.loads(self.controller.process_rpc_message(json.dumps({"id": 1, "method": "ping"})))
        self.assertEqual(res_b["error"]["code"], -32600)

        # Case C: 未知方法
        res_c = json.loads(self.controller.process_rpc_message(json.dumps({
            "jsonrpc": "2.0", "id": 2, "method": "unknown_action", "params": {}
        })))
        self.assertEqual(res_c["error"]["code"], -32601)

        # Case D: 未註冊 / 非白名單工具調用
        res_d = json.loads(self.controller.process_rpc_message(json.dumps({
            "jsonrpc": "2.0", "id": 3, "method": "tools/call",
            "params": {"name": "malicious_exploit", "arguments": {}}
        })))
        self.assertEqual(res_d["error"]["code"], -32601)

        # Case E: 缺失工具名稱
        res_e = json.loads(self.controller.process_rpc_message(json.dumps({
            "jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {}
        })))
        self.assertEqual(res_e["error"]["code"], -32602)


if __name__ == "__main__":
    unittest.main()

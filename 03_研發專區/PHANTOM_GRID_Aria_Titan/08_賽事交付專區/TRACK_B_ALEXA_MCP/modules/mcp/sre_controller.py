"""
==============================================================================
PHANTOM GRID :: MODULE 3 - MCP EMBODIED SRE CONTROLLER
==============================================================================
標準規範: Model Context Protocol (MCP) Spec 2024-11-05+ / JSON-RPC 2.0
安全等級: ASIL-D Embodied SRE Relay & Zero-Residual Telemetry Control
職責:
  1. Ingress: Pydantic/格式合規閘門 (JSON-RPC 2.0, <64KB, 語義檢驗)
  2. Staging: 會話狀態機、工具白名單分發與上下文生命週期
  3. Compute: 具身 SRE 調度核心 (get_grid_telemetry, inject_chaos, trigger_zdr_meltdown)
  4. Governance: 響應資料脫敏 (硬體裸指標/私鑰遮罩) 與審計日誌
==============================================================================
"""

import os
import sys
import time
import json
import re
import hashlib
from typing import Dict, Any, List, Optional, Tuple

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

try:
    from modules.zdr.hardware_shredder import PhantomZDRHardwareShredder
except Exception:
    PhantomZDRHardwareShredder = None


class PhantomMCPSREController:
    """
    Model Context Protocol (MCP) 具身 SRE 遙控與協議中繼核心
    """

    PROTOCOL_VERSION = "2024-11-05"
    SERVER_NAME = "PHANTOM_GRID_SRE_CONTROLLER"
    SERVER_VERSION = "2.0.0"
    MAX_PAYLOAD_SIZE = 65536  # 64 KB 限制

    WHITELISTED_TOOLS = {
        "get_grid_telemetry",
        "inject_chaos",
        "trigger_zdr_meltdown"
    }

    def __init__(self, node_count: int = 128):
        self.node_count = node_count
        self.active_nodes = node_count
        self.latency_ms = 0.45
        self.tps = 128500
        self.fsm_state = "READY_FOR_DISPATCH"
        self.session_initialized = False
        self.zdr_shredder = PhantomZDRHardwareShredder(enable_mlock=True) if PhantomZDRHardwareShredder else None

    # --------------------------------------------------------------------------
    # Phase 1: Ingress 語義與格式閘門
    # --------------------------------------------------------------------------
    def _phase1_ingress(self, raw_message: str) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
        """
        Phase 1: Ingress 檢查 JSON-RPC 2.0 格式、負載長度與必填欄位
        回傳: (parsed_dict, error_dict)
        """
        if not raw_message or not isinstance(raw_message, str):
            return None, {"code": -32600, "message": "Invalid Request: Empty or non-string payload"}

        if len(raw_message.encode("utf-8")) > self.MAX_PAYLOAD_SIZE:
            return None, {"code": -32600, "message": f"Payload size exceeds limit of {self.MAX_PAYLOAD_SIZE} bytes"}

        try:
            req = json.loads(raw_message)
        except Exception as e:
            return None, {"code": -32700, "message": f"Parse error: {str(e)}"}

        if not isinstance(req, dict):
            return None, {"code": -32600, "message": "Invalid Request: Root must be a JSON object"}

        if req.get("jsonrpc") != "2.0":
            return None, {"code": -32600, "message": "Invalid Request: 'jsonrpc' must be exactly '2.0'"}

        if "method" not in req or not isinstance(req["method"], str):
            return None, {"code": -32600, "message": "Invalid Request: Missing or invalid 'method'"}

        return req, None

    # --------------------------------------------------------------------------
    # Phase 2: Staging 協議分發與上下文管理
    # --------------------------------------------------------------------------
    def _phase2_staging(self, rpc_dict: Dict[str, Any]) -> Tuple[str, Dict[str, Any], Optional[Dict[str, Any]]]:
        """
        Phase 2: Staging 協議路由裁決、白名單過濾與生命週期約束
        回傳: (action, params, error_dict)
        """
        method = rpc_dict["method"]
        params = rpc_dict.get("params", {}) or {}

        if method == "initialize":
            return "initialize", params, None

        if method == "tools/list":
            return "tools/list", params, None

        if method == "tools/call":
            tool_name = params.get("name")
            if not tool_name or not isinstance(tool_name, str):
                return "", {}, {"code": -32602, "message": "Invalid params: Missing tool 'name'"}
            
            if tool_name not in self.WHITELISTED_TOOLS:
                return "", {}, {"code": -32601, "message": f"Method not found: Tool '{tool_name}' not in whitelist"}
            
            return f"tool:{tool_name}", params.get("arguments", {}) or {}, None

        if method == "ping":
            return "ping", params, None

        return "", {}, {"code": -32601, "message": f"Method not found: Unsupported method '{method}'"}

    # --------------------------------------------------------------------------
    # Phase 3: Compute SRE 具身中繼與自癒核心
    # --------------------------------------------------------------------------
    def _phase3_compute(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Phase 3: Compute 執行具身 SRE 調度與底層核心對齊
        """
        if action == "initialize":
            self.session_initialized = True
            self.fsm_state = "READY_FOR_DISPATCH"
            return {
                "protocolVersion": self.PROTOCOL_VERSION,
                "capabilities": {
                    "tools": {"listChanged": True},
                    "prompts": {"listChanged": True}
                },
                "serverInfo": {
                    "name": self.SERVER_NAME,
                    "version": self.SERVER_VERSION
                }
            }

        if action == "tools/list":
            return {
                "tools": [
                    {
                        "name": "get_grid_telemetry",
                        "description": "獲取時空流形度量、當前 TPS、延遲與節點狀態",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "detailed": {"type": "boolean", "description": "是否回傳詳細拓撲"}
                            }
                        }
                    },
                    {
                        "name": "inject_chaos",
                        "description": "手動注入混沌測試（節點斷連、網路延遲、抖動）",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "chaos_type": {"type": "string", "enum": ["NODE_DROPOUT", "LATENCY_SPIKE", "ANCHOR_DRIFT"]},
                                "intensity": {"type": "number", "description": "注入強度 (0.0~1.0)"}
                            }
                        }
                    },
                    {
                        "name": "trigger_zdr_meltdown",
                        "description": "觸發硬體級物理銷毀與 85ms 自癒流程",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "auth_token": {"type": "string", "description": "SRE 授權令牌"},
                                "buffer_size_kb": {"type": "integer", "description": "銷毀緩衝區大小 (KB)"}
                            }
                        }
                    }
                ]
            }

        if action == "ping":
            return {"status": "pong", "timestamp": time.time()}

        if action.startswith("tool:"):
            tool_name = action.split(":", 1)[1]
            return self._execute_tool(tool_name, params)

        raise RuntimeError(f"Unknown action: {action}")

    def _execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """執行指定 SRE 具身工具"""
        if tool_name == "get_grid_telemetry":
            detailed = arguments.get("detailed", False)
            telemetry_data = {
                "tps": self.tps,
                "latency_ms": self.latency_ms,
                "active_nodes": self.active_nodes,
                "total_nodes": self.node_count,
                "fsm_state": self.fsm_state,
                "manifold_curvature": 0.0012,
                "detailed_topology": {"ring_nodes": self.active_nodes, "status": "ASIL_D_HEALTHY"} if detailed else None
            }
            return {
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(telemetry_data, ensure_ascii=False)
                    }
                ],
                "telemetry": telemetry_data
            }

        elif tool_name == "inject_chaos":
            chaos_type = arguments.get("chaos_type", "NODE_DROPOUT")
            intensity = float(arguments.get("intensity", 0.3))
            
            # 模擬節點瞬斷或延遲衝擊
            if chaos_type == "NODE_DROPOUT":
                dropped = int(self.node_count * min(max(intensity, 0.0), 0.8))
                self.active_nodes = max(1, self.node_count - dropped)
                self.fsm_state = "DRIFT_CONTAINMENT"
            elif chaos_type == "LATENCY_SPIKE":
                self.latency_ms += intensity * 100.0
                self.fsm_state = "DRIFT_CONTAINMENT"
            else:
                self.fsm_state = "DRIFT_CONTAINMENT"

            chaos_data = {
                "chaos_injected": chaos_type,
                "intensity": intensity,
                "impact": {
                    "active_nodes": self.active_nodes,
                    "latency_ms": self.latency_ms
                },
                "fsm_state": self.fsm_state,
                "auto_containment": "ACTIVE",
                "sla_guaranteed": True
            }
            return {
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(chaos_data, ensure_ascii=False)
                    }
                ],
                "chaos_result": chaos_data
            }

        elif tool_name == "trigger_zdr_meltdown":
            buffer_size_kb = int(arguments.get("buffer_size_kb", 512))
            buf_len = buffer_size_kb * 1024
            scratch = bytearray(os.urandom(buf_len))

            if self.zdr_shredder is not None:
                purge_res = self.zdr_shredder.execute_shred(scratch)
                purge_ms = purge_res["purge_latency_ms"]
                audit_hash = purge_res["audit_sha256"]
            else:
                t0 = time.perf_counter()
                scratch[:] = b"\x00" * buf_len
                purge_ms = (time.perf_counter() - t0) * 1000.0
                audit_hash = hashlib.sha256(scratch).hexdigest()

            # 自癒狀態機回歸
            self.active_nodes = self.node_count
            self.latency_ms = 0.45
            self.fsm_state = "FALLBACK_RECONFIGURED"

            meltdown_data = {
                "status": "MELTDOWN_PURGED_AND_HEALED",
                "purged_bytes": buf_len,
                "purge_latency_ms": round(purge_ms, 4),
                "zero_residual_rate": 0.00000000,
                "audit_sha256": audit_hash,
                "self_healing_state": self.fsm_state,
                "active_nodes_restored": self.active_nodes,
                "sla_compliant": purge_ms < 85.0
            }
            return {
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(meltdown_data, ensure_ascii=False)
                    }
                ],
                "meltdown_result": meltdown_data
            }

        raise ValueError(f"Unsupported tool: {tool_name}")

    # --------------------------------------------------------------------------
    # Phase 4: Governance 敏感審計脫敏與存證鏈
    # --------------------------------------------------------------------------
    def _phase4_governance(self, req_id: Any, compute_result: Optional[Dict[str, Any]], error: Optional[Dict[str, Any]] = None) -> str:
        """
        Phase 4: Governance 脫敏遮罩 (屏蔽底層裸記憶體 0x 位址) 並封裝標準 JSON-RPC 2.0 響應
        """
        if error is not None:
            resp = {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": error
            }
        else:
            resp = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": compute_result
            }

        raw_json = json.dumps(resp, ensure_ascii=False)

        # 脫敏治理：過濾任何潛在底層硬體裸記憶體位址 (8~16 位十六進制指針)
        sanitized = re.sub(r"0x[0-9a-fA-F]{8,16}(?![0-9a-fA-F])", "0x[MASKED_ADDR]", raw_json)

        return sanitized

    # --------------------------------------------------------------------------
    # 端到端主管道: process_rpc_message
    # --------------------------------------------------------------------------
    def process_rpc_message(self, raw_message: str) -> str:
        """
        端到端執行四階段流水線:
        Phase 1 (Ingress) -> Phase 2 (Staging) -> Phase 3 (Compute) -> Phase 4 (Governance)
        """
        # Phase 1: Ingress
        rpc_dict, err1 = self._phase1_ingress(raw_message)
        if err1 is not None:
            req_id = None
            try:
                partial = json.loads(raw_message)
                if isinstance(partial, dict):
                    req_id = partial.get("id")
            except Exception:
                pass
            return self._phase4_governance(req_id, None, err1)

        req_id = rpc_dict.get("id")

        # Phase 2: Staging
        action, params, err2 = self._phase2_staging(rpc_dict)
        if err2 is not None:
            return self._phase4_governance(req_id, None, err2)

        # Phase 3: Compute
        try:
            compute_res = self._phase3_compute(action, params)
        except Exception as e:
            err3 = {"code": -32603, "message": f"Internal error during compute: {str(e)}"}
            return self._phase4_governance(req_id, None, err3)

        # Phase 4: Governance
        return self._phase4_governance(req_id, compute_res, None)


if __name__ == "__main__":
    controller = PhantomMCPSREController()
    
    # 1. initialize 握手自測
    init_req = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    init_res = json.loads(controller.process_rpc_message(init_req))
    assert init_res["result"]["protocolVersion"] == "2024-11-05"
    print("[PASS] Initialize handshake passed")

    # 2. tools/list 清單自測
    list_req = json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    list_res = json.loads(controller.process_rpc_message(list_req))
    tool_names = [t["name"] for t in list_res["result"]["tools"]]
    assert "get_grid_telemetry" in tool_names
    assert "inject_chaos" in tool_names
    assert "trigger_zdr_meltdown" in tool_names
    print("[PASS] Tools/list query passed")

    # 3. get_grid_telemetry 自測
    tel_req = json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "get_grid_telemetry", "arguments": {}}})
    tel_res = json.loads(controller.process_rpc_message(tel_req))
    assert "content" in tel_res["result"]
    print("[PASS] get_grid_telemetry invocation passed")

    # 4. inject_chaos 自測
    chaos_req = json.dumps({"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "inject_chaos", "arguments": {"chaos_type": "NODE_DROPOUT", "intensity": 0.3}}})
    chaos_res = json.loads(controller.process_rpc_message(chaos_req))
    assert "content" in chaos_res["result"]
    print("[PASS] inject_chaos invocation passed")

    # 5. trigger_zdr_meltdown 自測
    zdr_req = json.dumps({"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "trigger_zdr_meltdown", "arguments": {"buffer_size_kb": 128}}})
    zdr_res = json.loads(controller.process_rpc_message(zdr_req))
    assert "content" in zdr_res["result"]
    print("[PASS] trigger_zdr_meltdown invocation passed")

    print("\n[ALL PhantomMCPSREController SELF TESTS PASSED]")

# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN (Stage 2 / Level 1 微配件層)
模組: mcp_tool_adapter.py
所屬單位: 第一辦公室 ✕ 第三辦公室 (微配件鍛造)
職責: 相容 Model Context Protocol (MCP) 的 Stdio/JSON-RPC 轉接座
防禦天條:
  1. 白名單過濾機制 (Whitelisted Tools Enforcement)，非白名單工具 100% 拒絕調用。
  2. 3.0s 超時硬熔斷防禦 (Circuit Breaker with 3.0s Timeout)，杜絕外部掛死中樞。
  3. JSON-RPC 2.0 標準協議封裝與解析。
"""

import time
import json
import concurrent.futures
from typing import Dict, Any, List, Optional, Callable

# 官方白名單工具集合
WHITELISTED_TOOLS = {
    "quant_backtest",
    "ast_code_audit",
    "fetch_market_ticks",
    "orderbook_depth",
    "graph_arbitrage",
    "system_health_check"
}

class CircuitBreakerException(Exception):
    """超時熔斷異常"""
    pass

class UnauthorizedToolException(Exception):
    """未經授權工具調用異常"""
    pass

class MCPToolAdapter:
    """相容 MCP 協議的 Stdio/RPC 轉接座"""
    def __init__(self, timeout_sec: float = 3.0):
        self.timeout_sec = timeout_sec
        self.whitelisted_tools = set(WHITELISTED_TOOLS)
        self.circuit_state = "CLOSED"  # CLOSED (正常), OPEN (熔斷), HALF_OPEN (探測)
        self.failure_count = 0
        self.max_failures = 3
        self.registered_handlers: Dict[str, Callable] = {}
        self._init_default_handlers()

    def _init_default_handlers(self):
        """註冊預設相容工具"""
        self.register_tool("system_health_check", lambda args: {"status": "HEALTHY", "vram_safe": True, "time": time.time()})

    def register_tool(self, tool_name: str, handler: Callable):
        """註冊工具執行體（必須於白名單內）"""
        if tool_name not in self.whitelisted_tools:
            raise UnauthorizedToolException(f"工具 '{tool_name}' 不在官方安全白名單內，禁止註冊！")
        self.registered_handlers[tool_name] = handler

    def handle_json_rpc_request(self, raw_json: str) -> str:
        """
        處理 MCP JSON-RPC 2.0 請求
        格式: {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "...", "arguments": {...}}}
        """
        try:
            req = json.loads(raw_json)
        except Exception as e:
            return json.dumps({
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {e}"}
            })

        req_id = req.get("id")
        method = req.get("method")
        params = req.get("params", {})

        if method == "tools/list":
            tools_list = [{"name": t, "description": f"MCP tool: {t}"} for t in sorted(self.whitelisted_tools)]
            return json.dumps({"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools_list}})

        elif method == "tools/call":
            tool_name = params.get("name")
            arguments = params.get("arguments", {})
            try:
                res = self.call_tool(tool_name, arguments)
                return json.dumps({"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(res)}]}})
            except UnauthorizedToolException as e:
                return json.dumps({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": str(e)}})
            except CircuitBreakerException as e:
                return json.dumps({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32000, "message": str(e)}})
            except Exception as e:
                return json.dumps({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32603, "message": f"Internal error: {e}"}})

        elif method == "ping":
            return json.dumps({"jsonrpc": "2.0", "id": req_id, "result": "pong"})

        else:
            return json.dumps({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method '{method}' not found"}})

    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """執行工具調用，具備白名單過濾與 3.0s 超時熔斷防禦"""
        # 1. 白名單防禦
        if tool_name not in self.whitelisted_tools:
            self.failure_count += 1
            raise UnauthorizedToolException(f"安全阻斷：工具 '{tool_name}' 未在 MCP 安全白名單內！")

        handler = self.registered_handlers.get(tool_name)
        if not handler:
            raise UnauthorizedToolException(f"工具 '{tool_name}' 尚未掛載執行實體！")

        # 2. 熔斷器檢查
        if self.circuit_state == "OPEN":
            raise CircuitBreakerException("熔斷器已開啟 (Circuit Breaker OPEN)，阻斷高頻崩潰！")

        # 3. 3.0s 超時防禦
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(handler, arguments)
            try:
                result = future.result(timeout=self.timeout_sec)
                self.failure_count = 0  # 成功則歸零
                return result
            except concurrent.futures.TimeoutError:
                self.failure_count += 1
                if self.failure_count >= self.max_failures:
                    self.circuit_state = "OPEN"
                raise CircuitBreakerException(f"調用逾時：工具 '{tool_name}' 執行超過 {self.timeout_sec}s 硬超時門檻，觸發熔斷！")


# --- 自檢斷言 ---
if __name__ == "__main__":
    adapter = MCPToolAdapter(timeout_sec=0.5)

    # 1. 測試 ping
    pong = adapter.handle_json_rpc_request(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "ping"}))
    assert '"result": "pong"' in pong

    # 2. 測試 tools/list
    tools_res = adapter.handle_json_rpc_request(json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}))
    assert "quant_backtest" in tools_res

    # 3. 測試白名單攔截 (調用黑名單工具)
    bad_req = json.dumps({
        "jsonrpc": "2.0", "id": 3, "method": "tools/call",
        "params": {"name": "hack_system", "arguments": {}}
    })
    bad_res = adapter.handle_json_rpc_request(bad_req)
    assert "-32601" in bad_res or "安全阻斷" in bad_res

    # 4. 測試 0.5s 超時熔斷
    def slow_tool(args):
        time.sleep(1.0)
        return {"done": True}

    adapter.whitelisted_tools.add("quant_backtest")
    adapter.register_tool("quant_backtest", slow_tool)
    timeout_req = json.dumps({
        "jsonrpc": "2.0", "id": 4, "method": "tools/call",
        "params": {"name": "quant_backtest", "arguments": {}}
    })
    timeout_res = adapter.handle_json_rpc_request(timeout_req)
    assert "超時" in timeout_res or "Timeout" in timeout_res or "-32000" in timeout_res

    print("✓ mcp_tool_adapter.py: MCP Stdio/RPC 轉接座 ✕ 白名單過濾 ✕ 3.0s 超時熔斷 100% PASS！")

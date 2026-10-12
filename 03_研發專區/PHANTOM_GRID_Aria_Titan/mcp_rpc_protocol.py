# -*- coding: utf-8 -*-
"""
PHANToM GRID :: ARIA-TITAN
Level 0 Element: Lightweight JSON-RPC 2.0 Protocol & Frame Codec
File: 02_基底元素庫_Level0_Elements/mcp_rpc_protocol.py
規範：64KB 防溢出邊界、微秒級解析、零異常中斷防禦、Gate-Before-Ship SOP
"""

import json
from typing import Dict, Any, Tuple, Optional

MAX_PAYLOAD_BYTES = 64 * 1024


class MCPRPCError(Exception):
    def __init__(self, code: int, message: str, data: Optional[Any] = None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.data = data

    def to_dict(self) -> Dict[str, Any]:
        err = {"code": self.code, "message": self.message}
        if self.data is not None:
            err["data"] = self.data
        return err


def decode_json_rpc(raw_bytes: bytes) -> Tuple[Optional[str], Optional[str], Dict[str, Any]]:
    if len(raw_bytes) > MAX_PAYLOAD_BYTES:
        raise MCPRPCError(-32600, f"Payload exceeded 64KB ceiling: {len(raw_bytes)} bytes")

    try:
        raw_text = raw_bytes.decode("utf-8")
        payload = json.loads(raw_text)
    except UnicodeDecodeError as e:
        raise MCPRPCError(-32700, f"Parse error: Non-UTF8 payload ({str(e)})")
    except json.JSONDecodeError as e:
        raise MCPRPCError(-32700, f"Parse error: Malformed JSON ({str(e)})")

    if not isinstance(payload, dict):
        raise MCPRPCError(-32600, "Invalid Request: Payload must be a JSON object")

    if payload.get("jsonrpc") != "2.0":
        raise MCPRPCError(-32600, "Invalid Request: Field 'jsonrpc' must be '2.0'")

    method = payload.get("method")
    if not isinstance(method, str) or not method:
        raise MCPRPCError(-32600, "Invalid Request: Missing or invalid 'method'")

    req_id = payload.get("id")
    params = payload.get("params", {})
    if not isinstance(params, dict):
        raise MCPRPCError(-32602, "Invalid params: Parameters must be a dictionary/object")

    return (str(req_id) if req_id is not None else None, method, params)


def encode_json_rpc_response(req_id: Optional[str], result: Any) -> bytes:
    body = {
        "jsonrpc": "2.0",
        "id": req_id,
        "result": result
    }
    return json.dumps(body, ensure_ascii=False).encode("utf-8")


def encode_json_rpc_error(req_id: Optional[str], error: MCPRPCError) -> bytes:
    body = {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": error.to_dict()
    }
    return json.dumps(body, ensure_ascii=False).encode("utf-8")


if __name__ == "__main__":
    print("=" * 70)
    print("⚡ PHANToM Grid :: Level 0 原語 mcp_rpc_protocol.py 獨立單元自檢")
    print("=" * 70)

    # 1. 正常請求往返
    req = b'{"jsonrpc":"2.0","id":"101","method":"tools/call","params":{"name":"test"}}'
    req_id, method, params = decode_json_rpc(req)
    assert req_id == "101" and method == "tools/call" and params["name"] == "test"
    resp = encode_json_rpc_response(req_id, {"status": "OK"})
    assert b'"result": {"status": "OK"}' in resp
    print("[CHECK 1] 正常請求解碼與回執打包: 100% PASS")

    # 2. 64KB 溢位攔截
    oversized = b'{"jsonrpc":"2.0","id":"2","method":"test","params":{"pad":"' + (b'A' * (65 * 1024)) + b'"}}'
    try:
        decode_json_rpc(oversized)
        assert False, "未能攔截 >64KB 溢位"
    except MCPRPCError as err:
        assert err.code == -32600
    print("[CHECK 2] 64KB 邊界硬熔斷防禦: 100% PASS")

    # 3. 畸形 JSON 攔截
    malformed = b'{"jsonrpc":"2.0", unclosed_json'
    try:
        decode_json_rpc(malformed)
        assert False, "未能攔截語法錯誤"
    except MCPRPCError as err:
        assert err.code == -32700
    print("[CHECK 3] 畸形 JSON 與 Parse Error 防禦: 100% PASS")

    # 4. 版本欺騙攔截
    fake_ver = b'{"jsonrpc":"1.0","id":"3","method":"test","params":{}}'
    try:
        decode_json_rpc(fake_ver)
        assert False, "未能攔截非法協議版本"
    except MCPRPCError as err:
        assert err.code == -32600
    print("[CHECK 4] 協議版本合規防禦 (jsonrpc==2.0): 100% PASS")

    # 5. Method 缺失攔截
    no_method = b'{"jsonrpc":"2.0","id":"4","params":{}}'
    try:
        decode_json_rpc(no_method)
        assert False, "未能攔截缺失 method"
    except MCPRPCError as err:
        assert err.code == -32600
    print("[CHECK 5] Method 缺失硬門禁: 100% PASS")

    print("=" * 70)
    print("🏆 [ 02_基底元素庫 mcp_rpc_protocol.py 五大防禦自檢 100% ALL PASS ]")
    print("=" * 70)

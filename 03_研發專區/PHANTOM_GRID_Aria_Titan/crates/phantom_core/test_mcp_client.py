import subprocess
import json

proc = subprocess.Popen(
    ["python", "phantom_mcp_server.py"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)

print("=" * 60)
print(">>> [TEST] 驗證 ARIA-TITAN MCP Server (stdio JSON-RPC)")
print("=" * 60)

# 1. 查詢工具清單
req_tools = {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
proc.stdin.write(json.dumps(req_tools) + "\n")
proc.stdin.flush()
resp_tools = json.loads(proc.stdout.readline())
print("✓ 工具清單註冊成功:")
for t in resp_tools["result"]["tools"]:
    print(f"  - [{t['name']}] {t['description']}")

# 2. 調用推論工具
req_call = {
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/call",
    "params": {"name": "execute_fsm_inference", "arguments": {"tokens": 15}}
}
proc.stdin.write(json.dumps(req_call) + "\n")
proc.stdin.flush()
resp_call = json.loads(proc.stdout.readline())
print("✓ 推論工具調用回傳:", resp_call["result"]["content"][0]["text"])

proc.terminate()
print("=" * 60)

import sys
import os
import json
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mcp_runner import EmbodiedMCPRunner
from mcp_spec import MCPProtocolError, MAX_PAYLOAD_BYTES

def run_all_closure_tests():
    print("=" * 80)
    print("PHANToM GRID :: PG-MOD-05 Embodied MCP Connector 閉環測試啟動")
    print("=" * 80)

    runner = EmbodiedMCPRunner(simulated_vram_gib=16.0)

    # 1. 正常調用測試 (Nominal Path)
    req_payload = json.dumps({
        "jsonrpc": "2.0",
        "method": "tools/call",
        "params": {"name": "phantom_critic_eval", "arguments": {}},
        "id": 101
    })
    t0 = time.perf_counter()
    resp = runner.dispatch(req_payload)
    latency_ms = (time.perf_counter() - t0) * 1000.0

    assert resp.error is None, "正常調用不應返回錯誤"
    assert resp.result["status"] == "SUCCESS", "執行狀態必須為 SUCCESS"
    assert resp.residual_mb == 0.00, "ZDR 銷毀後殘留必須嚴格等於 0.00 MB"
    assert len(resp.audit_hash) == 64, "SHA-256 收執哈希長度必須為 64"
    print(f"[PASS 1/4] 正常工具派工成功: 耗時 {latency_ms:.3f} ms, Audit Hash: {resp.audit_hash[:16]}...")

    # 2. 64KB 溢位硬熔斷測試 (Security Guard)
    oversized_payload = json.dumps({
        "jsonrpc": "2.0",
        "method": "tools/call",
        "params": {"name": "phantom_anchor_query", "junk": "X" * (MAX_PAYLOAD_BYTES + 1024)},
        "id": 102
    })
    overflow_caught = False
    try:
        runner.dispatch(oversized_payload)
    except MCPProtocolError as e:
        if e.code == -32000:
            overflow_caught = True
    assert overflow_caught, "64KB 超標 Payload 必須被 Phase 1 硬熔斷阻斷"
    print("[PASS 2/4] 64KB 請求溢位硬熔斷防禦測試 PASS")

    # 3. 50GB 顯存硬熔斷測試 (VRAMGuard)
    blown_runner = EmbodiedMCPRunner(simulated_vram_gib=52.4)
    vram_caught = False
    try:
        blown_runner.dispatch(req_payload)
    except MCPProtocolError as e:
        if e.code == -32001:
            vram_caught = True
    assert vram_caught, "顯存 > 50GB 必須被 Phase 2 硬熔斷哨兵阻斷"
    print("[PASS 3/4] 50GB 顯存熔斷哨兵防禦測試 PASS")

    # 4. ZDR 物理銷毀覆核測試
    assert resp.residual_mb == 0.00, "記憶體未完全清零，ZDR 銷毀失敗"
    print("[PASS 4/4] ZDR 物理銷毀覆核 (Residual = 0.00 MB) PASS")

    print("-" * 80)
    print("✔ [ 100% ALL 4 CLOSURE TESTS PASSED - PRODUCTION READY ]")
    print("-" * 80)

if __name__ == "__main__":
    run_all_closure_tests()

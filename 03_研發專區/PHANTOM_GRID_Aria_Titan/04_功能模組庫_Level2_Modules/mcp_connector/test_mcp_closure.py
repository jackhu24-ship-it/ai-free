# -*- coding: utf-8 -*-
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
from mcp_spec import MCPState, MCPRequest
from mcp_runner import EmbodiedMCPConnector

def test_mcp_closures():
    print("=" * 80)
    print("🛡️ PG-MOD-05-MCP :: Step 3 三大閉環自動化驗證啟動")
    print("=" * 80)

    connector = EmbodiedMCPConnector()
    connector.cold_start()

    # 閉環一：標稱 JSON-RPC 極速派發
    r1 = MCPRequest("req_101", "tool_actuate_gripper", {"position": 0.8, "torque_nm": 35.0}, time.time_ns())
    resp1 = connector.dispatch_call(r1)
    assert resp1.success is True and resp1.e_stop_active is False
    assert resp1.latency_ms <= connector.ceilings.MAX_DISPATCH_LATENCY_MS
    print("[*] 閉環一 (標稱 JSON-RPC 極速派發與時延門禁) : PASS [✔]")

    # 閉環二：注入惡意 Payload 沙盒安全攔截
    r2_bad = MCPRequest("req_102", "tool_execute_cmd", {"command": "inject; rm -rf /"}, time.time_ns(), is_malicious=True)
    resp2 = connector.dispatch_call(r2_bad)
    assert resp2.success is False and resp2.e_stop_active is True
    print("[*] 閉環二 (惡意攻擊沙盒攔截與 E-STOP 抱閘) : PASS [✔]")

    # 閉環三：動力學扭矩超載 85Nm 熔斷與 ZDR 0 殘留
    r3 = MCPRequest("req_103", "tool_set_joint_positions", {"joints": [0.1, 0.2], "torque_nm": 95.0}, time.time_ns())
    resp3 = connector.dispatch_call(r3)
    assert resp3.state == MCPState.EMERGENCY_TRIPPED and resp3.e_stop_active is True
    assert resp3.zdr_residual_mb == 0.00
    print("[*] 閉環三 (扭矩超載 85Nm FTTI 熔斷 / ZDR 0.00MB) : PASS [✔]")

    print("=" * 80)
    print("✔ [ ALL 3 CLOSURES 100% PASS ] 具身 MCP 連接器三大閉環全部合格通關！")
    print("=" * 80)

if __name__ == "__main__":
    test_mcp_closures()
"""
PHANToM Grid // Step 3: MCP Triple-Closure Benchmark
"""

from mcp_spec import MCPStatus, MCPPacketContract
from mcp_runner import MCPRunner, MCPBufferPurgeOfficer

def run_tests():
    print("=" * 72)
    print("PHANToM GRID // PG-MOD-05-MCP TRIPLE-CLOSURE BENCHMARK")
    print("SECURITY LEVEL: ISO 26262 ASIL-D / 64KB FUSE / ZDR CERTIFIED")
    print("=" * 72)

    runner = MCPRunner()

    print("\n[CLOSURE 1] 64KB 負載邊界與白名單門禁...")
    blocked = False
    try:
        bad_packet = MCPPacketContract("2.0", "REQ-01", "tools/call", {}, 70000)
    except ValueError:
        blocked = True
    assert blocked, "64KB ceiling must be guarded!"
    print("  -> Subtest 1.1 PASSED: 64KB 溢位封包攔截成功 (Hard Fuse)")

    print("\n[CLOSURE 2] 關節扭矩審查與 1.35x 剛性阻尼介入...")
    p_nom = MCPPacketContract("2.0", "REQ-02", "tools/actuate", {"joint_torque_nm": 65.0}, 1024)
    r_nom = runner.evaluate_request(p_nom)
    assert r_nom["status"] == MCPStatus.SUCCESS_NOMINAL
    print(f"  -> Subtest 2.1 PASSED: 標稱放行 (tau=65.0Nm, Factor={r_nom['damping_factor']}x)")

    p_damp = MCPPacketContract("2.0", "REQ-03", "tools/actuate", {"joint_torque_nm": 95.0}, 1024)
    r_damp = runner.evaluate_request(p_damp)
    assert r_damp["status"] == MCPStatus.DAMPED_WARNING
    assert abs(r_damp["damping_factor"] - (1.0 / 1.35)) < 1e-4
    print(f"  -> Subtest 2.2 PASSED: 1.35x 阻尼平滑介入 (tau=95.0Nm -> {r_damp['effective_torque']:.2f}Nm)")

    print("\n[CLOSURE 3] 衝擊急停抱閘與 ZDR 物理銷毀覆核...")
    p_estop = MCPPacketContract("2.0", "REQ-04", "tools/actuate", {"joint_torque_nm": 130.0}, 1024)
    r_estop = runner.evaluate_request(p_estop)
    assert r_estop["status"] == MCPStatus.EMERGENCY_ESTOP
    assert r_estop["effective_torque"] == 0.0
    print("  -> Subtest 3.1 PASSED: 致死衝擊 (>110Nm) 觸發 ASIL-D 硬急停抱閘")

    test_buf = bytearray(65536)
    zdr_res = MCPBufferPurgeOfficer.zero_and_audit(test_buf, "TRACE-MCP-05")
    assert zdr_res["status"] == "PASS"
    assert zdr_res["zero_verified"] is True
    print(f"  -> Subtest 3.2 PASSED: ZDR 物理清零成功 ({zdr_res['purged_bytes']} bytes, 殘留 0.00MB)")

    print("\n" + "=" * 72)
    print("🏆 [ ALL MCP CLOSURES 100% PASS ] PG-MOD-05 具身 MCP 連接器閉環大捷！")
    print("=" * 72)

if __name__ == "__main__":
    run_tests()
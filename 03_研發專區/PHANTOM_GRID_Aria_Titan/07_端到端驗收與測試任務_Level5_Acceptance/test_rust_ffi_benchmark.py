"""
PHANToM GRID - SPEC_18 Level 5 Verification: Rust FFI Bridge Benchmark & Trip Test
"""
import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.abspath(os.path.join(current_dir, ".."))
sys.path.insert(0, os.path.join(base_dir, "02_基底元素庫_Level0_Elements"))

from rust_sram_bridge import RustSRAMBridge

def run_acceptance():
    print("==================================================================")
    print(">>> [SPEC_18] RUST C-ABI FFI ZERO-COPY BRIDGE ACCEPTANCE")
    print("==================================================================")
    bridge = RustSRAMBridge()

    # Case 1: 512 點密集點雲流基準測試
    quat = [0.7071, 0.0, 0.7071, 0.0]
    points = [[float(i), float(i+1), float(i+2)] for i in range(512)]
    res1 = bridge.execute_fusion(quat, points)
    print(f"CASE 1 (Dense Stream 512pts): Latency={res1['latency_us']}us | Code={res1['code']} | Status={res1['status']}")
    assert res1["status"] == "ALL_PASS" and res1["code"] == 0, "Case 1 Failed!"

    # Case 2: 注入 NaN 異常檢測硬熔斷
    res2 = bridge.execute_fusion([float('nan'), 0.0, 1.0, 0.0], points)
    print(f"CASE 2 (NaN Fault Injection): Code={res2['code']} | Status={res2['status']}")
    assert res2["code"] == -2, "Case 2 Failed: NaN not intercepted!"

    # Case 3: ZDR 記憶體銷毀零殘留檢驗
    print(f"CASE 3 (ZDR Zero-Copy Audit): Residual={res2.get('zdr_residual_mb', 0.0)} MB")
    assert res1["zdr_residual_mb"] == 0.0, "Case 3 Failed: Residual memory found!"

    print("==================================================================")
    print("🏆 [ALL PASS] SPEC_18 RUST FFI BRIDGE & KERNEL VERIFIED!")
    print("==================================================================")

if __name__ == "__main__":
    run_acceptance()
"""
PHANToM GRID - SPEC_15/16 Titan Full-Stack E2E Live Integration Loop
Integrates:
- Level 0: Triton SRAM Geometric Fusion Kernel
- Level 3: Titan Mesh Dual-Stream Scheduler
- Level 4: Vehicle Tactical Telemetry Display
"""
import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')
import os
import time

current_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.abspath(os.path.join(current_dir, ".."))
sys.path.insert(0, os.path.join(base_dir, "02_基底元素庫_Level0_Elements"))
sys.path.insert(0, os.path.join(base_dir, "05_中樞大腦與路由_Level3_Orchestrator"))

from triton_sram_fusion_kernel import TritonSRAMFusionEngine
from titan_mesh_scheduler import TitanMeshScheduler

def run_e2e_live_loop():
    print("==================================================================")
    print(">>> PHANToM GRID TITAN E2E FULL-STACK INTEGRATION TEST")
    print("==================================================================")
    sram_engine = TritonSRAMFusionEngine()
    mesh_scheduler = TitanMeshScheduler()

    print("[1/3] Testing Dynamic 3D Pointcloud Stream through SRAM...")
    quat = [0.7071, 0.0, 0.7071, 0.0]
    points = [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]]
    sram_res = sram_engine.execute_sram_fusion(quat, points)
    print(f"  └─ SRAM Latency: {sram_res['latency_us']} us | Status: {sram_res['status']}")
    assert sram_res["status"] == "ALL_PASS", "SRAM Kernel Failure"

    print("[2/3] Testing Titan Mesh Dual-Stream Routing...")
    mesh_res = mesh_scheduler.dispatch_dual_stream(frame_id=2001, steer=8.45, torque=210.0, curvature=0.028)
    print(f"  └─ Mesh Latency: {mesh_res['latency_ms']} ms | Status: {mesh_res['status']}")
    assert mesh_res["status"] == "DISPATCH_OK", "Mesh Dispatch Failure"

    print("[3/3] Cross-Level State Convergence & ZDR Verification...")
    assert sram_res["zdr_residual_mb"] == 0.0, "ZDR residual memory violation!"
    print("  └─ ZDR Residual: 0.000000 MB (Fully Cleansed)")

    print("==================================================================")
    print("🏆 [ALL PASS] TITAN FULL-STACK LIVE INTEGRATION VERIFIED OK!")
    print("==================================================================")

if __name__ == "__main__":
    run_e2e_live_loop()
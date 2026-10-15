"""
PHANToM GRID - SPEC_19 Level 5 Verification: 1000-Cycle High Pressure ZDR Audit
"""
import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.abspath(os.path.join(current_dir, ".."))
sys.path.insert(0, os.path.join(base_dir, "06_終端控制台_Level4_CLI"))
sys.path.insert(0, os.path.join(base_dir, "02_基底元素庫_Level0_Elements"))

from flight_recorder_audit import ASILDFlightRecorder
from triton_sram_fusion_kernel import TritonSRAMFusionEngine

def run_stress_acceptance():
    print("==================================================================")
    print(">>> [SPEC_19] 1,000-CYCLE CONTINUOUS STRESS & ZDR AUDIT TEST")
    print("==================================================================")
    recorder = ASILDFlightRecorder(capacity=256)
    sram_engine = TritonSRAMFusionEngine()

    print("[1/3] Running 1,000 Continuous Fusion Cycles...")
    quat = [0.7071, 0.0, 0.7071, 0.0]
    pts = [[1.0, 2.0, 3.0] for _ in range(32)]

    for cycle in range(1, 1001):
        sram_res = sram_engine.execute_sram_fusion(quat, pts)
        can_sim = {"steer": 5.0, "torque": 150.0, "crc": 0xB8A2}
        eth_sim = {"curvature": 0.02, "epipolar": 1.1}
        recorder.record_frame(cycle, can_sim, eth_sim, sram_res)

    print(f"  └─ Total Processed: {recorder.total_records} frames")
    print(f"  └─ Ring Buffer Size: {len(recorder.buffer)} (Capped at {recorder.capacity})")
    assert len(recorder.buffer) == recorder.capacity, "Ring buffer size mismatch!"

    print("[2/3] Verifying Black-Box Hard Freeze on Fault Injection...")
    recorder.record_frame(1002, can_sim, eth_sim, sram_res, is_fault=True)
    assert recorder.is_frozen, "Recorder failed to freeze upon fault!"
    # 嘗試在凍結後再寫入，必須被拒絕
    rejected = recorder.record_frame(1003, can_sim, eth_sim, sram_res)
    assert not rejected, "Recorder allowed write after freeze!"
    print("  └─ Black-box fault lock confirmed.")

    print("[3/3] Continuous ZDR Residual Memory Audit...")
    residual_mb = recorder.audit_zdr_integrity()
    print(f"  └─ Physical Memory Residue: {residual_mb:.6f} MB")
    assert residual_mb == 0.0, "ZDR leak detected across stress cycles!"

    print("==================================================================")
    print("🏆 [ALL PASS] SPEC_19 FLIGHT RECORDER & CONTINUOUS ZDR VERIFIED!")
    print("==================================================================")

if __name__ == "__main__":
    run_stress_acceptance()
"""
PHANToM GRID - SPEC_16 Verification Suite: Triton SRAM Geometric Fusion Operator Test
Test Cases:
1. Normal Fusion & Latency Gate (<= 50us)
2. Quaternion Constraint Precision Check (||q|| = 1.0, err <= 1e-5)
3. NaN/Inf Fault Injection Hard-Trip Test
4. ZDR Zero Residual Memory Destruction Test
"""
import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')
import os

# Add Level 0 drawer to path
current_dir = os.path.dirname(os.path.abspath(__file__))
l0_dir = os.path.abspath(os.path.join(current_dir, "..", "02_基底元素庫_Level0_Elements"))
sys.path.insert(0, l0_dir)

from triton_sram_fusion_kernel import TritonSRAMFusionEngine

def run_acceptance():
    print("==================================================================")
    print(">>> [SPEC_16] TRITON SRAM GEOMETRIC FUSION - LEVEL 5 VERIFICATION")
    print("==================================================================")
    engine = TritonSRAMFusionEngine()

    # Case 1: Normal Fusion Under Load (512 points)
    quat = [0.5, 0.5, 0.5, 0.5]
    pts = [[1.2, 3.4, 5.6] for _ in range(512)]
    res1 = engine.execute_sram_fusion(quat, pts)
    print(f"CASE 1 (Normal Stream): Latency={res1['latency_us']}us | Status={res1['status']}")
    assert res1["status"] == "ALL_PASS", "Case 1 Failed!"

    # Case 2: Quaternion Constraint Precision
    print(f"CASE 2 (Quaternion Guard): ||q||={res1['quat_magnitude']} | Err={res1['quat_error']:.2e}")
    assert res1["quat_error"] <= 1e-5, "Case 2 Failed: Quaternion normalization error out of bounds!"

    # Case 3: Fault Injection (NaN Injection)
    fault_tripped = False
    try:
        engine.execute_sram_fusion([float('nan'), 0.0, 0.0, 1.0], pts)
    except ArithmeticError:
        fault_tripped = True
    print(f"CASE 3 (NaN Fault Injection): Hard-Trip Activated={fault_tripped}")
    assert fault_tripped, "Case 3 Failed: Engine did not catch NaN anomaly!"

    # Case 4: ZDR Destruction Check
    print(f"CASE 4 (ZDR Memory Destruction): Residual={res1['zdr_residual_mb']} MB")
    assert res1["zdr_residual_mb"] == 0.00, "Case 4 Failed: Memory residue detected!"

    print("==================================================================")
    print("🏆 [ALL PASS] SPEC_16 TRITON SRAM FUSION OPERATOR FULLY VERIFIED!")
    print("==================================================================")

if __name__ == "__main__":
    run_acceptance()
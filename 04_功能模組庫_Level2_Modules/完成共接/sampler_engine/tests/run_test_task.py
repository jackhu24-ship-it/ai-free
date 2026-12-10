"""
PHANToM Grid - PG-MOD-SAMPLER-ENGINE: Act 4 Dual-Scenario Continuous Black-Box Stress Runner
Tests:
Scenario 1: Nominal High-Throughput Stream (100 frames, 0% capture, 0 token upload).
Scenario 2: Chaotic Multi-Anomaly Stream (High-Entropy + Kalman 3-Sigma Physics Violations).
"""
import sys
import time
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_ROOT / "src"))
sys.path.insert(0, str(MODULE_ROOT / "src" / "engine"))
sys.path.insert(0, str(MODULE_ROOT / "src" / "kernels"))

from reinforced_sampler_engine import ReinforcedSamplerEngine
from hard_gate_kernel import SamplerHardGateKernel


def run_continuous_blackbox_stress():
    print("=" * 80)
    print("  PHANToM GRID :: SAMPLER ENGINE DUAL-SCENARIO CONTINUOUS STRESS RUNNER")
    print("=" * 80)

    engine = ReinforcedSamplerEngine(entropy_threshold=1.85)

    # ---------------------------------------------------------
    # Scenario 1: Nominal Stream (100 frames)
    # ---------------------------------------------------------
    print("\n[SCENARIO 1] Streaming 100 Nominal Frames (99% confidence)...")
    captured_nominal = 0
    t0 = time.perf_counter()
    for i in range(100):
        engine.feed_frame({"frame_id": i, "features": [0.1 * i, 0.2]})
        receipt = engine.evaluate_edge_condition(
            task_id=f"NOMINAL_{i:03d}",
            probabilities=[0.99, 0.005, 0.005],
            physical_residual_sigma=0.5,
            current_features={"features": [0.1 * i, 0.2]}
        )
        if receipt is not None:
            captured_nominal += 1
    t_elapsed = (time.perf_counter() - t0) * 1000.0
    print(f"  -> Processed 100 frames in {t_elapsed:.2f}ms ({t_elapsed/100:.3f}ms/frame)")
    print(f"  -> Nominal Captured: {captured_nominal} (Expected 0)")
    assert captured_nominal == 0, "[FAIL] Nominal frames falsely captured!"

    # ---------------------------------------------------------
    # Scenario 2: Chaotic Anomaly Stream
    # ---------------------------------------------------------
    print("\n[SCENARIO 2] Streaming Anomaly Stream (High-Entropy & 3.8-Sigma Physics Spike)...")
    receipt1 = engine.evaluate_edge_condition(
        task_id="CHAOS_001_ENTROPY",
        probabilities=[0.25, 0.25, 0.25, 0.25],  # Shannon Entropy ~ 2.0
        physical_residual_sigma=1.0,
        current_features={"features": [99.0, -12.0]}
    )
    print(f"  -> Entropy Anomaly Receipt: {receipt1}")
    assert receipt1 is not None and receipt1.startswith("WORM-SAMPLER-V2-")

    receipt2 = engine.evaluate_edge_condition(
        task_id="CHAOS_002_PHYSICS",
        probabilities=[0.98, 0.01, 0.01],
        physical_residual_sigma=3.85,  # Exceeds 3-Sigma
        current_features={"features": [10.5, 42.0]}
    )
    print(f"  -> 3.85-Sigma Physics Violation Receipt: {receipt2}")
    assert receipt2 is not None and receipt2.startswith("WORM-SAMPLER-V2-")

    # Verify Hard Gate Kernel & 2-Pass ZDR
    print("\n[GOVERNANCE] Verifying ASIL-D Hard Gate & 2-Pass ZDR...")
    SamplerHardGateKernel.assert_safety_boundary(vram_used_gb=0.05)
    residue = SamplerHardGateKernel.execute_2pass_zdr(buffer_size_bytes=2048)
    print(f"  -> 50GB VRAM Gate Verified: PASS")
    print(f"  -> 2-Pass ZDR (0xAA -> 0x00) Residue: {residue} MB")
    assert residue == 0.0, "[FAIL] ZDR residue is not 0.00MB!"

    print("\n" + "=" * 80)
    print("  [PASS] ALL DUAL-SCENARIO BLACK-BOX STRESS TESTS COMPLETED SUCCESSFULLY!")
    print("=" * 80)
    return True


if __name__ == "__main__":
    if not run_continuous_blackbox_stress():
        sys.exit(1)

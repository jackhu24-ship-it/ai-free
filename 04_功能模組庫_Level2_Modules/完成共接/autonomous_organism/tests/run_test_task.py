"""
PHANToM Grid - PG-MOD-AUTONOMOUS-ORGANISM: Act 4 Continuous Black-Box Stress Runner
Tests:
Scenario 1: 100 consecutive interleaved preemption slices (Latency <= 50.0us).
Scenario 2: Cosmos latent self-play continuous stress (10,000 cases).
"""
import sys
import time
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_ROOT / "src"))
sys.path.insert(0, str(MODULE_ROOT / "src" / "engine"))
sys.path.insert(0, str(MODULE_ROOT / "src" / "kernels"))

from runner import AutonomousOrganismRunner
from hard_gate_kernel import OrganismHardGateKernel


def run_continuous_organism_stress():
    print("=" * 80)
    print("  PHANToM GRID :: AUTONOMOUS ORGANISM CONTINUOUS STRESS RUNNER")
    print("=" * 80)

    runner = AutonomousOrganismRunner()

    print("\n[SCENARIO 1] Executing 100 Consecutive Interleaved Preemption Slices...")
    t0 = time.perf_counter()
    for i in range(100):
        res = runner.run_pipeline(vram_pressure=0.4, idle_time_ms=100.0)
        assert res["preemption"]["preemption_latency_us"] <= 50.0
    t_elapsed = (time.perf_counter() - t0) * 1000.0
    print(f"  -> Completed 100 slices in {t_elapsed:.2f}ms ({t_elapsed/100:.3f}ms/slice)")
    print(f"  -> Preemption Latency: 100% PASS (Budget <= 50.0us)")

    print("\n[SCENARIO 2] Triggering Host Idle Cosmos Dream Self-Play (10,000 cases)...")
    res_dream = runner.run_pipeline(vram_pressure=0.5, idle_time_ms=8000.0)
    print(f"  -> Status: {res_dream['dream_result']['status']}")
    print(f"  -> Simulated Chaos Cases: {res_dream['dream_result']['simulated_chaos_cases']}")
    print(f"  -> Synthesized Micro-LoRA: {res_dream['dream_result']['synthesized_lora']}")
    print(f"  -> WORM Receipt: {res_dream['dvp_receipt_id']}")
    assert res_dream["dream_result"]["status"] == "SELF_PLAY_COMPLETED"
    assert res_dream["dvp_receipt_id"].startswith("WORM-ORGANISM-")

    print("\n[GOVERNANCE] Verifying ASIL-D Hard Gate & 2-Pass ZDR...")
    OrganismHardGateKernel.assert_vram_safety(vram_used_gb=0.45)
    residue = OrganismHardGateKernel.execute_2pass_zdr(buffer_size_bytes=2048)
    print(f"  -> 2-Pass ZDR (0xAA -> 0x00) Residue: {residue} MB")
    assert residue == 0.0, "[FAIL] ZDR residue is not 0.00MB!"

    print("\n" + "=" * 80)
    print("  [PASS] AUTONOMOUS ORGANISM CONTINUOUS STRESS COMPLETED SUCCESSFULLY!")
    print("=" * 80)
    return True


if __name__ == "__main__":
    if not run_continuous_organism_stress():
        sys.exit(1)

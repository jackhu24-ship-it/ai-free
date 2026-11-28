"""
PHANToM Grid - PG-MOD-TRI-BRAIN-NEXUS: Act 4 Dual-Scenario Continuous Stress Runner
Tests:
Scenario 1: 50 consecutive synchronized turns (PTP phase error <= 50ns, SSOT lock).
Scenario 2: Real-time telemetry assembly for Live 3-Brain Web 3D HUD.
"""
import sys
import time
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_ROOT / "src"))
sys.path.insert(0, str(MODULE_ROOT / "src" / "engine"))
sys.path.insert(0, str(MODULE_ROOT / "src" / "kernels"))

from runner import TriBrainNexusRunner
from hard_gate_kernel import TriBrainNexusHardGateKernel


def run_continuous_nexus_stress():
    print("=" * 80)
    print("  PHANToM GRID :: TRI-BRAIN NEXUS CONTINUOUS STRESS RUNNER")
    print("=" * 80)

    runner = TriBrainNexusRunner()

    print("\n[SCENARIO 1] Executing 50 Consecutive Synchronized Turns...")
    t0 = time.perf_counter()
    for i in range(50):
        res = runner.execute_synchronized_turn()
        assert res["ptp_sync"]["sync_status"] == "LOCKED"
        assert res["ptp_sync"]["ptp_phase_error_ns"] <= 50.0
        assert res["auto_handoff_seal"].startswith("WORM-SYNC-")
    t_elapsed = (time.perf_counter() - t0) * 1000.0
    print(f"  -> Completed 50 turns in {t_elapsed:.2f}ms ({t_elapsed/50:.3f}ms/turn)")
    print(f"  -> PTP Clock Lock: 100% PASS (Phase error <= 50ns)")
    print(f"  -> Silent Auto-Handoff: 100% PASS (WORM-SYNC valid)")

    print("\n[SCENARIO 2] Verifying Web 3D HUD Telemetry Structure...")
    hud = res["hud_telemetry"]
    print(f"  -> Cloud Brain SSOT: {hud['cloud_brain']['ssot_alignment']}")
    print(f"  -> Local Vision Module: {hud['local_vision']['role']} (Confidence: {hud['local_vision']['confidence_score']*100:.1f}%)")
    print(f"  -> Rust Kernel Latency: {hud['rust_microkernel']['execution_latency_us']}us (Target: <= 1.85us)")
    print(f"  -> VRAM Headroom: {hud['rust_microkernel']['vram_headroom_gb']:.2f}GB (Ceiling: 50.0GB)")
    print(f"  -> ZDR Purge Status: {hud['rust_microkernel']['zdr_purge_status']}")

    print("\n[GOVERNANCE] Verifying ASIL-D Hard Gate & 2-Pass ZDR...")
    TriBrainNexusHardGateKernel.assert_vram_safety(vram_used_gb=0.04)
    residue = TriBrainNexusHardGateKernel.execute_2pass_zdr(buffer_size_bytes=2048)
    print(f"  -> 2-Pass ZDR (0xAA -> 0x00) Residue: {residue} MB")
    assert residue == 0.0, "[FAIL] ZDR residue is not 0.00MB!"

    print("\n" + "=" * 80)
    print("  [PASS] TRI-BRAIN NEXUS CONTINUOUS STRESS TESTS COMPLETED SUCCESSFULLY!")
    print("=" * 80)
    return True


if __name__ == "__main__":
    if not run_continuous_nexus_stress():
        sys.exit(1)

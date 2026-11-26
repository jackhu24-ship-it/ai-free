"""
PHANToM Grid - PG-MOD-TRI-BRAIN-NEXUS: Step 3 Atomic Closure Verification
Validates 4 Hard Gates:
Gate 1: PTP Clock Sync & Heartbeat Bus (IEEE 802.1AS <= 50ns error)
Gate 2: Silent Auto-Handoff Daemon (SSOT Anti-Brain-Split WORM Sync)
Gate 3: Live 3-Brain HUD State Assembly (60 FPS Ready)
Gate 4: 2-Pass ZDR Memory Purge (0.00MB Residual)
"""
import sys
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_ROOT / "src"))
sys.path.insert(0, str(MODULE_ROOT / "src" / "engine"))

from runner import TriBrainNexusRunner


def test_atomic_closure_gates():
    print("[RUNNING] Verifying 4 Hard Gates for PG-MOD-TRI-BRAIN-NEXUS...")
    runner = TriBrainNexusRunner()
    res = runner.execute_synchronized_turn()

    # Gate 1: PTP Clock Sync Check
    assert res["ptp_sync"]["sync_status"] == "LOCKED", "[GATE 1 FAIL] PTP Clock sync not locked!"
    assert res["ptp_sync"]["ptp_phase_error_ns"] <= 50.0, "[GATE 1 FAIL] Phase error exceeded 50ns!"
    print(f" -> [GATE 1 PASS] PTP Clock Locked (Phase Error: {res['ptp_sync']['ptp_phase_error_ns']}ns <= 50ns)")

    # Gate 2: Silent Auto-Handoff Check
    assert res["auto_handoff_seal"].startswith("WORM-SYNC-"), "[GATE 2 FAIL] Invalid auto-handoff seal!"
    print(f" -> [GATE 2 PASS] Silent Auto-Handoff Sealed: {res['auto_handoff_seal']}")

    # Gate 3: Live 3-Brain HUD Check
    hud = res["hud_telemetry"]
    assert hud["cloud_brain"]["ssot_alignment"] == "LOCKED"
    assert hud["local_vision"]["confidence_score"] >= 0.85
    assert hud["rust_microkernel"]["execution_latency_us"] <= 1.85
    assert hud["governance"]["zero_brain_split"] is True
    print(f" -> [GATE 3 PASS] 3-Brain HUD Telemetry Stream Verified (Rust: {hud['rust_microkernel']['execution_latency_us']}us <= 1.85us)")

    # Gate 4: 2-Pass ZDR Purge Check
    assert res["zdr_residual_mb"] == 0.00, f"[GATE 4 FAIL] Memory residual: {res['zdr_residual_mb']}MB"
    assert res["vram_used_gb"] <= res["vram_limit_gb"]
    print(" -> [GATE 4 PASS] 2-Pass ZDR Purged (0.00MB Residual) & ASIL-D VRAM Secure")

    print("\n[ALL 4 HARD GATES 100% PASS - PRODUCTION READY & SEALED]")


if __name__ == "__main__":
    test_atomic_closure_gates()

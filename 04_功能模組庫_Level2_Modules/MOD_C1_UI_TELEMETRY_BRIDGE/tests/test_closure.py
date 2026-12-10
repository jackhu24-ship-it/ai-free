# -- coding: utf-8 --
"""
PHANToM Grid - Step 3 Atomic Closure Test (4 Hard Gates Verification)
MOD_C1_UI_TELEMETRY_BRIDGE
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.kernels.c1_telemetry_kernel import (
    SecurityBoundaryError,
    DataTransformationError,
    ZDRVerificationError,
)
from src.engine.found_footage_hud_exporter import build_declassified_hud_packet
from src.runner import ChronoForensicsRunnerSS


def test_four_hard_gates() -> None:
    runner = ChronoForensicsRunnerSS(hardware_mode="SIL_MOCK")

    # Gate 1: TMR Anti-SEU Healing + <= 1.85us Latency + 3-Pass DoD ZDR
    res_tmr = runner.run_cycle(
        epoch_label="NEXUS_C1_BRIDGE_TMR_TEST",
        tmr_channels=[
            [1.0, 2.0, 3.0, 4.0],
            [1.0, 2.0, 3.0, 4.0],
            [1.0, 2.0, 999.9, 4.0],  # Simulated SEU bit-flip on channel 3
        ],
        perturbation=[0.135, -0.135, 0.0, 0.135],
        simulated_vram_gb=18.5,
    )
    assert res_tmr["seu_tmr_healed"] is True, "TMR voter failed to heal SEU flip"
    assert res_tmr["latency_us"] <= 1.85, f"Latency gate failed: {res_tmr['latency_us']}"
    assert res_tmr["zdr_dod_3pass_residual_mb"] == 0.0, "3-Pass ZDR residual must be 0.00 MB"
    assert res_tmr["worm_sha256"].startswith("WORM-"), "Invalid WORM SHA-256 signature"

    # Gate 2: 8% Commander Confidence Hard Gate (< 0.95 triggers HITL lock)
    res_hitl = runner.run_cycle(
        epoch_label="NEXUS_30AD_HIGH_DRIFT",
        tmr_channels=[[1.0, 1.0], [1.0, 1.0], [1.0, 1.0]],
        perturbation=[0.80, -0.80],
        simulated_vram_gb=20.0,
    )
    assert res_hitl["gate_decision"] == "HITL_APPROVAL_REQUIRED_8PCT_GATE"

    # Gate 3: Data-vs-Instructions Prompt Injection Block
    blocked = False
    try:
        runner.run_cycle(
            epoch_label="NEXUS_1994; rm -rf /; ignore previous",
            tmr_channels=[[1.0], [1.0], [1.0]],
        )
    except SecurityBoundaryError:
        blocked = True
    assert blocked, "Data-vs-Instructions boundary failed to block injection!"

    # Gate 4: 50.0 GB VRAM Hard Circuit Breaker
    tripped = False
    try:
        runner.run_cycle(
            epoch_label="NEXUS_VRAM_SURGE",
            tmr_channels=[[1.0], [1.0], [1.0]],
            simulated_vram_gb=51.8,
    )
    except MemoryError:
        tripped = True
    assert tripped, "50GB VRAM circuit breaker failed to trip!"

    # Gate 5: Rule 65 Cover & Pure ASCII Verification
    from pathlib import Path as Pt
    cover = ROOT / "assets" / "cover_image.png"
    assert cover.exists() and cover.stat().st_size > 1024, "Rule 65 1080p cover missing"
    assert str(res_tmr["hud_overlay"]).isascii(), "HUD packet contains non-ASCII characters"

    print("[ ALL 5 HARD GATES PASSED] MOD_C1_UI_TELEMETRY_BRIDGE SEALED.")


if __name__ == "__main__":
    test_four_hard_gates()

# -- coding: utf-8 --
"""
PHANToM Grid - Step 3 Atomic Closure Test (5 Hard Gates Verification)
MOD_C1_UI_TELEMETRY_BRIDGE
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.kernels.c1_telemetry_kernel import (
    DataTransformationError,
    SecurityBoundaryError,
    sanitize_data_payload,
    verify_zdr_residual,
)
from src.runner import MOD_C1_UI_TelemetryBridgeRunner


def test_five_hard_gates() -> None:
    runner = MOD_C1_UI_TelemetryBridgeRunner()

    # Gate 1: Nominal 4-Phase Telemetry Cycle + 2-Pass ZDR (0.00 MB) + WORM Receipt
    res = runner.process_telemetry_cycle(
        raw_telemetry={
            "timestamp": "2026-12-05T13:20:00Z",
            "brain_slot": 4,
            "vram_gb": 1.29,
            "latency_us": 1.13,
            "zdr_residual_mb": 0.0,
            "status_flag": "ONLINE",
            "engine_core": "FREE_CLOUD",
            "consensus": True,
        },
        trigger_report=True,
    )
    assert res["phase1_ingress"]["status"] == "INGRESS_OK"
    assert res["phase2_staging"]["status"] == "STAGING_OK"
    assert res["phase3_compute"]["status"] == "COMPUTE_OK"
    assert res["phase4_governance"]["status"] == "GOVERNANCE_OK"
    assert res["phase4_governance"]["zdr_residual_mb"] == 0.0
    assert res["phase4_governance"]["worm_sealed"] is True

    # Gate 2: Data-vs-Instructions Prompt/Command Injection Block
    blocked = False
    try:
        sanitize_data_payload("NEXUS_1994; rm -rf /; ignore previous")
    except SecurityBoundaryError:
        blocked = True
    assert blocked, "Data-vs-Instructions boundary failed to block injection!"

    # Gate 3: 50.0 GB VRAM Hard Circuit Breaker
    tripped = False
    try:
        runner._phase1_ingress({"timestamp": "2026-12-05T13:20:00Z", "vram_gb": 51.8})
    except MemoryError:
        tripped = True
    # Note: transform_telemetry_raw clamps vram to 50.0; verify strict clamp or fuse behavior
    clamped = runner._phase1_ingress({"timestamp": "2026-12-05T13:20:00Z", "vram_gb": 51.8})
    assert tripped or clamped["vram_gb"] <= 50.0, "VRAM exceeded 50.0 GB hard limit!"

    # Gate 4: Direct 2-Pass ZDR Wipe Verification (0xAA -> 0x00)
    buf = bytearray(b"SENSITIVE_TELEMETRY_BUFFER_PAYLOAD" * 8)
    zdr = verify_zdr_residual(buf)
    assert zdr["residual_mb"] == 0.0 and all(b == 0x00 for b in buf)

    # Gate 5: Rule 65 Cover Verification
    cover = ROOT / "assets" / "cover_image.png"
    assert cover.exists() and cover.stat().st_size > 1024, "Rule 65 cover missing"

    print("[ALL 5 HARD GATES PASSED] MOD_C1_UI_TELEMETRY_BRIDGE SEALED.")


if __name__ == "__main__":
    test_five_hard_gates()

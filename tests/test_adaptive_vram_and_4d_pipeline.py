"""
Unit Tests for AdaptiveVRAMGuard and FourDAutonomousProductionPipeline (SOP 01 ~ SOP 08)
Covers:
- AdaptiveVRAMGuard hardware probing (RTX 4090: 24GB -> 19.68GB, A100: 80GB -> 65.6GB, H200: 141GB -> 115.62GB)
- AdaptiveVRAMGuard tripping and recovery
- FourDAutonomousProductionPipeline 8-step full lifecycle closure (Ingress -> ZDR & Git Seal)
"""

import pytest

from src.guards.adaptive_vram_guard import AdaptiveVRAMGuard
from src.pipelines.four_d_autonomous_production_pipeline import FourDAutonomousProductionPipeline


def test_adaptive_vram_guard_hardware_probing():
    """Validates dynamic threshold calculation across different GPU architectures."""
    # 1. RTX 4090 (24 GB) -> 19.68 GB ceiling (0.82 ratio)
    guard_4090 = AdaptiveVRAMGuard(mock_total_gb=24.0, safety_ratio=0.82)
    status_4090 = guard_4090.get_hardware_status()
    assert status_4090["total_vram_gb"] == 24.0
    assert status_4090["threshold_gb"] == 19.68
    assert status_4090["buffer_headroom_gb"] == 4.32

    # 2. A100 / H100 (80 GB) -> 65.60 GB ceiling
    guard_80 = AdaptiveVRAMGuard(mock_total_gb=80.0, safety_ratio=0.82)
    status_80 = guard_80.get_hardware_status()
    assert status_80["threshold_gb"] == 65.60
    assert status_80["buffer_headroom_gb"] == 14.40

    # 3. H200 (141 GB) -> 115.62 GB ceiling
    guard_141 = AdaptiveVRAMGuard(mock_total_gb=141.0, safety_ratio=0.82)
    status_141 = guard_141.get_hardware_status()
    assert status_141["threshold_gb"] == 115.62
    assert status_141["buffer_headroom_gb"] == 25.38


def test_adaptive_vram_guard_tripping():
    """Validates that usage exceeding dynamic ceiling raises RuntimeError."""
    guard = AdaptiveVRAMGuard(mock_total_gb=24.0, safety_ratio=0.82)
    threshold_bytes = guard.threshold_bytes

    # Nominal check within limit
    assert guard.check(simulated_used_bytes=threshold_bytes - 1000) is True

    # Usage exceeding threshold raises RuntimeError
    with pytest.raises(RuntimeError) as exc:
        guard.check(simulated_used_bytes=threshold_bytes + 1024 * 1024 * 1024)
    assert "VRAMGuard 硬性熔斷觸發" in str(exc.value)


def test_four_d_autonomous_production_pipeline_sop_full_cycle():
    """Validates execution of SOP 01 through SOP 08 in complete dual closed loop."""
    pipeline = FourDAutonomousProductionPipeline(hardware_mock_gb=80.0, safety_ratio=0.82)

    valid_waypoints = [
        {"timestamp_ms": 0, "position": [0.0, 1.2, 0.0]},
        {"timestamp_ms": 4000, "position": [0.2, 1.4, 6.0]},
        {"timestamp_ms": 8000, "position": [0.0, 1.6, 12.0]},
    ]
    op_key = "1" * 64
    aud_key = "2" * 64

    res = pipeline.execute_sop_full_cycle(
        task_id="TASK_PROD_LAB_001",
        waypoints=valid_waypoints,
        operator_key_hex=op_key,
        auditor_key_hex=aud_key,
        total_steps=30,
    )

    assert res["status"] == "SUCCESS_CLOSED_LOOP"
    assert res["hardware_info"]["threshold_gb"] == 65.60
    assert res["rendered_spec"]["frames_rendered"] == 60
    assert res["audit_trail"]["zdr_status"] == "PURGED_ZERO_DATA_RESIDUAL"
    assert len(res["audit_trail"]["git_commit_seal"]) == 64
    assert len(res["audit_trail"]["critic_audit"]) == 1
    assert res["audit_trail"]["critic_audit"][0]["step"] == 9
    assert res["audit_trail"]["critic_audit"][0]["status"] == "PASS_CLEAN"

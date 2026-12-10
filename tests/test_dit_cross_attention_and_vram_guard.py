"""
Unit Tests for 4D Feature Injector, Atomic VRAM Manager, and Minimum Snap Filter
Covers:
- Scenario 1: Golden Baseline Task (Full legal execution & VRAM reservation)
- Scenario 2: Velocity Overflow Defense (Velocity > 2.0 units/s rejected)
- Scenario 3: VRAM Overflow Reject (Request > 50GB rejected at hardware gate)
- Scenario 4: SpatialTemporalCrossAttention Core Forward Pass with Bias
- Scenario 5: Minimum Snap Kinematics Trajectory Generation (C^4 continuity)
"""

import math

import pytest

from src.engine.modules.minimum_snap_filter import MinimumSnapKinematicFilter
from src.engine.modules.spatial_temporal_cross_attention import SpatialTemporalCrossAttentionCore
from src.guards.atomic_vram_manager import AtomicVRAMManager


def test_scenario1_golden_baseline_vram_lifecycle():
    """Scenario 1: Standard legal task successfully allocates & refunds 12GB."""
    AtomicVRAMManager.reset_reserved()
    assert AtomicVRAMManager.get_reserved_gb() == 0.0

    with AtomicVRAMManager.reserve_and_guard(estimated_task_vram_gb=12.0) as reserved:
        assert reserved == 12.0
        assert AtomicVRAMManager.get_reserved_gb() == 12.0

    # Clean refund upon exit
    assert AtomicVRAMManager.get_reserved_gb() == 0.0


def test_scenario2_velocity_overflow_rejection():
    """Scenario 2: Waypoint jump exceeding 2.0 units/s is intercepted."""
    filter_engine = MinimumSnapKinematicFilter(max_velocity=2.0)

    # Waypoints with velocity = 10 units / 1 sec = 10.0 units/s (> 2.0 limit)
    teleport_waypoints = [
        {"timestamp_ms": 0, "position": [0.0, 0.0, 0.0]},
        {"timestamp_ms": 1000, "position": [10.0, 0.0, 0.0]},
    ]
    is_valid, err = filter_engine.validate_waypoints_kinematics(teleport_waypoints)
    assert is_valid is False
    assert "實體位移超速異常" in str(err)

    # Calling sample_trajectory should raise ValueError
    with pytest.raises(ValueError) as exc:
        filter_engine.sample_trajectory_7th_order(teleport_waypoints)
    assert "超速瞬移違規" in str(exc.value)


def test_scenario3_vram_overflow_rejection():
    """Scenario 3: Requesting 55GB (> 50GB ceiling) is rejected by AtomicVRAMManager."""
    AtomicVRAMManager.reset_reserved()

    with pytest.raises(ResourceWarning) as warn:
        with AtomicVRAMManager.reserve_and_guard(estimated_task_vram_gb=55.0):
            pass
    assert "預約顯存超標" in str(warn.value)
    assert AtomicVRAMManager.get_reserved_gb() == 0.0


def test_scenario4_spatial_temporal_cross_attention_core():
    """Scenario 4: Core attention computation with spatial bias injection."""
    attn_core = SpatialTemporalCrossAttentionCore(d_model=4, num_heads=2)

    # 2 query tokens, 3 key/value context tokens
    q_tokens = [[1.0, 0.0, 1.0, 0.0], [0.0, 1.0, 0.0, 1.0]]
    k_tokens = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0]]
    v_tokens = [[2.0, 2.0, 2.0, 2.0], [3.0, 3.0, 3.0, 3.0], [4.0, 4.0, 4.0, 4.0]]
    spatial_bias = [[0.0, -10.0, 5.0], [10.0, 0.0, -10.0]]

    out = attn_core.forward_cross_attention(q_tokens, k_tokens, v_tokens, spatial_bias)
    assert len(out) == 2
    assert len(out[0]) == 4
    # Check bounded values
    for row in out:
        for val in row:
            assert not math.isnan(val) and not math.isinf(val)


def test_scenario5_minimum_snap_interpolation():
    """Scenario 5: 7th-order smooth polynomial interpolation passes with C^4 continuity."""
    filter_engine = MinimumSnapKinematicFilter(max_velocity=2.0)
    valid_waypoints = [
        {"timestamp_ms": 0, "position": [0.0, 0.0, 0.0]},
        {"timestamp_ms": 2000, "position": [1.0, 0.5, 2.0]},  # dist ~ 2.29m in 2s = 1.15m/s <= 2.0
    ]
    samples = filter_engine.sample_trajectory_7th_order(valid_waypoints, total_samples=50)
    assert len(samples) == 50
    assert samples[0]["position"] == [0.0, 0.0, 0.0]
    assert samples[-1]["position"] == [1.0, 0.5, 2.0]
    assert samples[0]["continuity_order"] == 4

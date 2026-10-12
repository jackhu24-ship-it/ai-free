"""
Unit Tests for Reverse Engineering Aircraft Carrier Modules
Covers:
- DirectorVisualAlbumController
- HollywoodReverseTrajectoryEngine
- CriticEarlyCheckSentinel
- GeoRoPECartesianEmbeddingKernel
"""

import pytest

from src.engine.hollywood_reverse_engine import HollywoodReverseTrajectoryEngine
from src.engine.kernels.georope_cartesian_kernel import GeoRoPECartesianEmbeddingKernel
from src.guards.critic_early_check_sentinel import CriticEarlyCheckSentinel
from src.models.director_visual_album import DirectorVisualAlbumController


def test_director_visual_album_controller():
    controller = DirectorVisualAlbumController(project_id="TEST-ALBUM-01")

    # Should raise error before all 4 plates are registered
    with pytest.raises(ValueError):
        controller.lock_album_package()

    # Register all 4 plates
    controller.register_character_sheet("Hero_01", "uri/front.png", "uri/side.png", [0.1, 0.2, 0.3])
    controller.register_depth_plate("City_Street", "uri/bg.png", "uri/depth.png", camera_fov=60.0)
    controller.register_keyframe_anchors("uri/start.png", "uri/end.png", total_frames=60)
    controller.register_lighting_hdri(key_light_kelvin=5600, fill_ratio=0.5)

    pkg = controller.lock_album_package()
    assert pkg["status"] == "LOCKED_FOR_INFERENCE"
    assert len(pkg["sha256"]) == 64
    assert controller.is_locked is True


def test_hollywood_reverse_trajectory_engine():
    engine = HollywoodReverseTrajectoryEngine(fps=24)

    # Add raw frames with a spike
    engine.add_frame_pose(0, [1.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0])
    engine.add_frame_pose(1, [1.0, 0.0, 0.0, 0.0], [0.0, 5.0, 0.0])  # Spike
    engine.add_frame_pose(2, [1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0])

    smoothed = engine.smooth_trajectory()
    assert len(smoothed) == 3
    # The middle frame [0, 5, 0] should be smoothed towards (0 + 5 + 1)/3 = 2.0
    assert smoothed[1]["t"][1] == 2.0

    spec = engine.export_spec_dict()
    assert spec["status"] == "REVERSE_ENGINEERED"
    assert spec["total_frames"] == 3


def test_critic_early_check_sentinel():
    sentinel = CriticEarlyCheckSentinel(check_step=10, total_steps=30, max_curvature=0.08)

    # Step 5 (Not check step -> PASS)
    res_step5 = sentinel.evaluate_midflight_state(
        5, estimated_curvature=0.05, latent_divergence_norm=1.0
    )
    assert res_step5["action"] == "CONTINUE"

    # Step 10: Clean pass
    res_clean = sentinel.evaluate_midflight_state(
        10, estimated_curvature=0.05, latent_divergence_norm=1.0
    )
    assert res_clean["action"] == "PASS_CLEAN"

    # Step 10: Minor drift -> Boost gamma dampening
    res_drift = sentinel.evaluate_midflight_state(
        10, estimated_curvature=0.10, latent_divergence_norm=2.0, current_gamma=1.0
    )
    assert res_drift["action"] == "BOOST_GAMMA_DAMPENING"
    assert res_drift["adjusted_gamma"] == 1.35

    # Step 10: Severe curvature explosion -> Circuit tripped & rollback
    res_severe = sentinel.evaluate_midflight_state(
        10, estimated_curvature=0.25, latent_divergence_norm=2.0
    )
    assert res_severe["action"] == "ROLLBACK_CIRCUIT_BREAKER"
    assert res_severe["saved_compute_percent"] == 66.7
    assert res_severe["circuit_tripped"] is True


def test_georope_cartesian_embedding_kernel():
    kernel = GeoRoPECartesianEmbeddingKernel(feature_dim=4)
    assert kernel.gravity_vector == (0.0, -9.81, 0.0)

    pos_m = (0.0, 0.0, 0.0)
    pos_n = (3.0, 4.0, 0.0)  # Euclidean dist = 5.0

    features = [1.0, 0.0, 1.0, 0.0]
    rotated = kernel.apply_rotary_embedding(features, pos_m, pos_n)

    assert len(rotated) == 4
    # Because dist > 0, feature should be rotated
    assert rotated != features

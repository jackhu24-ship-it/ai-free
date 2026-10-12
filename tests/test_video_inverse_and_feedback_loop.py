"""
Unit Tests for VideoInverseEngineeringPipeline and CriticDynamicFeedbackLoop
Covers:
- VideoInverseEngineeringPipeline (4-phase inverse video pipeline to YAML Task Spec)
- CriticDynamicFeedbackLoop (33% step check, PROCEED, ADJUST_BIAS, ROLLBACK_RESAMPLE)
"""

from src.guards.critic_dynamic_feedback_loop import AgentDecision, CriticDynamicFeedbackLoop
from src.pipelines.video_inverse_engineering_pipeline import VideoInverseEngineeringPipeline


def test_video_inverse_engineering_pipeline():
    """Validates the 4-phase inverse pipeline producing standard YAML spec."""
    pipeline = VideoInverseEngineeringPipeline()
    res = pipeline.run_inverse_pipeline(
        source_video_name="cinematic_reference_01.mp4", duration_sec=5.0
    )

    spec = res["spec_dict"]
    yaml_text = res["yaml_text"]

    assert spec["version"] == "1.0.0"
    assert spec["metadata"]["source_video"] == "cinematic_reference_01.mp4"
    assert spec["metadata"]["duration_sec"] == 5.0
    assert "world_geometry" in spec
    assert spec["world_geometry"]["coordinate_system"] == "right_handed_cartesian"

    # Camera keyframes quaternion check
    keyframes = spec["camera_path"]["keyframes"]
    assert len(keyframes) == 3
    for kf in keyframes:
        quat = kf["rotation_quat"]
        assert len(quat) == 4
        # Norm should be close to 1.0
        norm_sq = sum(x * x for x in quat)
        assert abs(norm_sq - 1.0) < 0.05

    # Partitions check
    assert len(spec["spatial_partitions"]) == 2
    assert spec["spatial_partitions"][0]["partition_id"] == "hero_character"

    assert "camera_path" in yaml_text
    assert "trajectory_anchors" in yaml_text


def test_critic_dynamic_feedback_loop():
    """Validates early denoising check decisions: proceed, adjust_bias, and rollback."""
    critic = CriticDynamicFeedbackLoop(
        bleeding_threshold=0.35, coherence_threshold=0.60, check_step=10, total_steps=30
    )

    # 1. Non-check step -> PROCEED directly
    res_step5 = critic.evaluate_latent_metrics(
        step_idx=5, prompt_leakage=0.50, temporal_coherence=0.10, current_gamma=1.0
    )
    assert res_step5["decision"] == AgentDecision.PROCEED.value

    # 2. Check step with clean metrics -> PROCEED
    res_clean = critic.evaluate_latent_metrics(
        step_idx=10, prompt_leakage=0.20, temporal_coherence=0.85, current_gamma=1.0
    )
    assert res_clean["decision"] == AgentDecision.PROCEED.value
    assert res_clean["adjusted_gamma"] == 1.0

    # 3. Check step with minor prompt bleeding -> ADJUST_BIAS (1.35x gamma boost)
    res_minor = critic.evaluate_latent_metrics(
        step_idx=10, prompt_leakage=0.40, temporal_coherence=0.75, current_gamma=1.0
    )
    assert res_minor["decision"] == AgentDecision.ADJUST_BIAS.value
    assert res_minor["adjusted_gamma"] == 1.35

    # 4. Check step with severe collapse -> ROLLBACK_RESAMPLE & save compute
    res_severe = critic.evaluate_latent_metrics(
        step_idx=10, prompt_leakage=0.60, temporal_coherence=0.15, current_gamma=1.0
    )
    assert res_severe["decision"] == AgentDecision.ROLLBACK_RESAMPLE.value
    assert res_severe["saved_compute_percent"] == 66.7

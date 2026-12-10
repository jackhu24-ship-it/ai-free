"""
Unit Tests for LieAlgebraSE3Guard and LatentSafetyController
Covers:
- LieAlgebraSE3Guard (Geodesic angular velocity detection, so(3) log map, damping factors on hyper-rotation)
- LatentSafetyController Subspace Nullification (Orthogonal complement projection)
- LatentSafetyController Adaptive CFG Annealing (66% step energy stabilization)
"""

from src.guards.latent_safety_controller import LatentSafetyController
from src.guards.lie_algebra_se3_guard import LieAlgebraSE3GuardCore


def test_lie_algebra_se3_guard_geodesic_continuity():
    """Validates Lie Algebra so(3) angular speed computation and damping suppression."""
    guard = LieAlgebraSE3GuardCore(max_angular_velocity=0.35)

    T = 5
    positions = [[0.0, 0.0, float(t) * 0.1] for t in range(T)]
    # Frame 2 has sharp 90-degree twist (0.7071, 0.7071, 0, 0), others identity (1, 0, 0, 0)
    quats = [
        [1.0, 0.0, 0.0, 0.0],
        [1.0, 0.0, 0.0, 0.0],
        [0.7071, 0.7071, 0.0, 0.0],  # Violent twist
        [1.0, 0.0, 0.0, 0.0],
        [1.0, 0.0, 0.0, 0.0],
    ]

    damping_factors = guard.enforce_geodesic_continuity(positions, quats)
    assert len(damping_factors) == T
    # Frame 0 and 1 should have nominal damping 1.0
    assert damping_factors[0] == 1.0
    assert damping_factors[1] == 1.0
    # Frame 2 should be strongly damped (< 0.5) due to angular velocity > 0.35 rad/step
    assert damping_factors[2] < 0.5
    assert damping_factors[3] < 0.5


def test_latent_safety_controller_subspace_nullification():
    """Validates 33% step orthogonal complement projection for forbidden concepts."""
    controller = LatentSafetyController(forbidden_cosine_threshold=0.35)

    # Sensitive direction along Z axis [0, 0, 1]
    sensitive_dir = [0.0, 0.0, 1.0]
    # Latent vector with high component along sensitive dir [1.0, 0.0, 2.0]
    latent_vector = [1.0, 0.0, 2.0]

    clean_vector, metrics = controller.nullify_sensitive_subspace(latent_vector, sensitive_dir)

    assert metrics["action"] == "SUBSPACE_NULLIFIED"
    assert metrics["cosine_similarity"] > 0.35
    # The component along [0, 0, 1] should be exactly 0.0
    assert abs(clean_vector[2]) < 1e-6
    assert clean_vector[0] == 1.0
    assert clean_vector[1] == 0.0

    # Orthogonal latent vector [1.0, 1.0, 0.0] should PASS_CLEAN
    clean_vector2, metrics2 = controller.nullify_sensitive_subspace([1.0, 1.0, 0.0], sensitive_dir)
    assert metrics2["action"] == "PASS_CLEAN"
    assert clean_vector2 == [1.0, 1.0, 0.0]


def test_latent_safety_controller_cfg_annealing():
    """Validates 66% step latent L2 energy stabilization and CFG annealing."""
    controller = LatentSafetyController(max_l2_energy_threshold=4.5, default_cfg=7.5)

    total_steps = 30
    check_step = int(total_steps * 0.66)  # Step 19

    # Non-check step -> NOMINAL
    res_step10 = controller.compute_cfg_annealing(
        step_idx=10, total_steps=total_steps, latent_l2_energy=6.0
    )
    assert res_step10["status"] == "NOMINAL"
    assert res_step10["adjusted_cfg"] == 7.5

    # Check step with normal energy (3.2 <= 4.5) -> PASS_CLEAN
    res_normal = controller.compute_cfg_annealing(
        step_idx=check_step, total_steps=total_steps, latent_l2_energy=3.2
    )
    assert res_normal["status"] == "PASS_CLEAN"
    assert res_normal["adjusted_cfg"] == 7.5

    # Check step with high energy (6.0 > 4.5) -> CFG_ANNEALED_STABILIZED
    res_high = controller.compute_cfg_annealing(
        step_idx=check_step, total_steps=total_steps, latent_l2_energy=6.0
    )
    assert res_high["status"] == "CFG_ANNEALED_STABILIZED"
    # CFG should be annealed down: 7.5 * (4.5 / 6.0) = 5.62
    assert res_high["adjusted_cfg"] < 7.5
    assert abs(res_high["adjusted_cfg"] - 5.62) < 0.05

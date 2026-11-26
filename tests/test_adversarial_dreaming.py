"""
Unit Tests for PG-MOD-54 Adversarial Dreaming Engine.
Verifies Idle Gate, Red-Team Perturbation, 1.35x Damping, and 2-Pass ZDR.
Strictly Pure ASCII Compliant.
"""

import sys
from pathlib import Path

import pytest

# Add src directory to sys.path
_mod_src = (
    Path(__file__).resolve().parent.parent
    / "04_功能模組庫_Level2_Modules"
    / "adversarial_dreaming_engine"
    / "src"
)
if str(_mod_src) not in sys.path:
    sys.path.insert(0, str(_mod_src))

from adversarial_dreaming_engine import (  # noqa: E402
    AdversarialDreamingEngine,
    IdleGateViolationError,
    VramBreakerTrippedError,
)


def test_idle_gate_and_vram_protection():
    # Test idle gate rejection when VRAM is high
    engine_busy_vram = AdversarialDreamingEngine(current_vram_gb=18.5)
    with pytest.raises(IdleGateViolationError):
        perturb = engine_busy_vram.generate_red_team_perturbations("thermal_runaway")
        engine_busy_vram.run_cosmos_rollout(perturb)

    # Test idle gate rejection when host operator is active
    engine_active = AdversarialDreamingEngine(current_vram_gb=8.0)
    engine_active.is_idle = False
    with pytest.raises(IdleGateViolationError):
        perturb = engine_active.generate_red_team_perturbations("can_fd_jitter")
        engine_active.run_cosmos_rollout(perturb)

    # Test hard 50GB breaker
    engine_breaker = AdversarialDreamingEngine(current_vram_gb=5.0)
    with pytest.raises(VramBreakerTrippedError):
        engine_breaker.verify_vram_safety(51.2)


def test_red_team_perturbation_and_cosmos_rollout():
    engine = AdversarialDreamingEngine(current_vram_gb=6.5)
    perturb = engine.generate_red_team_perturbations("thermal_runaway")
    assert perturb["scenario"] == "motor_thermal_runaway"
    assert "current_surge_pct" in perturb

    res = engine.run_cosmos_rollout(perturb, steps=50)
    assert res["steps_completed"] == 50
    assert "duration_us" in res
    assert isinstance(res["instability_detected"], bool)


def test_135x_damping_distillation():
    engine = AdversarialDreamingEngine(current_vram_gb=7.0)
    # Inject thermal runaway which triggers state escalation > 2.5
    perturb = engine.generate_red_team_perturbations("thermal_runaway")
    res = engine.run_cosmos_rollout(perturb, steps=50)

    rule = engine.distill_damping_countermeasure(res)
    assert rule is not None
    assert rule["recommended_damping_scalar"] == 1.35
    assert "DREAM-RULE-" in rule["rule_id"]
    assert len(engine.distilled_rules) == 1


def test_2pass_zdr_purging():
    engine = AdversarialDreamingEngine(current_vram_gb=7.0)
    scratch_buf = bytearray(b"DREAMING_COUNTERFACTUAL_TRACE" * 50)
    receipt = engine.execute_2pass_zdr(scratch_buf)

    assert receipt["status"] == "PURGED"
    assert receipt["residual_bytes"] == 0
    assert receipt["residual_mb"] == 0.00
    assert receipt["passes_completed"] == 2
    assert receipt["worm_receipt"].startswith("WORM-MOD54-ZDR-")

    # Verify memory bytes are all 0x00
    for b in scratch_buf:
        assert b == 0x00

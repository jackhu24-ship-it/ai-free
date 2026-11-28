# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-48-HUMANOID-SAFETY-CAGE
5-Gate Unit & Closed-Loop Verification Suite
"""
import pytest
import sys
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.engine.safety_cage_engine import HumanoidSafetyCageEngine
from src.runner import HumanoidSafetyCageRunner

class TestHumanoidSafetyCageSuite:

    @pytest.fixture
    def engine(self):
        return HumanoidSafetyCageEngine(vram_limit_gb=50.0)

    def test_nominal_tracking_no_damping(self, engine):
        """Gate 1: Nominal gait tracking executes with latency <= 1.0ms and no damping."""
        telemetry = {
            "joint_torques": [20.0, -15.0, 30.0],
            "normal_force_n": 700.0,
            "tangential_force_n": 80.0, # ratio = 80/700 = 0.114 < 0.35
            "tilt_angle_deg": 3.0
        }
        res = engine.run_safety_cycle(telemetry)
        assert res["status"] == "PASS"
        assert res["damping_active"] is False
        assert res["damping_multiplier"] == 1.0
        assert res["action_override"] == "NOMINAL_TRACKING"
        assert res["within_1ms_budget"] is True
        print(f"  [+] Gate 1 PASS: Safety Cage Decision Latency = {res['latency_ms']:.4f}ms <= 1.0ms")

    def test_friction_cone_breach_triggers_damping(self, engine):
        """Gate 2: Slipping contact (F_tan / F_norm > 0.35) triggers 1.35x damping."""
        telemetry = {
            "joint_torques": [20.0, -15.0],
            "normal_force_n": 400.0,
            "tangential_force_n": 220.0, # ratio = 0.55 > 0.35 (slip hazard)
            "tilt_angle_deg": 5.0
        }
        res = engine.run_safety_cycle(telemetry)
        assert res["status"] == "PASS"
        assert res["damping_active"] is True
        assert res["damping_multiplier"] == 1.35
        assert res["action_override"] == "DAMPED_COMPLIANT_RECOVERY"

    def test_joint_torque_overlimit_triggers_damping(self, engine):
        """Gate 3: Dangerous joint torque spike (>= 140 Nm) triggers 1.35x damping."""
        telemetry = {
            "joint_torques": [30.0, 145.0, -20.0], # 145Nm exceeds 140Nm
            "normal_force_n": 650.0,
            "tangential_force_n": 90.0,
            "tilt_angle_deg": 4.0
        }
        res = engine.run_safety_cycle(telemetry)
        assert res["status"] == "PASS"
        assert res["damping_active"] is True
        assert res["damping_multiplier"] == 1.35

    def test_critical_tilt_triggers_fall_mitigation(self, engine):
        """Gate 4: Critical body tilt (> 35 deg) triggers fall mitigation fold pose."""
        telemetry = {
            "joint_torques": [20.0],
            "normal_force_n": 200.0,
            "tangential_force_n": 50.0,
            "tilt_angle_deg": 42.0 # Imminent fall
        }
        res = engine.run_safety_cycle(telemetry)
        assert res["status"] == "PASS"
        assert res["damping_active"] is True
        assert res["action_override"] == "FALL_MITIGATION_FOLD_POSE"

    def test_50gb_vram_meltdown_and_2pass_zdr(self, engine):
        """Gate 5: 52GB VRAM spike triggers ASIL-D Meltdown and 2-Pass ZDR (0.00MB)."""
        telemetry = {"injected_vram_gb": 52.0}
        res = engine.run_safety_cycle(telemetry)
        assert res["status"] == "ASIL_D_MELTDOWN"
        assert "E_STOP" in res["action"]
        assert res["vram_residual_mb"] == 0.0
        assert "WORM-MELTDOWN" in res["receipt"]

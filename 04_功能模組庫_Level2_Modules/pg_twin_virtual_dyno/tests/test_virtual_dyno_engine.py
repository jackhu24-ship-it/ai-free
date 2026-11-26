# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-SUB-TWIN-DYNO
5-Gate Unit & Closed-Loop Verification Suite
"""
import pytest
import sys
from pathlib import Path

# Add module root to sys.path
MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.engine.virtual_dyno_engine import VirtualDynoEngine
from src.runner import PgTwinVirtualDynoRunner

class TestVirtualDynoSuite:
    
    @pytest.fixture
    def engine(self):
        return VirtualDynoEngine(vram_limit_gb=50.0)

    def test_nominal_cruise_no_damping(self, engine):
        """Gate 1: Nominal high-friction cruise operates without damping."""
        telemetry = {
            "stgca_residual": 0.05,
            "wind_speed": 10.0,
            "cross_wind": 5.0,
            "friction_mu": 0.85,
            "base_speed_kmh": 80.0
        }
        res = engine.run_simulation_cycle(telemetry)
        assert res["status"] == "PASS"
        assert res["damping_active"] is False
        assert res["damping_multiplier"] == 1.0
        assert res["target_velocity_kmh"] == 80.0
        assert res["vram_residual_mb"] == 0.0

    def test_low_friction_triggers_135x_damping(self, engine):
        """Gate 2: Low friction (mu < 0.20, black ice) triggers 1.35x rigid damping."""
        telemetry = {
            "stgca_residual": 0.05,
            "wind_speed": 10.0,
            "cross_wind": 5.0,
            "friction_mu": 0.16,  # Low friction
            "base_speed_kmh": 80.0
        }
        res = engine.run_simulation_cycle(telemetry)
        assert res["status"] == "PASS"
        assert res["damping_active"] is True
        assert res["damping_multiplier"] == 1.35
        # Target velocity should be damped (80 / 1.35 approx 59.26)
        assert res["target_velocity_kmh"] < 80.0
        assert res["vram_residual_mb"] == 0.0

    def test_extreme_crosswind_triggers_damping(self, engine):
        """Gate 3: Severe crosswind (> 55 m/s) triggers 1.35x rigid damping."""
        telemetry = {
            "stgca_residual": 0.08,
            "wind_speed": 60.0,
            "cross_wind": 58.0,  # Extreme crosswind
            "friction_mu": 0.70,
            "base_speed_kmh": 90.0
        }
        res = engine.run_simulation_cycle(telemetry)
        assert res["status"] == "PASS"
        assert res["damping_active"] is True
        assert res["damping_multiplier"] == 1.35
        assert res["target_velocity_kmh"] < 90.0

    def test_divergent_residual_triggers_escape_brake(self, engine):
        """Gate 4: Divergent 4D residual (> 0.40) triggers escape emergency brake."""
        telemetry = {
            "stgca_residual": 0.45,  # Severe geometric anomaly
            "wind_speed": 20.0,
            "cross_wind": 15.0,
            "friction_mu": 0.75,
            "base_speed_kmh": 80.0
        }
        res = engine.run_simulation_cycle(telemetry)
        assert res["status"] == "PASS"
        assert res["escape_override"] is True
        assert res["target_velocity_kmh"] == 0.0 # Hard emergency brake

    def test_50gb_vram_meltdown_and_2pass_zdr(self, engine):
        """Gate 5: Injected 52GB VRAM spike triggers ASIL-D Meltdown and 0.00MB ZDR."""
        telemetry = {
            "injected_vram_gb": 52.0  # Causes breach over 50.0GB limit
        }
        res = engine.run_simulation_cycle(telemetry)
        assert res["status"] == "ASIL_D_MELTDOWN"
        assert "E_STOP" in res["action"]
        assert res["vram_residual_mb"] == 0.0
        assert "WORM-MELTDOWN" in res["receipt"]

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STAGE 1 FUNCTIONAL UNIT TEST SUITE
PHANTOM GRID :: BATTERY NEURAL PREDICTOR (pg-bms)
Task ID: TASK-PG-2026-019
"""

import os
import sys
import subprocess
import pytest
from pathlib import Path

# Add project root to sys.path
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from tools.phantom_grid_bms.phantom_grid_bms import (
    TheveninECM,
    ThermalRunawayGate,
    SOHNeuralPredictor,
    BatteryPack,
    generate_degradation_svg,
    DEFAULT_NOMINAL_CAPACITY_AH,
    DEFAULT_R0_BASE
)


def test_ecm_init_and_capacity():
    ecm = TheveninECM(nominal_capacity_ah=50.0, soh=0.90, initial_soc=0.80)
    assert ecm.actual_capacity_ah == pytest.approx(45.0, rel=1e-3)
    assert ecm.soc == 0.80


def test_ocv_from_soc_boundary():
    ocv_0 = TheveninECM.ocv_from_soc(0.0)
    ocv_1 = TheveninECM.ocv_from_soc(1.0)
    ocv_mid = TheveninECM.ocv_from_soc(0.5)

    assert ocv_0 == pytest.approx(3.00, abs=0.05)
    assert ocv_1 == pytest.approx(4.20, abs=0.05)
    assert ocv_0 < ocv_mid < ocv_1


def test_ecm_step_discharge():
    ecm = TheveninECM(nominal_capacity_ah=50.0, initial_soc=1.0)
    res = ecm.step(current_a=25.0, dt_s=10.0)  # 25A discharge for 10s

    assert res["soc"] < 1.0
    assert res["v_t"] < res["ocv"]  # Terminal voltage drops under discharge
    assert res["v_p"] > 0.0         # Polarization voltage develops
    assert res["p_loss_w"] > 0.0


def test_ecm_step_charge():
    ecm = TheveninECM(nominal_capacity_ah=50.0, initial_soc=0.50)
    res = ecm.step(current_a=-25.0, dt_s=10.0)  # 25A charge for 10s

    assert res["soc"] > 0.50
    assert res["v_t"] > res["ocv"]  # Terminal voltage rises during charge


def test_temperature_effect_on_r0():
    ecm_warm = TheveninECM(temp_c=25.0)
    ecm_cold = TheveninECM(temp_c=-10.0)

    # Cold battery should exhibit higher internal resistance
    assert ecm_cold.get_effective_r0() > ecm_warm.get_effective_r0()


def test_soh_degradation_effect_on_r0():
    ecm_fresh = TheveninECM(soh=1.0)
    ecm_degraded = TheveninECM(soh=0.80)

    # Degraded battery should exhibit higher internal resistance
    assert ecm_degraded.get_effective_r0() > ecm_fresh.get_effective_r0()


def test_thermal_runaway_rate_trip():
    gate = ThermalRunawayGate(rate_limit_c_per_s=1.5)
    # Sample 1: t=0, T=30°C
    r1 = gate.record_temperature(0.0, 30.0)
    assert not r1["tripped"]
    assert r1["contactor_state"] == "CLOSED_ENERGIZED"

    # Sample 2: t=1, T=32.0°C -> dT/dt = 2.0°C/s > 1.5°C/s
    r2 = gate.record_temperature(1.0, 32.0)
    assert r2["tripped"]
    assert r2["contactor_state"] == "OPEN_DISCONNECTED"
    assert "THERMAL_RUNAWAY_SURGE" in r2["trip_reason"]


def test_thermal_runaway_hard_limit_trip():
    gate = ThermalRunawayGate(hard_temp_limit_c=60.0)
    # Slow temperature rise up to 61°C
    gate.record_temperature(0.0, 50.0)
    r = gate.record_temperature(10.0, 61.0)  # dT/dt is only 1.1°C/s, but T > 60°C
    assert r["tripped"]
    assert r["contactor_state"] == "OPEN_DISCONNECTED"
    assert "OVERTEMP_HARD_LIMIT" in r["trip_reason"]


def test_thermal_runaway_reset():
    gate = ThermalRunawayGate()
    gate.record_temperature(0.0, 65.0)
    assert gate.tripped

    gate.reset_trip()
    assert not gate.tripped
    assert gate.trip_reason == "NORMAL"


def test_soh_neural_predictor_curve():
    soh_0 = SOHNeuralPredictor.predict_soh(0)
    soh_500 = SOHNeuralPredictor.predict_soh(500)
    soh_1000 = SOHNeuralPredictor.predict_soh(1000)

    assert soh_0 == 1.0
    assert 0.90 < soh_500 < 0.97
    assert 0.75 < soh_1000 < 0.85
    assert soh_0 > soh_500 > soh_1000


def test_rul_prediction():
    rul_fresh = SOHNeuralPredictor.predict_rul_cycles(1.0)
    rul_aged = SOHNeuralPredictor.predict_rul_cycles(0.85)
    rul_eol = SOHNeuralPredictor.predict_rul_cycles(0.79)

    assert rul_fresh > rul_aged > 0
    assert rul_eol == 0  # Reached or passed EOL


def test_battery_pack_aggregation():
    pack = BatteryPack(num_cells=16, nominal_ah=50.0, avg_soh=0.95)
    assert len(pack.cells) == 16

    res = pack.step(current_a=20.0, dt_s=1.0)
    assert res["pack_voltage"] == pytest.approx(sum(res["cell_voltages"]), rel=1e-3)
    assert res["pack_voltage"] > 50.0  # 16 cells in series ~50-65V
    assert res["min_v"] <= res["max_v"]
    assert res["delta_v"] >= 0.0


def test_battery_pack_balance_warning():
    pack = BatteryPack(num_cells=4)
    # Artificially modify cell SOC to induce delta-V
    pack.cells[0].soc = 0.99
    pack.cells[1].soc = 0.80
    pack.cells[2].soc = 0.50
    pack.cells[3].soc = 0.20

    res = pack.step(current_a=5.0, dt_s=1.0)
    assert res["delta_v"] > 0.050
    assert res["balance_status"] in ["PASSIVE_BALANCING_REQUIRED", "CRITICAL_IMBALANCE_WARNING"]


def test_generate_degradation_svg(tmp_path):
    svg_file = tmp_path / "test_degradation.svg"
    out = generate_degradation_svg(str(svg_file))

    assert os.path.exists(out)
    content = Path(out).read_text(encoding="utf-8")
    assert "<svg" in content
    assert "PHANTOM GRID :: BATTERY NEURAL PREDICTOR" in content
    assert "16-CELL SERIES PACK" in content
    assert "THERMAL RUNAWAY GATE" in content


def test_cli_execution():
    cmd = [sys.executable, "-X", "utf8", str(SCRIPT_DIR / "phantom_grid_bms.py"), "info"]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
    assert "PHANTOM GRID :: BATTERY NEURAL PREDICTOR (pg-bms)" in proc.stdout

    cmd_sim = [sys.executable, "-X", "utf8", str(SCRIPT_DIR / "phantom_grid_bms.py"), "simulate", "--cycles", "200"]
    proc_sim = subprocess.run(cmd_sim, capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
    assert "[SIMULATE]" in proc_sim.stdout

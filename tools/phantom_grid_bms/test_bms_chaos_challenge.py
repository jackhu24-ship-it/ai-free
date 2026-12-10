#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STAGE 2 MANDATORY CHAOS QUENCHING TEST SUITE (RULE 26)
PHANTOM GRID :: BATTERY NEURAL PREDICTOR (pg-bms)
Task ID: TASK-PG-2026-019
"""

import sys
import math
import time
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
    EOL_SOH_THRESHOLD
)


def test_chaos_arctic_deep_freeze():
    """Torture test: -50°C extreme arctic freezing."""
    ecm = TheveninECM(temp_c=-50.0)
    r0 = ecm.get_effective_r0()
    assert r0 > 0.0
    assert not math.isnan(r0)
    assert not math.isinf(r0)
    # Step under freezing conditions
    res = ecm.step(current_a=10.0, dt_s=1.0)
    assert res["v_t"] < 4.2
    assert not math.isnan(res["v_t"])


def test_chaos_death_valley_superheat():
    """Torture test: +85°C extreme heat spike."""
    gate = ThermalRunawayGate()
    res = gate.record_temperature(0.0, 85.0)
    assert res["tripped"]
    assert res["contactor_state"] == "OPEN_DISCONNECTED"
    assert "OVERTEMP" in res["trip_reason"]


def test_chaos_pulsed_current_short_circuit():
    """Torture test: 1,000A direct short circuit pulse."""
    ecm = TheveninECM()
    res = ecm.step(current_a=1000.0, dt_s=0.1)
    assert not math.isnan(res["v_t"])
    assert res["p_loss_w"] > 10000.0  # Massive Joule dissipation


def test_chaos_zero_capacity_defense():
    """Torture test: Zero or negative capacity input defense."""
    ecm_zero = TheveninECM(nominal_capacity_ah=0.0)
    assert ecm_zero.nominal_capacity_ah >= 0.1
    res = ecm_zero.step(current_a=5.0, dt_s=1.0)
    assert not math.isnan(res["soc"])


def test_chaos_thermal_runaway_jitter():
    """Torture test: Rapid micro-second temperature rise spike."""
    gate = ThermalRunawayGate(rate_limit_c_per_s=1.5)
    t = 0.0
    gate.record_temperature(t, 25.0)
    # 0.1 second later, temp jumps by 0.5°C -> dT/dt = 5.0°C/s!
    res = gate.record_temperature(t + 0.1, 25.5)
    assert res["tripped"]
    assert "THERMAL_RUNAWAY_SURGE" in res["trip_reason"]


def test_chaos_negative_time_step():
    """Torture test: Invalid dt_s <= 0 passed into step."""
    ecm = TheveninECM()
    res = ecm.step(current_a=10.0, dt_s=-5.0)
    assert not math.isnan(res["v_t"])
    assert res["soc"] <= 1.0


def test_chaos_extreme_overcharge():
    """Torture test: Continuous heavy negative current (overcharge)."""
    ecm = TheveninECM(initial_soc=1.0)
    # Charge with 50A for 100 seconds
    res = ecm.step(current_a=-50.0, dt_s=100.0)
    assert res["soc"] <= 1.0  # Must be clamped, cannot exceed 1.0
    assert not math.isnan(res["v_t"])


def test_chaos_extreme_deep_discharge():
    """Torture test: Continuous heavy positive current (deep discharge to empty)."""
    ecm = TheveninECM(initial_soc=0.01)
    # Discharge with 100A for 500 seconds
    res = ecm.step(current_a=100.0, dt_s=500.0)
    assert res["soc"] >= 0.0  # Clamped at 0.0
    assert not math.isnan(res["v_t"])


def test_chaos_pack_severe_cell_failure():
    """Torture test: One dead shorted cell in series pack."""
    pack = BatteryPack(num_cells=16)
    # Cell 7 suffered internal short and dropped to 2.2V
    pack.cells[6].soc = 0.0
    res = pack.step(current_a=10.0, dt_s=1.0)
    assert res["delta_v"] >= 0.150
    assert res["balance_status"] == "CRITICAL_IMBALANCE_WARNING"


def test_chaos_high_frequency_duty_cycle():
    """Torture test: 10,000 rapid 100Hz micro-cycles execution speed and numerical stability."""
    ecm = TheveninECM()
    t_start = time.perf_counter()
    for _ in range(10000):
        ecm.step(current_a=15.0, dt_s=0.01)
    t_elapsed = time.perf_counter() - t_start
    assert t_elapsed < 0.50  # Must process 10,000 steps in < 500ms
    assert not math.isnan(ecm.soc)
    assert not math.isnan(ecm.v_p)

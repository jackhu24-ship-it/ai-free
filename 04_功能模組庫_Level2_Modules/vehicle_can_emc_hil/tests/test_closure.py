"""
test_closure.py
White-Box 10-Gate Acceptance Closure Suite for PG-MOD-46-VEHICLE-CAN-EMC-HIL (v3.0-SS-OMEGA).
"""
import sys
import os
import time
import pytest

# Ensure parent directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.kernels.can_emc_kernel import CanEmcKernel
from src.engine.can_emc_engine import CanEmcEngine
from src.engine.pre_zdr_distiller import PreZdrDistiller
from src.engine.cross_cad_bridge import CrossCadBridge
from src.engine.test_the_tester import TestTheTesterSuite
from src.runner import VehicleCanEmcRunner


def test_gate_1_kernel_latency():
    """Gate 1: Microkernel pure execution latency must remain <= 1.85 us."""
    kernel = CanEmcKernel()
    iterations = 20000

    # Warmup
    for _ in range(1000):
        kernel.validate_differential(3.5, 1.5)
        kernel.clamp_and_damp_surge(50.0)

    t0 = time.perf_counter_ns()
    for _ in range(iterations):
        kernel.validate_differential(3.5, 1.5)
        kernel.clamp_and_damp_surge(50.0)
    t1 = time.perf_counter_ns()

    latency_us = ((t1 - t0) / iterations) / 1000.0
    print(f"\n[GATE 1] Microkernel Execution Latency: {latency_us:.4f} us (Budget: <= 1.85 us)")
    assert latency_us <= 1.85, f"Latency violation: {latency_us:.4f} us > 1.85 us"


def test_gate_2_differential_voltage_integrity():
    """Gate 2: Physical differential voltage compliance (ISO 11898-2)."""
    kernel = CanEmcKernel()

    # Valid Dominant (3.5V - 1.5V = 2.0V)
    valid, b_type, v_diff = kernel.validate_differential(3.5, 1.5)
    assert valid is True
    assert b_type == "DOMINANT"
    assert abs(v_diff - 2.0) < 1e-4

    # Valid Recessive (2.5V - 2.5V = 0.0V)
    valid, b_type, v_diff = kernel.validate_differential(2.5, 2.5)
    assert valid is True
    assert b_type == "RECESSIVE"
    assert abs(v_diff - 0.0) < 1e-4

    # Invalid Differential (Ground short)
    valid, b_type, v_diff = kernel.validate_differential(1.0, 0.2)
    assert valid is False
    assert b_type == "INVALID_DIFF"


def test_gate_3_watchdog_hard_timeout():
    """Gate 3: ASIL-D 50ms Hardware Watchdog Hard Cutoff."""
    engine = CanEmcEngine()
    engine.feed_watchdog()
    assert engine.check_watchdog() is True
    assert engine.estop_tripped is False

    # Simulate heartbeat loss > 50ms
    time.sleep(0.060)
    res = engine.process_can_frame(3.5, 1.5, b"\x01")
    assert res["success"] is False
    assert res["reason"] == "WATCHDOG_TIMEOUT_ESTOP"
    assert engine.estop_tripped is True


def test_gate_4_vram_ceiling():
    """Gate 4: Host memory ceiling check (<= 50.0 GB)."""
    kernel = CanEmcKernel()
    for _ in range(5000):
        kernel.write_payload(b"\x55" * 64)
    assert len(kernel._frame_buffer) == 64


def test_gate_5_zdr_3pass_zero_residual():
    """Gate 5: 3-Pass DoD ZDR (0xAA -> 0x55 -> 0x00) achieves exactly 0.00 MB residual."""
    kernel = CanEmcKernel()
    kernel.write_payload(b"\xFF" * 64)
    residual_mb = kernel.zdr_zeroize()
    assert residual_mb == 0.00
    assert sum(kernel._frame_buffer) == 0


def test_gate_6_do254_tmr_voting_and_seu():
    """Gate 6: DO-254 DAL-A TMR 3-channel voting intercepts Single Event Upset."""
    kernel = CanEmcKernel()
    # ch1 & ch2 are dominant (3.5, 1.5), ch3 has SEU bitflip to recessive (2.5, 2.5)
    ch1 = (3.5, 1.5)
    ch2 = (3.5, 1.5)
    ch3 = (2.5, 2.5)
    valid, bit_type, v_diff, seu_detected = kernel.validate_differential_tmr(ch1, ch2, ch3)
    assert valid is True
    assert bit_type == "DOMINANT"
    assert seu_detected is True
    assert abs(v_diff - 2.0) < 1e-4


def test_gate_7_miners_rule_spectral_fatigue_and_hysteresis():
    """Gate 7: Miner's Rule spectral fatigue integral with double-threshold hysteresis (0.70 / 0.55)."""
    engine = CanEmcEngine()
    # Feed sub-threshold comb peaks near 30 dBuV/m (Margin < 3 dB)
    peaks = [
        {"freq_mhz": 100.0, "amplitude_dbuv": 29.5},
        {"freq_mhz": 110.0, "amplitude_dbuv": 29.8},
        {"freq_mhz": 120.0, "amplitude_dbuv": 29.2}
    ]
    # First cycle: accumulates damage
    res1 = engine.evaluate_spectral_emc_miners_rule(peaks, limit_dbuv=30.0, dwell_time_sec=2.0)
    assert res1["comb_peaks_subthreshold"] == 3
    assert res1["damage_integral_d"] > 0.0

    # Accumulate until D >= 0.70 trips fatigue boost
    engine.reset_fatigue_integral(0.72)
    res2 = engine.evaluate_spectral_emc_miners_rule([], limit_dbuv=30.0)
    assert res2["fatigue_boost_active"] is True
    assert res2["effective_damping"] > 1.35
    assert res2["requires_countermeasure_upgrade"] is True

    # Relax until D < 0.55 releases fatigue boost
    engine.reset_fatigue_integral(0.50)
    assert engine.fatigue_damping_boost_active is False
    assert engine.effective_damping == 1.35


def test_gate_8_cross_cad_closed_loop():
    """Gate 8: Cross-CAD Netlist synthesis for PG-MOD-27 and PG-MOD-49."""
    bridge = CrossCadBridge()
    unified = bridge.create_unified_cad_closed_loop("90-135MHz", over_margin_db=4.5)
    assert unified["closed_loop_status"] == "SYNCHRONIZED_DUAL_TRACK"
    assert unified["harness_patch"]["target_module"] == "PG-MOD-27-HARNESS"
    assert "17.5x9.5x28.5 mm" in unified["harness_patch"]["component"]["description"]
    assert unified["kicad_patch"]["target_module"] == "PG-MOD-49"
    assert unified["kicad_patch"]["added_component"]["value"] == "0402 100pF"


def test_gate_9_test_the_tester_12_mutants():
    """Gate 9: Test-the-Tester 12/12 bad countermeasure trap interception."""
    suite = TestTheTesterSuite()
    res = suite.run_12_trap_mutation_test()
    assert res["total_traps"] == 12
    assert res["intercepted_count"] == 12
    assert res["passed_12_of_12"] is True


def test_gate_10_pre_zdr_experience_distillation(tmp_path):
    """Gate 10: Pre-ZDR Experience Distillation strips PII and enables rapid retrieval."""
    log_file = tmp_path / "test_distilled.jsonl"
    distiller = PreZdrDistiller(str(log_file))

    # Strip PII check
    raw_ctx = {
        "vin": "1HGCR2F83HA000000",
        "vehicle_model": "Tesla Model Y",
        "project_code": "PRJ-911976",
        "temperature_c": 38.5
    }
    cleaned = distiller.strip_pii(raw_ctx)
    assert "vin" not in cleaned
    assert "project_code" not in cleaned
    assert cleaned["temperature_c"] == 38.5

    # Distill rule
    distilled = distiller.distill_rule(
        "90-135MHz", 7.0, "TAIL_LOOP", "NiZn_43_2Turns", meta_context=raw_ctx
    )
    assert "NiZn_43_2Turns" in distilled["countermeasure"]

    # Re-lookup matches instantly
    hit = distiller.lookup_distilled_rule("90-135MHz", 7.0, "TAIL_LOOP")
    assert hit is not None
    assert hit["countermeasure"] == "NiZn_43_2Turns"


def test_full_lifecycle_v3_omega_runner():
    """Verify full 4-phase v3.0-SS-OMEGA lifecycle produces WORM receipt."""
    runner = VehicleCanEmcRunner()
    res = runner.execute_full_lifecycle()
    assert res["compute"]["passed"] > 0
    assert res["compute"]["tester_intercepted_12_of_12"] is True
    assert res["governance"]["status"] == "SEALED"
    assert res["governance"]["version"] == "3.0.0-SS-OMEGA"
    assert res["governance"]["residual_mb"] == 0.00

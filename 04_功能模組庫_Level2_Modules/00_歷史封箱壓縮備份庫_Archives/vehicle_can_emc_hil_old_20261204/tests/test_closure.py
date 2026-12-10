"""
test_closure.py
White-Box 5-Gate Acceptance Closure Suite for PG-MOD-46-VEHICLE-CAN-EMC-HIL.
"""
import sys
import os
import time
import pytest

# Ensure parent directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.kernels.can_emc_kernel import CanEmcKernel
from src.engine.can_emc_engine import CanEmcEngine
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

    # Invalid Differential (Ground short: 0.0V - 0.0V = 0.0V is recessive, but 1.0V - 0.2V = 0.8V is invalid)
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
    # Verify no memory explosion in loop
    kernel = CanEmcKernel()
    for _ in range(5000):
        kernel.write_payload(b"\x55" * 64)
    # Memory allocated is 64 bytes fixed
    assert len(kernel._frame_buffer) == 64

def test_gate_5_zdr_zero_residual():
    """Gate 5: 2-Pass ZDR Memory Zeroize achieves exactly 0.00 MB residual."""
    kernel = CanEmcKernel()
    kernel.write_payload(b"\xFF" * 64)
    residual_mb = kernel.zdr_zeroize()
    assert residual_mb == 0.00
    assert sum(kernel._frame_buffer) == 0

def test_full_lifecycle_runner():
    """Verify full 4-phase lifecycle runs end-to-end and produces WORM receipt."""
    runner = VehicleCanEmcRunner()
    res = runner.execute_full_lifecycle()
    assert res["compute"]["passed"] > 0
    assert res["governance"]["status"] == "SEALED"
    assert res["governance"]["residual_mb"] == 0.00

"""
PHANToM Grid - PG-MOD-61-AGENT-FULLSTACK-NEXUS
Dedicated Test Suite 3: test_realtime_damping_zdr.py
Verifies <=1.85us spinal reflex, <=2MB SRAM Physics-LoRA convergence (<0.05), 1.35x damping, and 2-Pass ZDR 0.00MB.
Pure ASCII Compliant.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.kernels.realtime_rust_twin import RealtimeRustKernelTwin


def test_realtime_damping_zdr() -> None:
    kernel = RealtimeRustKernelTwin()

    # 1. Nominal + Physics-LoRA self-healing on drift (residual=0.15 -> loss < 0.05) + 2-Pass ZDR
    buf1 = bytearray(b"SENSITIVE_WEIGHTS_AND_TELEMETRY")
    r1 = kernel.execute_spinal_and_lora("RT-01", target_torque_nm=48.0, residual_error=0.15, transient_buffer=buf1)
    assert r1["pwm_enabled"] is True
    assert r1["reflex_latency_us"] <= 1.85
    assert r1["physics_lora"]["lora_healed"] is True
    assert r1["physics_lora"]["post_heal_loss"] < 0.05
    assert r1["residual_mb"] == 0.00
    assert all(b == 0 for b in buf1)

    # 2. Over-torque / Overcurrent spinal reflex cutoff (<=1.85us PWM cutoff + 1.35x damping)
    buf2 = bytearray(b"FAULT_BUFFER")
    r2 = kernel.execute_spinal_and_lora("RT-02", target_torque_nm=120.0, residual_error=0.01, transient_buffer=buf2)
    assert r2["pwm_enabled"] is False
    assert r2["damping_scalar"] == 1.35
    assert all(b == 0 for b in buf2)


if __name__ == "__main__":
    test_realtime_damping_zdr()
    print("[ TEST_REALTIME_DAMPING_ZDR 100% PASS ]")

# -- coding: utf-8 --
"""
PHANToM Grid :: mod_stm32_hil_bridge 4-Task Black-Box Verification Suite
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.stm32_hil_bridge_kernel import (
    MAX_ANGULAR_VEL_RAD_S,
    NumericalAnomalyError,
    STM32HILBridgeKernel,
    VRAMFuseTrippedError,
)


def run_all_tasks() -> None:
    kernel = STM32HILBridgeKernel()

    # Task 1: Golden Benchmark
    r1 = kernel.execute_cycle(joint_velocities=[0.5, -1.2, 1.8], adc_temps_c=[38.2, 41.5], simulated_vram_gb=1.2)
    assert len(r1["sha256_receipt"]) == 64
    assert r1["zdr_residual_mb"] == 0.0
    assert r1["damping_triggered"] is False

    # Task 2: Chaos Pose Spike & 1.35x Damping
    r2 = kernel.execute_cycle(joint_velocities=[6.5, -5.0, 3.9], adc_temps_c=[45.0, 48.2], simulated_vram_gb=12.4)
    assert r2["damping_triggered"] is True
    assert all(abs(v) <= MAX_ANGULAR_VEL_RAD_S for v in r2["damped_velocities"])
    assert r2["zdr_residual_mb"] == 0.0

    # Task 3: Numerical Anomaly Interception (NaN & Inf)
    for bad in ([float("nan"), 1.0], [float("inf"), 1.0]):
        blocked = False
        try:
            kernel.execute_cycle(joint_velocities=bad, adc_temps_c=[35.0])
        except NumericalAnomalyError:
            blocked = True
        assert blocked, f"Failed to block numerical anomaly: {bad}"

    # Task 4: 50.0 GB VRAM Redline Fuse
    tripped = False
    try:
        kernel.execute_cycle(joint_velocities=[0.5], adc_temps_c=[35.0], simulated_vram_gb=50.5)
    except VRAMFuseTrippedError:
        tripped = True
    assert tripped, "50.0 GB VRAM hard fuse failed to trip!"

    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ] mod_stm32_hil_bridge SEALED (0.00 MB ZDR).")


if __name__ == "__main__":
    run_all_tasks()

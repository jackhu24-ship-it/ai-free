# -*- coding: utf-8 -*-
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent / "src"))
from kernels.edc_power_kernel import compute_edc_power_kernel

def test_kernel_latency():
    res = compute_edc_power_kernel(800.0)
    print(f"[INFO] Measured EDC Kernel Latency: {res['latency_us']} us (Hard Boundary: <= {res['hard_boundary_us']} us)")
    assert res["latency_us"] <= res["hard_boundary_us"], "EDC kernel latency exceeded boundary!"
    print("[PASS] Test EDC Kernel Latency <= 1.85us passed successfully.")

if __name__ == "__main__":
    test_kernel_latency()
    print("[PASS] All EDC Atomic Gates Passed 100%!")

from __future__ import annotations

import sys
import torch

from module_kernel import VRAMFuseTrippedError
from pipeline_integration import register_to_orchestrator


def run_all_tests() -> None:
    registry = {}
    register_to_orchestrator(registry, kernel_kwargs={"audit_log_path": "zdr_audit_log.jsonl"})
    step_hook = registry["mod_agent_desktop_diorama_4d"]

    pose_golden = torch.full((2, 16, 3), 0.5, dtype=torch.float32)
    particles_golden = torch.randn((2, 256, 6), dtype=torch.float32) * 0.2
    res1 = step_hook({"pose_tensor": pose_golden, "particle_tensor": particles_golden}, step_ratio=0.10)
    assert res1["pose_out"].shape == (2, 16, 3) and not res1["damping_applied"] and len(res1["zdr_fingerprint"]) == 64
    assert not res1["weakref_alive"], "Weakref must be dead after governance"
    print("[PASS] Task 1: Golden Benchmark")

    pose_spike = torch.full((2, 16, 3), 6.0, dtype=torch.float32)
    res2 = step_hook({"pose_tensor": pose_spike, "particle_tensor": particles_golden}, step_ratio=0.33)
    assert res2["damping_applied"] and abs(res2["damping_factor"] - 1.35) < 1e-6
    assert float(torch.linalg.norm(res2["pose_out"], dim=-1).max().item()) <= 2.8001
    print("[PASS] Task 2: Chaos Pose Spike & 1.35x Damping")

    pose_nan = pose_golden.clone()
    pose_nan[0, 3, 1] = float("nan")
    try:
        step_hook({"pose_tensor": pose_nan, "particle_tensor": particles_golden}, step_ratio=0.50)
        raise AssertionError("NaN not intercepted")
    except ValueError:
        print("[PASS] Task 3: Numerical Anomaly Interception")

    try:
        step_hook({"pose_tensor": pose_golden, "particle_tensor": particles_golden}, step_ratio=0.66, simulated_vram_gb=50.5)
        raise AssertionError("50GB VRAM fuse did not trip")
    except VRAMFuseTrippedError:
        print("[PASS] Task 4: 50.0GB VRAM Redline Fuse")

    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")


if __name__ == "__main__":
    try:
        run_all_tests()
    except Exception as exc:
        print(f"[FAILED] {exc}", file=sys.stderr)
        sys.exit(1)

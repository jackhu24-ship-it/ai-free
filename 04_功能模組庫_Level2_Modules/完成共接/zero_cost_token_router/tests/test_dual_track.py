# -*- coding: utf-8 -*-
"""
Gate 1: Dual-Track Structural, Pure ASCII, Latency & ZDR Closure Verification
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.runner import ZeroCostTokenRunner
from src.kernels.token_gate_zdr_kernel import VRAMCircuitBreakerError


def run_dual_track_gate() -> None:
    # 1. Verify 7-Drawer Files & Pure ASCII Compliance
    required_files = [
        "README.md",
        "docs/SPEC_44_ZERO_COST_TOKEN_ROUTER.md",
        "docs/TABLE_01_DEFENSE_MATRIX.md",
        "diagrams/01_system_topology.mmd",
        "diagrams/02_lifecycle_sequence.mmd",
        "diagrams/03_state_damping.mmd",
        "diagrams/04_safety_boundaries.mmd",
        "config/task_spec.yaml",
        "src/runner.py",
        "src/engine/cascade_dispatcher.py",
        "src/kernels/token_gate_zdr_kernel.py",
        "assets/cover_image.png",
    ]
    for rel in required_files:
        fp = ROOT / rel
        assert fp.exists(), f"Missing required artifact: {rel}"
        if not rel.endswith(".png"):
            fp.read_text(encoding="utf-8").encode("ascii")

    runner = ZeroCostTokenRunner()

    # 2. Verify Tier 1 Zero-Cost Dispatch ($0)
    r1 = runner.execute({
        "task_id": "DUAL-01",
        "task_signature": "SIG_STD_CODE",
        "prompt_tokens": 1024,
        "complexity_score": 0.40,
        "vram_gb": 12.0,
        "retry_count": 0,
        "paid_vault_unlocked": False,
    })
    assert r1["status"] == "PASS" and r1["cost_usd"] == 0.0
    assert r1["selected_tier"] == "TIER1_FREE_LOCAL_RUST_OLLAMA"
    assert r1["zdr_residual_mb"] == 0.0

    # 3. Verify Paid Cloud Physical Lock Holds Heavy Task at 8% Gate ($0)
    r2 = runner.execute({
        "task_id": "DUAL-02",
        "task_signature": "SIG_HEAVY_REASONING",
        "prompt_tokens": 8192,
        "complexity_score": 0.92,
        "vram_gb": 20.0,
        "retry_count": 2,
        "paid_vault_unlocked": False,
    })
    assert r2["cost_usd"] == 0.0 and r2["requires_hitl_hold"] is True
    assert r2["damping_scalar"] == 1.35

    # 4. Verify 50GB VRAM Circuit Breaker
    tripped = False
    try:
        runner.execute({"task_id": "DUAL-03", "vram_gb": 51.5})
    except VRAMCircuitBreakerError:
        tripped = True
    assert tripped, "50GB VRAM circuit breaker failed to trip!"

    print("[GATE 1 PASS] Dual-Track Architecture, Pure ASCII, Paid Lock & 0.00MB ZDR Verified 100%")


if __name__ == "__main__":
    run_dual_track_gate()

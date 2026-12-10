# -*- coding: utf-8 -*-
"""
Gate 2: 1,000-Cycle Black-Box Golden Path & Chaos Stress Verification
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.runner import ZeroCostTokenRunner
from src.kernels.token_gate_zdr_kernel import VRAMCircuitBreakerError, TokenIngressValidationError


def run_blackbox_stress() -> None:
    runner = ZeroCostTokenRunner()

    # Scenario A: 700 Golden Zero-Cost Cycles ($0 Total Spend)
    total_cost = 0.0
    for i in range(700):
        res = runner.execute({
            "task_id": f"GOLD-{i}",
            "task_signature": f"SIG_{i % 25}",
            "prompt_tokens": 512 + (i % 2048),
            "complexity_score": 0.30,
            "vram_gb": 14.0,
            "retry_count": 1 if (i % 10 == 0) else 0,
            "paid_vault_unlocked": False,
        })
        assert res["status"] == "PASS" and res["zdr_residual_mb"] == 0.0
        total_cost += res["cost_usd"]
    assert total_cost == 0.0, f"Expected $0.00 cost on golden cycles, got {total_cost}"
    print("[TASK 1/4 PASS] 700/700 Golden Zero-Cost Cascade Cycles ($0.00 Spend)")

    # Scenario B1: 100 Chaos Cycles - Paid Vault Locked Under Heavy Surge (0 Leak)
    for i in range(100):
        res = runner.execute({
            "task_id": f"LOCK-{i}",
            "task_signature": f"HEAVY_LOCKED_{i}",
            "prompt_tokens": 12000,
            "complexity_score": 0.95,
            "vram_gb": 48.5,
            "retry_count": 3,
            "paid_vault_unlocked": False,
        })
        assert res["cost_usd"] == 0.0 and res["requires_hitl_hold"] is True and res["damping"] == 1.35
    print("[TASK 2/4 PASS] 100/100 Locked-Vault Surge Cycles Blocked at $0.00 + 1.35x Damping")

    # Scenario B2: 100 Chaos Cycles - Controlled Paid Escalation + Reverse Skill Distillation
    for i in range(50):
        sig = f"DISTILL_TARGET_{i}"
        r_paid = runner.execute({
            "task_id": f"PAID-{i}",
            "task_signature": sig,
            "prompt_tokens": 9000,
            "complexity_score": 0.91,
            "vram_gb": 22.0,
            "retry_count": 2,
            "paid_vault_unlocked": True,
            "paid_ttl_remaining_sec": 1200.0,
        })
        assert r_paid["selected_tier"] == "TIER3_PAID_CLOUD_CONTROLLED"
        # Next run with same signature MUST hit Tier 1 Distilled Cache at $0 even after relock!
        r_cached = runner.execute({
            "task_id": f"CACHED-{i}",
            "task_signature": sig,
            "prompt_tokens": 9000,
            "complexity_score": 0.91,
            "vram_gb": 22.0,
            "retry_count": 2,
            "paid_vault_unlocked": False,
        })
        assert r_cached["selected_tier"] == "TIER1_DISTILLED_CACHE_HIT" and r_cached["cost_usd"] == 0.0
    print("[TASK 3/4 PASS] 100/100 Controlled Paid Escalation & Reverse Skill Distillation ($0 Repeat)")

    # Scenario B3: 100 Chaos Cycles - 50GB VRAM Spike & Poisoned Token Ingress
    for i in range(100):
        tripped = False
        try:
            if i % 2 == 0:
                runner.execute({"task_id": f"VRAM-{i}", "vram_gb": 50.5 + (i * 0.1)})
            else:
                runner.execute({"task_id": f"POISON-{i}", "prompt_tokens": -99})
        except (VRAMCircuitBreakerError, TokenIngressValidationError):
            tripped = True
        assert tripped
    print("[TASK 4/4 PASS] 100/100 VRAM 50GB Circuit Breaker & Poisoned Ingress Interceptions")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")


if __name__ == "__main__":
    run_blackbox_stress()

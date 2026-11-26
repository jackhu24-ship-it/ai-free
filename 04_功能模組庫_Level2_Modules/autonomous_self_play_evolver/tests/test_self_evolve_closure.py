#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Step 3 Atomic Gate Closure Suite for PG-MOD-29-SELF-EVOLVE
Verifies 4 Mandatory Sovereign Gates:
  Gate 1: SRAM GRPO Advantage Kernel Latency <= 1.85 us (after 50-iter warmup)
  Gate 2: Self-Play Evolution Skill Convergence & 1.35x Drift Damping Clamping
  Gate 3: 50.0 GB VRAM Hard Meltdown Physical E-STOP Interception
  Gate 4: 2-Pass ZDR Physical Wipe (0xAA -> 0x00) with 0.0000 MB Residual
"""
import sys
from pathlib import Path
import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.runner import AutonomousSelfPlayRunner
from src.engine.self_play_evolver_engine import SelfPlayEvolverEngine


def main() -> int:
    print("=" * 72)
    print(f"  [STEP 3 GATE CLOSURE] Auditing PG-MOD-29-SELF-EVOLVE Four Atomic Gates")
    print("=" * 72)

    runner = AutonomousSelfPlayRunner(seed=42)
    session = runner.run_evolution_session(rounds=10, rollouts_per_round=8, vram_gb=6.2)

    # Gate 1: Latency <= 1.85 us
    lat_us = session["sram_kernel_latency_us"]
    assert lat_us <= 1.85, f"[GATE 1 FAIL] Latency {lat_us} us > 1.85 us"
    print(f"  [PASS] Gate 1 (SRAM GRPO Kernel Latency) : {lat_us:.4f} us <= 1.85 us")

    # Gate 2: Skill Convergence & 1.35x Damping
    assert session["final_skill_level"] > session["initial_skill_level"], "[GATE 2 FAIL] Skill did not improve!"
    eng = SelfPlayEvolverEngine(seed=7)
    t = eng.propose_synthetic_task(round_idx=1, difficulty=1.0)
    c = eng.rollout_solver_candidates(t, num_rollouts=8)
    v = eng.verify_in_sandbox(t, c)
    damp_res = eng.apply_grpo_evolution_step(t, v, proposed_drift_ratio=3.20)
    assert damp_res["damping_clamped"] is True and damp_res["effective_drift_ratio"] <= 1.35
    print(
        f"  [PASS] Gate 2 (Self-Play Convergence & 1.35x Damping) : "
        f"Skill {session['initial_skill_level']} -> {session['final_skill_level']} | Clamped={damp_res['effective_drift_ratio']}x"
    )

    # Gate 3: 50GB VRAM Hard Meltdown
    meltdown_caught = False
    try:
        eng.check_vram_guard(64.0)
    except MemoryError as exc:
        if "VRAM_HARD_MELTDOWN_50GB" in str(exc):
            meltdown_caught = True
    assert meltdown_caught, "[GATE 3 FAIL] 64.0 GB VRAM request was not blocked!"
    print("  [PASS] Gate 3 (50.0 GB VRAM Hard Meltdown) : Intercepted 64.0 GB -> [E-STOP: VRAM_HARD_MELTDOWN_50GB]")

    # Gate 4: 2-Pass ZDR Wipe
    zdr = eng.zdr_double_wipe()
    assert zdr["zdr_verified"] is True and zdr["residual_mb"] == 0.0
    print(
        f"  [PASS] Gate 4 (2-Pass ZDR Wipe 0xAA->0x00) : Residual={zdr['residual_mb']:.4f} MB (Verified={zdr['zdr_verified']})"
    )

    print("=" * 72)
    print(f"  [ALL 4 GATES PASSED] PG-MOD-29-SELF-EVOLVE Atomic Verification 100% Green!")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

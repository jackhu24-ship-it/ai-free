#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Step 4 Blackbox 50/50 Nominal Evolution + 3 Chaos Fault Injections for PG-MOD-29-SELF-EVOLVE
Rule 83 Compliant Dynamic MODULE_ROOT.
"""
import sys
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone
import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.engine.self_play_evolver_engine import SelfPlayEvolverEngine


def main() -> int:
    print("=" * 72)
    print(f"  [STEP 4 BLACKBOX SUITE] PG-MOD-29-SELF-EVOLVE :: 50/50 Nominal + 3 Chaos Injections")
    print("=" * 72)

    eng = SelfPlayEvolverEngine(seed=2026)
    nominal_passed = 0
    latencies = []

    try:
        # 1. 50/50 Nominal Self-Play & RLVR Verification Loop
        for i in range(1, 51):
            eng.check_vram_guard(5.5 + (i % 5) * 0.4)
            task = eng.propose_synthetic_task(round_idx=i, difficulty=1.0 + (i % 6) * 0.1)
            cands = eng.rollout_solver_candidates(task, num_rollouts=8)
            ver = eng.verify_in_sandbox(task, cands)
            step = eng.apply_grpo_evolution_step(task, ver, proposed_drift_ratio=1.10)
            latencies.append(step["kernel_latency_us"])
            if step["skill_level"] >= 0.50 and step["effective_drift_ratio"] <= 1.35:
                nominal_passed += 1

        assert nominal_passed == 50, f"Expected 50/50 nominal passes, got {nominal_passed}"
        avg_lat_us = round(float(np.mean(latencies)), 4)
        print(f"  [PASS] Nominal Matrix      : {nominal_passed}/50 PASS | Avg GRPO Latency={avg_lat_us} us")

        # 2. Chaos Injection 1: 64.0 GB VRAM Overflow
        chaos1_ok = False
        try:
            eng.check_vram_guard(64.0)
        except MemoryError as e:
            chaos1_ok = "VRAM_HARD_MELTDOWN_50GB" in str(e)
        assert chaos1_ok, "Chaos 1 failed!"
        print("  [PASS] Chaos Injection 01  : 64.0 GB VRAM Overflow -> [E-STOP: VRAM_HARD_MELTDOWN_50GB]")

        # 3. Chaos Injection 2: NaN/Inf Corrupted Reward Vector
        chaos2_ok = False
        try:
            bad_rewards = np.array([1.0, float("nan"), -1.0, 1.0], dtype=np.float32)
            eng.kernel.compute_grpo_advantage(bad_rewards)
        except ValueError as e:
            chaos2_ok = "GATE-SANITIZE" in str(e)
        assert chaos2_ok, "Chaos 2 failed!"
        print("  [PASS] Chaos Injection 02  : NaN Reward Poisoning -> [GATE-SANITIZE] Blocked")

        # 4. Chaos Injection 3: 4.50x Extreme Policy Drift Hacking Attempt
        t_c3 = eng.propose_synthetic_task(round_idx=99, difficulty=1.2)
        c_c3 = eng.rollout_solver_candidates(t_c3, num_rollouts=8)
        v_c3 = eng.verify_in_sandbox(t_c3, c_c3)
        s_c3 = eng.apply_grpo_evolution_step(t_c3, v_c3, proposed_drift_ratio=4.50)
        assert s_c3["damping_clamped"] is True and s_c3["effective_drift_ratio"] == 1.35
        print("  [PASS] Chaos Injection 03  : 4.50x Policy Drift Attack -> Clamped to 1.35x Damping Limit")

    finally:
        zdr = eng.zdr_double_wipe()

    assert zdr["zdr_verified"] is True and zdr["residual_mb"] == 0.0
    print(f"  [PASS] ZDR Final Wipe      : 0xAA -> 0x00 | Residual={zdr['residual_mb']:.4f} MB")

    # Mint WORM Receipt
    ts = datetime.now(timezone.utc).isoformat()
    payload = {
        "module_id": "PG-MOD-29-SELF-EVOLVE",
        "module_name": "autonomous_self_play_evolver",
        "timestamp_utc": ts,
        "nominal_matrix": f"{nominal_passed}/50 PASS",
        "chaos_injections": "3/3 PASS",
        "avg_sram_latency_us": avg_lat_us,
        "damping_limit": 1.35,
        "vram_limit_gb": 50.0,
        "zdr_receipt": zdr,
        "status": "SEALED_PASS",
    }
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()[:12].upper()
    worm_id = f"WORM-SELFEVOLVE-{digest}"
    payload["worm_id"] = worm_id

    worm_path = MODULE_ROOT / "assets" / "audit_receipts" / f"{worm_id}.json"
    worm_path.parent.mkdir(parents=True, exist_ok=True)
    worm_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"  [WORM SEALED] Receipt minted: {worm_path.name}")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
